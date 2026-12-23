"""惊鲨 V1.1，交换机侧单连接 TCP。只处理字节、连接和 DDS 封装。"""
import json
import math
import socket
import struct
import time
import uuid
from collections import deque

from std_msgs.msg import String
from .io_common import crc16_modbus, json_message


def controls(buffer, chunk):
    buffer.extend(chunk)
    while buffer:
        pos = buffer.find(b'\xeb\x90')
        if pos < 0:
            if buffer[-1] == 235:
                del buffer[:-1]
            else:
                buffer.clear()
            break
        del buffer[:pos]
        if len(buffer) < 64:
            break
        if crc16_modbus(buffer[1:40]) != int.from_bytes(buffer[40:42], 'little'):
            del buffer[0]
            continue
        raw = bytes(buffer[:64])
        del buffer[:64]
        switch, combo = raw[7:9]
        p = raw[9:40]
        if switch and (combo or not 0x60 <= switch <= 0x79):
            continue
        if (not combo and any(p)) or (combo and not 0x20 <= combo <= 0x38):
            continue
        if combo == 0x38 and (not p[0] or any(p[1:])):
            continue
        # V1.1 表 25–28 的 P30 为查询标志，与原客户端保持一致。
        if combo in (0x24, 0x25, 0x26, 0x32) and p[29] and p != bytes(29)+b'\xff\x00':
            continue
        if combo in (0x24, 0x25, 0x26) and p[0] not in (0, 1):
            continue
        yield raw


def waypoint(p):
    lon, lat = struct.unpack_from('<dd', p, 6)
    return dict(route=p[0], id=p[1], next=p[3], kind=p[4], lon=lon, lat=lat,
                depth=p[22]/10, mode=p[27], extras=bool(p[2] or p[5] or any(p[23:27]+p[28:])))


def packet(kind, counter, payload):
    body = bytes((235, kind, counter)) + payload
    if len(body) != 62:
        raise ValueError('invalid payload length')
    return body + crc16_modbus(body).to_bytes(2, 'little')


def path_page(counter, sequence, total, slots):
    """EB93 仅打包已定标的六字节 NED 点，不推定分包基数或坐标单位。"""
    if not 1 <= total <= 255 or not 0 <= sequence <= total or len(slots) > 9:
        raise ValueError('invalid EB93 page')
    if any(len(slot) != 6 for slot in slots):
        raise ValueError('invalid EB93 slot')
    payload = bytes((sequence, total, len(slots))) + b''.join(slots)
    return packet(0x93, counter, payload.ljust(59, b'\0'))


def navigation(v):
    # 标量缺失保留 FF（有符号量保留最小值），无定位使用 NaN。
    data = bytearray([255] * 59)
    struct.pack_into('<dd', data, 0, v.get('longitude_deg', math.nan), v.get('latitude_deg', math.nan))

    def put(i, key, scale=1, signed=False, width=1):
        low = -(1 << (8*width-1)) if signed else 0
        high = low + (1 << (8*width)) - 1
        raw = round(v[key]/scale) if key in v and math.isfinite(v[key]) else None
        if raw is None or not low <= raw <= high:
            raw = low if signed else high
        data[i:i+width] = raw.to_bytes(width, 'little', signed=signed)

    for i, key in enumerate(('ins_status', 'dvl_status', 'gnss_status', 'mode'), 16):
        put(i, key)
    for i, key in enumerate(('target_speed_mps', 'speed_mps', 'target_depth_m', 'depth_m'), 20):
        put(i, key, .1)
    for i, key in ((24, 'target_heading_deg'), (25, 'heading_deg')):
        put(i, key, 2)
        if data[i] == 180:
            data[i] = 0
    put(26, 'pitch_deg', signed=True)
    put(27, 'roll_deg', signed=True)
    for i, key in enumerate(('motor1_target_rpm','motor1_rpm','motor2_target_rpm','motor2_rpm')):
        put(28+2*i, key, signed=True, width=2)
    for i in range(10):
        put(36+2*i, f'servo{i+1}_target_deg', signed=True)
        put(37+2*i, f'servo{i+1}_deg', signed=True)
    # 水翼艇配置中 B60–62 为前后收放实角及姿态保护阈值。
    for i, key in enumerate(('front_fold', 'rear_fold', 'attitude_limit'), 56):
        put(i, key)
    return bytes(data)


def guidance(v):
    """EB91 B04–62。空缺无符号量 FF，有符号量 80。"""
    data = bytearray([255] * 59)

    def scaled(index, name, step, signed=True):
        raw = v.get(name)
        count = round(raw/step) if raw is not None and math.isfinite(raw) else None
        low, high = (-127, 127) if signed else (0, 254)
        data[index] = count & 255 if count is not None and low <= count <= high else (128 if signed else 255)

    for i, axis in enumerate('xyz'):
        scaled(3+i, 'angular_'+axis, .01)
    data[32] = v.get('waypoint', 0)
    data[33] = 1 if 'cross_track' in v else 3
    data[34] = 0
    scaled(35, 'cross_track', .25)
    scaled(36, 'distance', 5, False)
    data[37] = 0 if data[32] else 3
    data[38] = data[32]  # 航线内航点号唯一，用作入段路径编号
    for i, name in enumerate(('start_n','start_e','end_n','end_e','look_n','look_e')):
        scaled(39+i, name, 10)
    data[46] = 0
    mode = v.get('main_mode', '')
    data[48] = v.get('stop_feedback', 0) & 1
    comm = v.get('communication_bits', 255)
    boards = (0 if comm & 8 else 2) | (0 if comm & 16 else 4)
    data[47] = (int(bool(v)) | boards | (32 if v.get('navigation_valid') is False else 0)
                | (8 if mode in ('S2','S3','S4','S5') and data[32] else 0))
    # S6 是应急锁存，不伪造急停或抛载设备反馈。
    data[49] = v.get('communication_bits', 255)
    data[50] = v.get('active_bearer', 0)
    # B55–62 为扩展标识、任务阶段、主状态、航线、完成数、总数、剩余距离 dm。
    data[51] = 0x40 | (1 if v.get('navigation_valid') else 0) | (2 if 'front_fold' in v else 0)
    for i, code in ((52, v.get('phase','')), (53, mode)):
        if len(code) == 2 and code[1].isdigit():
            data[i] = int(code[1])
    data[54:57] = bytes(v.get(k, 0) for k in ('route','reached','total'))
    distance = v.get('distance')
    if distance is not None and 0 <= distance <= 6553.4:
        struct.pack_into('<H', data, 57, round(distance*10))
    return bytes(data)


class HmiIO:
    def __init__(self, node, cfg):
        self.node = node
        self.peer = str(cfg['peer_host'])
        socket.inet_pton(socket.AF_INET, self.peer)
        self.idle_timeout = float(cfg.get('idle_timeout_sec', 15))
        if not 3 <= self.idle_timeout <= 300:
            raise ValueError('invalid HMI heartbeat timeout')
        self.period = 1 / float(cfg['telemetry_hz'])
        if not .02 <= self.period <= 10:
            raise ValueError('invalid HMI telemetry period')
        self.address = (cfg['bind_host'], int(cfg['bind_port']))
        socket.inet_pton(socket.AF_INET, self.address[0])
        self.server = None
        self.retry = 0
        self.listen()
        self.client = None
        self.generation = self.seq = self.counter = 0
        self.next_status = self.next_sample = self.last_rx = 0
        self.buf = bytearray()
        self.out = b''
        self.replies = deque(maxlen=64)
        self.sample = None
        self.requests = node.create_publisher(String, 'io/ground/request', 100)
        self.status = node.create_publisher(String, 'io/ground/status', 10)
        node.create_subscription(String, 'io/ground/response', self.response, 100)
        node.create_subscription(String, 'io/ground/telemetry', self.telemetry, 10)

    def listen(self):
        # 交换机或网卡晚于艇端启动时，不阻塞同一 IO 节点中的 MCU 链路。
        try:
            self.server = socket.socket()
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server.bind(self.address)
            self.server.listen(2)
            self.server.setblocking(False)
        except OSError as error:
            self.stop_listener(error)

    def stop_listener(self, error):
        if self.server:
            self.server.close()
        self.server = None
        self.retry = time.monotonic()+5
        self.node.get_logger().warning(f'HMI TCP {self.address}: {error}')

    def stamp(self):
        return self.node.get_clock().now().nanoseconds * 1e-9

    def response(self, msg):
        if not self.client:
            return
        try:
            r = json.loads(msg.data)
            if (r['status'] not in ('applied', 'received', 'rejected', 'timeout') or
                    not r['request_id'].startswith(self.session + '/') or
                    not -.05 <= self.stamp()-r['stamp_sec'] <= 1):
                return
            p = bytes.fromhex(r['injection_hex'])
            if len(p) == 31:
                if r['status'] in ('applied', 'received'):
                    payload = bytes([r['code']])+p+bytes(27)
                else:
                    reason = r['detail'].encode()[:22].decode(errors='ignore').encode()
                    payload = bytes(1)+p+b'FC!'+bytes([r['code'],r['cycle']])+reason.ljust(22, b'\0')
                self.replies.append((time.monotonic(), payload))
        except (ValueError, TypeError, KeyError, AttributeError):
            return

    def telemetry(self, msg):
        try:
            r = json.loads(msg.data)
            if -.05 <= self.stamp()-r['stamp_sec'] <= 1:
                self.sample = time.monotonic(), navigation(r['values']), guidance(r['values'])
        except (TypeError, KeyError, ValueError, OverflowError, AttributeError):
            return

    def disconnect(self):
        if self.client:
            self.client.close()
        self.client = None
        self.buf.clear()
        self.replies.clear()
        self.out = b''
        self.last_rx = 0

    def poll(self):
        now = time.monotonic()
        if not self.server and now >= self.retry:
            self.listen()
        if self.server:
            self.accept()
        if self.client:
            try:
                self.transfer(now)
            except OSError:
                self.disconnect()
        if now >= self.next_status:
            age = now-self.last_rx if self.last_rx else None
            self.status.publish(json_message(dict(receipt_stamp_sec=self.stamp(), configured=True,
                online=age is not None and age <= 3, last_valid_age_sec=age,
                transport_connected=bool(self.client), generation=self.generation, wire_profile='hmi_v11')))
            self.next_status = now+.2

    def accept(self):
        try:
            conn, addr = self.server.accept()
        except BlockingIOError:
            pass
        except OSError as error:
            self.stop_listener(error)
        else:
            if addr[0] != self.peer or self.client:
                conn.close()
            else:
                conn.setblocking(False)
                conn.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                self.client = conn
                self.connected_at = time.monotonic()
                self.session = uuid.uuid4().hex
                self.generation += 1
                self.next_sample = 0

    def transfer(self, now):
        try:
            chunk = self.client.recv(1024)
        except BlockingIOError:
            pass
        else:
            if not chunk:
                self.disconnect()
                return
            for raw in controls(self.buf, chunk):
                self.last_rx = now
                self.seq += 1
                self.requests.publish(json_message(dict(wire_profile='hmi_v11',
                    request_id=f'{self.session}/{self.seq}', receipt_stamp_sec=self.stamp(),
                    point=waypoint(raw[9:40]) if raw[8]==0x2c else None,
                    mode=0, cycle=raw[2], joystick=list(raw[3:7]), switch_code=raw[7],
                    combination_code=raw[8], injection_hex=raw[9:40].hex())))
        if now - (self.last_rx or self.connected_at) > self.idle_timeout:
            self.disconnect()
            return
        while self.replies and now-self.replies[0][0] > 1:
            self.replies.popleft()
        if not self.out:
            if self.replies:
                # HMI 要求相同回报之间有空闲帧。
                self.out = packet(0x92, self.counter, bytes(59))
                self.counter = (self.counter+1) % 256
                self.out += packet(0x92, self.counter, self.replies.popleft()[1])
            elif now >= self.next_sample:
                fresh = self.sample and now-self.sample[0] <= 1
                self.out = packet(0x90, self.counter, self.sample[1] if fresh else navigation({}))
                self.counter = (self.counter+1) % 256
                self.out += packet(0x91, self.counter, self.sample[2] if fresh else guidance({}))
                self.next_sample = now+self.period
            else:
                return
            self.started = now
            self.counter = (self.counter+1) % 256
        if now-self.started > 3:
            raise ConnectionError('stalled writer')
        try:
            self.out = self.out[self.client.send(self.out):]
        except BlockingIOError:
            pass

    def close(self):
        self.disconnect()
        if self.server:
            self.server.close()
