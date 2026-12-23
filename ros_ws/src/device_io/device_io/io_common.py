"""IO共用代码：网络字节收发、CRC和JSON数值转换。

不创建ROS节点。各设备的外帧和数据体由各自协议模块处理。
"""

import errno
import ipaddress
import select
import socket
import time
import json
import math


class NetworkLink:
    """一个网转串/网络设备对应一个连接；只处理字节，不解释物理量。"""

    def __init__(self, config, clock=time.monotonic):
        self.clock = clock
        self.mode = config['mode']
        self.enabled = bool(config.get('enabled', False))
        if self.mode not in ('udp', 'tcp_client'):
            raise ValueError('mode must be udp or tcp_client')
        self.bind = (config.get('bind_host', '0.0.0.0'), int(config.get('bind_port', 0)))
        self.peer = (str(config['peer_host']), int(config['peer_port']))
        ipaddress.IPv4Address(self.bind[0])
        ipaddress.IPv4Address(self.peer[0])
        if not 1 <= self.peer[1] <= 65535 or not 0 <= self.bind[1] <= 65535:
            raise ValueError('invalid port')
        self.retry = float(config.get('reconnect_sec', 1.0))
        self.connect_timeout = float(config.get('connect_timeout_sec', 2.0))
        if not 0.05 <= self.retry <= 60 or not 0.05 <= self.connect_timeout <= 60:
            raise ValueError('invalid transport timeout')
        self.sock = None
        self.connecting = False
        self.connected = False
        self.next_try = 0.0
        self.connect_start = 0.0
        self.rx_packets = 0
        self.tx_packets = 0
        self.rx_bytes = 0
        self.tx_bytes = 0
        self.rejected_peers = 0
        self.errors = 0
        self.last_rx = None
        self.error = 'disabled' if not self.enabled else 'waiting'
        self.generation = 0

    def close(self):
        if self.sock is not None:
            self.sock.close()
        self.sock = None
        self.connected = False
        self.connecting = False
        self.next_try = self.clock() + self.retry

    def fault(self, error):
        self.errors += 1
        self.error = str(error)
        self.close()

    def _open(self):
        """UDP打开本地端口；TCP连接网转串的服务器端口。"""
        if not self.enabled or self.sock is not None or self.clock() < self.next_try:
            return
        try:
            self.sock = socket.socket(
                socket.AF_INET, socket.SOCK_DGRAM if self.mode == 'udp' else socket.SOCK_STREAM
            )
            self.sock.setblocking(False)
            self.sock.bind(self.bind)
            if self.mode == 'udp':
                self.connected = True
                self.generation += 1
                self.error = ''
            else:
                self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                code = self.sock.connect_ex(self.peer)
                if code not in (0, errno.EINPROGRESS, errno.EWOULDBLOCK, errno.EALREADY):
                    raise OSError(code, 'connect')
                self.connecting = True
                self.connect_start = self.clock()
        except OSError as exc:
            self.fault(exc)

    def poll(self):
        """非阻塞收包；必要时建立连接或重连，返回本次收到的字节块。"""
        self._open()
        result = []
        if self.sock is None:
            return result
        try:
            if self.connecting:
                _, write, failed = select.select([], [self.sock], [self.sock], 0)
                if failed or self.clock() - self.connect_start > self.connect_timeout:
                    raise OSError('TCP connect timeout/error')
                if not write:
                    return result
                error = self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
                if error:
                    raise OSError(error, 'connect')
                self.connecting = False
                self.connected = True
                self.generation += 1
                self.error = ''
            for _ in range(32):
                try:
                    if self.mode == 'udp':
                        data, peer = self.sock.recvfrom(65535)
                        if peer != self.peer:
                            self.rejected_peers += 1
                            continue
                        if not data:
                            continue
                    else:
                        data = self.sock.recv(16384)
                        if not data:
                            raise OSError('TCP peer closed')
                except BlockingIOError:
                    break
                self.rx_packets += 1
                self.rx_bytes += len(data)
                self.last_rx = self.clock()
                result.append(data)
        except OSError as exc:
            self.fault(exc)
        return result

    def send(self, data):
        """只发送当前命令；发送失败不排队，不在重连后重放。"""
        if not self.connected or not data or len(data) > 8192:
            return False
        try:
            count = (
                self.sock.sendto(data, self.peer) if self.mode == 'udp' else self.sock.send(data)
            )
            if count != len(data):
                raise OSError('partial command send; disconnect to prevent stale retry')
            self.tx_packets += 1
            self.tx_bytes += count
            return True
        except OSError as exc:
            self.fault(exc)
            return False


def crc16_modbus(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = crc >> 1 ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def crc16_ccitt_false(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = (crc << 1 ^ 0x1021) & 0xFFFF if crc & 0x8000 else crc << 1 & 0xFFFF
    return crc


def finite_json(value):
    if isinstance(value, dict):
        return {k: finite_json(v) for (k, v) in value.items()}
    if isinstance(value, (list, tuple)):
        return [finite_json(v) for v in value]
    if isinstance(value, float) and (not math.isfinite(value)):
        return None
    return value


def json_message(value):
    from std_msgs.msg import String

    return String(data=json.dumps(finite_json(value), allow_nan=False, ensure_ascii=False))
