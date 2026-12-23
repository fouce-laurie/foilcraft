"""地面链路：V0.9报文编解码、设备收发与DDS转发。

工程补全配置candidate_1须与地面站共同确认。GroundIO不执行业务；
请求通过io/ground/request交给原地面节点内的GroundBusiness。
"""

from collections import deque
from dataclasses import dataclass
import json
import math
import struct
import time
import uuid

from .io_common import NetworkLink, crc16_ccitt_false, crc16_modbus, json_message


# V0.9字节协议

PROFILE = 'foilcraft_v09_candidate_1'
# 零起点。字段位置来自原文；物理量缩放由 io.yaml 单独指定。
FIELDS_51 = dict(zip(range(20, 44), (
    'u_mps', 'v_mps', 'w_mps', 'north_mps', 'east_mps',
    'ins_status', 'dvl_status', 'gnss_status', 'mode', 'control_mode',
    'target_speed_mps', 'speed_mps', 'target_depth_m', 'depth_m',
    'target_heading_deg', 'heading_deg', 'target_pitch_deg', 'pitch_deg',
    'target_roll_deg', 'roll_deg', 'motor1_target_rpm', 'motor1_rpm',
    'motor2_target_rpm', 'motor2_rpm')))
for i in range(9):
    FIELDS_51[44 + i * 2] = f'servo{i + 1}_target_deg'
    FIELDS_51[45 + i * 2] = f'servo{i + 1}_deg'
FIELDS_54 = dict(zip(range(3, 46), (
    'accel_x_mps2', 'accel_y_mps2', 'accel_z_mps2',
    'gyro_x_dps', 'gyro_y_dps', 'gyro_z_dps',
    'dvl_u_mps', 'dvl_v_mps', 'dvl_w_mps', 'dvl_altitude_m',
    'gnss_quality', 'lora_rssi', 'satellite_rssi', 'hour', 'minute', 'second', 'millisecond',
    'buoy_state', 'buoy_direction', 'buoy_target_mm', 'buoy_mm', 'buoy_current_a', 'buoy_voltage_v',
    'pump_state', 'pump_direction', 'pump_target_level_mm', 'pump_level_mm',
    'pump_speed', 'pump_current_a', 'pump_voltage_v',
    'mast_state', 'mast_direction', 'mast_current_a', 'mast_voltage_v',
    'fold_state', 'fold_direction', 'fold_current_a', 'fold_voltage_v',
    'energy_state', 'control_battery_soc_pct', 'control_battery_temperature_c',
    'power_battery_soc_pct', 'power_battery_temperature_c')))
FIELDS_56 = {36: 'servo10_target_deg', 37: 'servo10_deg', 38: 'run_bits',
             39: 'safety_bits', 40: 'communication_bits', 41: 'active_bearer',
             42: 'trajectory_state', 43: 'position_hold_state'}
# 0x56 byte45 工程补全状态：原文将该区域留作备用。
RESULT = {'received': 1, 'pending': 2, 'applied': 3, 'queried': 4,
          'rejected': 5, 'unsupported': 6, 'ambiguous': 7, 'timeout': 8, 'duplicate': 9, 'uncertain': 10}


def encode_u8(value, calibration=None):
    """FF 表示未知或溢出；不截断溢出量，也不用 0 冒充无数据。"""
    if isinstance(value, bool):
        value = int(value)
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        return 255
    if calibration is None:
        raw = value
    else:
        scale, offset = calibration
        if not math.isfinite(scale) or scale <= 0 or not math.isfinite(offset):
            raise ValueError('invalid telemetry scale/offset')
        raw = (value - offset) / scale
    if not 0 <= raw <= 254:
        return 255
    return round(raw)


def telemetry(kind, values, scales, cycle=0, report=None):
    """固定 64B：EB90|类别|数据|SUM(bytes0..62)。缺失数据 FF / 坐标 NaN。"""
    fields = {0x51: FIELDS_51, 0x54: FIELDS_54, 0x56: FIELDS_56}.get(kind)
    if fields is None:
        raise ValueError('V0.9 only defines 51/54/56 telemetry')
    raw = bytearray(64)
    raw[:3] = b'\xeb\x90' + bytes([kind])
    if kind == 0x51:
        raw[3] = cycle
        lon, lat = values.get('longitude_deg'), values.get('latitude_deg')
        lon = lon if isinstance(lon, (int, float)) and math.isfinite(lon) and -180 <= lon <= 180 else math.nan
        lat = lat if isinstance(lat, (int, float)) and math.isfinite(lat) and -90 <= lat <= 90 else math.nan
        struct.pack_into('<dd', raw, 4, lon, lat)
    for offset, name in fields.items():
        # 无标定的物理量保持未知；仅明确的状态/时间枚举可直接用整数。
        physical = name.endswith(('_mps', '_deg', '_rpm', '_m', '_mm', '_a', '_v', '_c', '_pct', '_dps', '_mps2')) or name in ('pump_speed', 'lora_rssi', 'satellite_rssi', 'millisecond')
        raw[offset] = encode_u8(values.get(name), scales.get(name)) if not physical or name in scales else 255
    if kind == 0x56:
        raw[3] = cycle
        raw[4] = 255  # 没有回报时不伪造“开关指令 0”
        raw[5:36] = b'\xff' * 31
        if report is not None:
            kind_id, code, injection, status = report
            if kind_id not in (0, 1) or len(injection) != 31:
                raise ValueError('invalid command report')
            # 原文回报区只有31B：一字节代码+30B参数；最后备用注入字节不传回。
            raw[4] = kind_id
            raw[5:36] = bytes([code]) + bytes(injection[:30])
            raw[44] = RESULT[status]
    raw[63] = sum(raw[:63]) & 255
    return bytes(raw)


def decode_parameter_page(injection):
    """只读取协议字段，不选择ROS节点、不限制业务参数或物理范围。"""
    if len(injection) != 31:
        raise ValueError('parameter injection must contain 31 bytes')
    return dict(function=injection[0], page=injection[1], operation=injection[29],
                values=struct.unpack_from('<dd', injection, 6))


def parameter_reply(injection, values):
    if len(injection) != 31 or len(values) != 2 or not all(math.isfinite(v) for v in values):
        raise ValueError('invalid parameter readback')
    result = bytearray(injection)
    struct.pack_into('<dd', result, 6, *values)
    return bytes(result)


SYNC = b'\xeb\x90'
FRAME_SIZE = 64
CRC_PROFILES = ('crc16_modbus', 'crc16_ccitt_false')


def crc16(data, profile):
    if profile == 'crc16_modbus':
        return crc16_modbus(data)
    if profile == 'crc16_ccitt_false':
        return crc16_ccitt_false(data)
    raise ValueError('explicit supported control CRC required')


@dataclass(frozen=True)
class ControlFrame:
    raw: bytes
    mode: int
    cycle: int
    joystick: tuple
    switch: int
    combination: int
    injection: bytes  # 表 1 字节 12~42 共 31B，完整保留，不猜测末字节用途。


def decode_control(raw, crc_profile):
    raw = bytes(raw)
    if len(raw) != FRAME_SIZE:
        raise ValueError('遥控帧必须为 64 字节')
    if raw[:3] != SYNC + b'\x11':
        raise ValueError('同步字或遥控帧类别不匹配')
    if crc16(raw[1:42], crc_profile) != int.from_bytes(raw[42:44], 'little'):
        raise ValueError('遥控帧 CRC16 不匹配')
    return ControlFrame(raw, raw[3], raw[4], tuple(raw[5:9]), raw[9], raw[10], raw[11:42])


class ControlStream:
    """处理串口字节流半包/粘包；坏帧逐字节重同步，残留最多 63B。"""

    def __init__(self, crc_profile):
        crc16(b'', crc_profile)
        self.crc_profile = crc_profile
        self.buffer = bytearray()
        self.rejected_candidates = 0

    def feed(self, data):
        self.buffer.extend(data)
        frames = []
        while self.buffer:
            start = self.buffer.find(SYNC)
            if start < 0:
                self.buffer[:] = b'\xeb' if self.buffer[-1] == 0xeb else b''
                break
            del self.buffer[:start]
            if len(self.buffer) < FRAME_SIZE:
                break
            try:
                frame = decode_control(self.buffer[:FRAME_SIZE], self.crc_profile)
            except ValueError:
                self.rejected_candidates += 1
                del self.buffer[0]
            else:
                frames.append(frame)
                del self.buffer[:FRAME_SIZE]
        return frames


# 地面设备收发与DDS转发

class GroundIO:
    """一个物理连接、一套协议解析及发送缓存；请求去重由业务层负责。"""
    def __init__(self, node, config):
        from std_msgs.msg import String
        self.node = node
        self.config = config
        if config.get('wire_profile') != PROFILE or not config.get('protocol_confirmed', False):
            raise ValueError('ground station must confirm the candidate wire contract')
        self.stream = ControlStream(config['control_crc'])
        self.link = NetworkLink(config['transport'])
        self.input = config.get('input', 'network')
        if self.input not in ('network', 'ros_bytes') or (self.input == 'ros_bytes' and self.link.enabled):
            raise ValueError('select exactly one ground input owner')
        if self.input == 'network' and not self.link.enabled:
            raise ValueError('network ground input needs an enabled transport')
        self.rate = float(config['bytes_per_sec'])
        self.link_timeout = float(config.get('link_timeout_sec', 3.0))
        self.dds_timeout = float(config.get('dds_timeout_sec', 2.0))
        if not 64 <= self.rate <= 1000000 or not 0.1 <= self.link_timeout <= 60 or not 0.1 <= self.dds_timeout <= 10:
            raise ValueError('invalid transport bandwidth or message expiry')
        self.scales = config.get('telemetry_scales', {})
        for scale in self.scales.values():
            encode_u8(0, scale)
        self.periods = {int(k, 16): float(v) for k, v in config['telemetry_period_sec'].items()}
        if set(self.periods) != {0x51, 0x54, 0x56} or any(not 0.02 <= p <= 60 for p in self.periods.values()):
            raise ValueError('only defined 51/54/56 telemetry periods are supported')
        self.counts = dict(received=0, invalid=0, tx_error=0, invalid_dds=0)
        self.last_valid = None
        self.session = uuid.uuid4().hex
        self.sequence = 0
        self.generation = -1
        self.values = {}
        self.telemetry_at = None
        self.responses = deque(maxlen=32)
        self.latest_report = None
        self.dropped_reports = 0
        self.next_send = {kind: 0.0 for kind in self.periods}
        self.cycle = 0
        self.tokens = 64.0
        self.token_time = time.monotonic()
        self.last_status = 0.0
        self.request_pub = node.create_publisher(String, 'io/ground/request', 100)
        self.status_pub = node.create_publisher(String, 'io/ground/status', 10)
        from std_msgs.msg import UInt8MultiArray
        self.tx_pub = node.create_publisher(UInt8MultiArray, 'ground/tx_bytes', 10)
        self.subscriptions = [
            node.create_subscription(UInt8MultiArray, 'ground/rx_bytes', self.on_bytes, 10),
            node.create_subscription(String, 'io/ground/response', self.on_response, 100),
            node.create_subscription(String, 'io/ground/telemetry', self.on_telemetry, 10),
        ]

    def ros_seconds(self):
        return self.node.get_clock().now().nanoseconds * 1e-9

    def dds_message(self, message):
        if len(message.data) > 16384:
            raise ValueError('oversized DDS envelope')
        value = json.loads(message.data)
        stamp = value['stamp_sec']
        if isinstance(stamp, bool) or not isinstance(stamp, (int, float)) or not math.isfinite(stamp):
            raise ValueError('DDS timestamp must be finite')
        if stamp <= 0 or not -0.05 <= self.ros_seconds() - stamp <= self.dds_timeout:
            raise ValueError('expired DDS envelope')
        return value

    def on_telemetry(self, message):
        try:
            value = self.dds_message(message)
            if not isinstance(value['values'], dict) or len(value['values']) > 128:
                raise ValueError('telemetry values must be a bounded dictionary')
            # 先按协议试编码，避免错误消息导致定时器异常。
            for kind in self.periods:
                telemetry(kind, value['values'], self.scales)
            self.values = value['values']
            self.telemetry_at = time.monotonic()
        except (ValueError, TypeError, KeyError, OverflowError):
            self.counts['invalid_dds'] += 1

    def on_response(self, message):
        try:
            value = self.dds_message(message)
            # 重连后不发送属于旧连接的响应；request_id仅做关联，不表示业务结果。
            prefix = f'{self.session}/{self.link.generation}/'
            if not isinstance(value['request_id'], str) or not value['request_id'].startswith(prefix):
                raise ValueError('response belongs to another IO session')
            kind, code, cycle = value['kind'], value['code'], value['cycle']
            if type(kind) is not int or kind not in (0, 1):
                raise ValueError('wrong report kind')
            if any(type(v) is not int or not 0 <= v <= 255 for v in (code, cycle)):
                raise ValueError('report code/cycle must be uint8')
            injection = bytes.fromhex(value['injection_hex'])
            if len(injection) != 31 or value['status'] not in RESULT:
                raise ValueError('wrong response fields')
            if 'parameter_values' in value:
                injection = parameter_reply(injection, value['parameter_values'])
            payload = (kind, code, injection, value['status'])
            telemetry(0x56, {}, self.scales, cycle, payload)
            if len(self.responses) == self.responses.maxlen:
                self.dropped_reports += 1
            report = (time.monotonic(), cycle, payload)
            self.responses.append(report)
            self.latest_report = report
        except (ValueError, TypeError, KeyError, OverflowError):
            self.counts['invalid_dds'] += 1

    def on_bytes(self, message):
        if self.input != 'ros_bytes':
            return
        if len(message.data) > 65536:
            self.counts['invalid'] += 1
            return
        self.feed(bytes(message.data))

    def feed(self, data, datagram=False):
        if datagram:
            if not data or len(data) % 64:
                self.counts['invalid'] += 1
                return
            for start in range(0, len(data), 64):
                try:
                    frame = decode_control(data[start:start + 64], self.config['control_crc'])
                except ValueError:
                    self.counts['invalid'] += 1
                else:
                    self.forward(frame)
        else:
            before = self.stream.rejected_candidates
            for frame in self.stream.feed(data):
                self.forward(frame)
            self.counts['invalid'] += self.stream.rejected_candidates - before

    def forward(self, frame):
        self.last_valid = time.monotonic()
        self.counts['received'] += 1
        self.sequence += 1
        request = dict(
            request_id=f'{self.session}/{self.link.generation}/{self.sequence}',
            receipt_stamp_sec=self.ros_seconds(), mode=frame.mode, cycle=frame.cycle,
            joystick=list(frame.joystick), switch_code=frame.switch,
            combination_code=frame.combination, injection_hex=frame.injection.hex(),
            raw_hex=frame.raw.hex(),
        )
        if frame.combination == 0x22:
            request['parameter_page'] = decode_parameter_page(frame.injection)
        self.request_pub.publish(json_message(request))

    def packet(self, kind, report=None):
        fresh = self.telemetry_at is not None and time.monotonic() - self.telemetry_at <= self.dds_timeout
        values = self.values if fresh else {}
        cycle, payload = (self.cycle, None) if report is None else (report[1], report[2])
        return telemetry(kind, values, self.scales, cycle, payload)

    def send(self, data):
        from std_msgs.msg import UInt8MultiArray
        if self.input == 'network' and not self.link.send(data):
            self.counts['tx_error'] += 1
            return False
        # 网络模式下仅是发送观测副本；ros_bytes模式交给外部适配器。
        self.tx_pub.publish(UInt8MultiArray(data=list(data)))
        return True

    def poll(self):
        now = time.monotonic()
        if self.input == 'network':
            packets = self.link.poll()
            if self.generation != self.link.generation:
                self.generation = self.link.generation
                self.stream.buffer.clear()
                self.last_valid = None
                self.responses.clear()
                self.latest_report = None
            for packet in packets:
                self.feed(packet, datagram=self.link.mode == 'udp')
        self.tokens = min(128, self.tokens + (now - self.token_time) * self.rate)
        self.token_time = now
        while self.responses and now - self.responses[0][0] > self.dds_timeout:
            self.responses.popleft()
            self.dropped_reports += 1
        if (self.input == 'ros_bytes' or self.link.connected) and self.tokens >= 64:
            if self.responses:
                packet = self.packet(0x56, self.responses.popleft())
            else:
                kind = min(self.next_send, key=self.next_send.get)
                if now < self.next_send[kind]:
                    packet = None
                else:
                    packet = self.packet(kind, self.latest_report if kind == 0x56 else None)
                    self.next_send[kind] = now + self.periods[kind]
                    self.cycle = (self.cycle + 1) & 255
            if packet is not None and self.send(packet):
                self.tokens -= 64
        if now - self.last_status >= 0.2:
            self.last_status = now
            self.publish_link_status()

    def publish_link_status(self):
        age = None if self.last_valid is None else time.monotonic() - self.last_valid
        self.status_pub.publish(json_message(dict(
            receipt_stamp_sec=self.ros_seconds(), configured=True,
            online=age is not None and age <= self.link_timeout,
            last_valid_age_sec=age, transport_connected=self.link.connected,
            generation=self.link.generation, dropped_reports=self.dropped_reports,
            wire_profile=PROFILE, **self.counts)))

    def close(self):
        self.link.close()
