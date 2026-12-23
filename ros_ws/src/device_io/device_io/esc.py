"""独立 RS485 电调：厂商二进制协议、状态换算和现有 IO 进程中的通道。

依据《ESC RS485通信协议 20230720》。它不属于 MCU 四包协议。
只实现查询和 0x82 数字 PWM；没有 RPM 直设、自动编址或引导程序命令。
"""

import json
import math
import struct
import time

from .io_common import NetworkLink, json_message

RESPONSE_LENGTHS = {0x81: 10, 0x82: 26, 0x84: 18, 0x8A: 2}


def query(address, function=0x82, pwm_us=None):
    """主机 AA A5 len body sum(body)；PPM 单位 0.1 微秒。"""
    if function not in (0x81, 0x82, 0x84):
        raise ValueError('only documented read queries are enabled')
    body = bytes([function, address])
    if pwm_us is not None:
        if function != 0x82:
            raise ValueError('invalid digital PWM')
        body += struct.pack('<BH', 1, round(pwm_us * 10))
    return b'\xaa\xa5' + bytes([len(body)]) + body + bytes([sum(body) & 255])


class EscStream:
    """只接收 AA55 回包；错误长度/校验逐字节重同步，缓存有界。"""

    def __init__(self, address):
        self.address = address
        self.buffer = bytearray()
        self.rejected = 0

    def feed(self, data):
        self.buffer.extend(data)
        result = []
        while self.buffer:
            start = self.buffer.find(b'\xaa\x55')
            if start < 0:
                self.buffer[:] = b'\xaa' if self.buffer[-1] == 0xAA else b''
                break
            del self.buffer[:start]
            if len(self.buffer) < 5:
                break
            length = self.buffer[2]
            if RESPONSE_LENGTHS.get(self.buffer[3]) != length:
                self.rejected += 1
                del self.buffer[0]
                continue
            if len(self.buffer) < length + 4:
                break
            body = bytes(self.buffer[3 : 3 + length])
            if (sum(body) & 255) != self.buffer[3 + length]:
                self.rejected += 1
                del self.buffer[0]
                continue
            del self.buffer[: length + 4]
            if body[1] != self.address:
                self.rejected += 1
                continue
            result.append(decode_response(body))
        return result


def decode_response(body):
    if len(body) < 2 or RESPONSE_LENGTHS.get(body[0]) != len(body):
        raise ValueError('wrong ESC response length')
    result = dict(function=body[0], address=body[1])
    if body[0] == 0x82:
        fields = (
            'rpm',
            'iq_current_a',
            'voltage_v',
            'modulation_raw',
            'pwm_us',
            'mos_temperature_c',
            'capacitor_temperature_c',
            'mcu_temperature_c',
            'self_test_errors',
            'run_errors',
            'device_tick_10ms',
            'bus_current_a',
        )
        values = list(struct.unpack('<hhHHHhhhHHHh', body[2:]))
        for i in (1, 2, 4, 5, 6, 11):
            values[i] *= 0.1
        result.update(zip(fields, values))
    elif body[0] == 0x81:
        result.update(
            zip(
                ('app_version', 'motor_id', 'hardware_id', 'reserved'),
                struct.unpack('<4H', body[2:]),
            )
        )
    elif body[0] == 0x84:
        result['serial_hex'] = body[2:].hex()
        result['serial_ascii'] = body[2:].decode('ascii', errors='replace').rstrip('\x00')
    return result


def thrust_to_pwm(thrust_n, curve):
    """在初始化已检查的安装标定表内做分段线性插值。"""
    if not curve or not curve[0][0] <= thrust_n <= curve[-1][0]:
        raise ValueError('thrust outside calibrated range')
    for (r0, p0), (r1, p1) in zip(curve, curve[1:]):
        if r0 <= thrust_n <= r1:
            return p0 + (p1 - p0) * (thrust_n - r0) / (r1 - r0)


class EscLink:
    """复用一个已有 ROS 节点，不创建节点。一个实例对应独立网转串。"""

    def __init__(self, node, config):
        from std_msgs.msg import String
        from vehicle_interfaces.msg import ActuatorCommand, SafetyCommand

        self.node = node
        self.config = config
        self.name = str(config['name'])
        if not self.name or not self.name.replace('_', '').isalnum():
            raise ValueError('ESC name must be a ROS topic component')
        self.address = config['address']
        query(self.address)
        self.period = float(config.get('period_sec', 0.05))
        self.timeout = float(config.get('rx_timeout_sec', 0.3))
        self.command_timeout = float(config.get('command_timeout_sec', 0.25))
        if not 0.01 <= self.period <= 5 or not self.period < self.timeout <= 10:
            raise ValueError('invalid ESC period or freshness limit')
        if not 0.01 <= self.command_timeout <= 1:
            raise ValueError('invalid ESC command timeout')
        self.pwm_enabled = bool(config.get('pwm_enabled', False))
        self.confirmed = bool(config.get('protocol_confirmed', False))
        self.bounds = config.get('pwm_limits_us', [])
        self.safe_pwm = config.get('safe_pwm_us')
        self.curve = config.get('thrust_pwm_curve', [])
        if self.pwm_enabled:
            if (
                not self.confirmed
                or len(self.bounds) != 2
                or not all(math.isfinite(v) for v in self.bounds)
            ):
                raise ValueError('PWM needs confirmed protocol and calibrated limits')
            if not 500 < self.bounds[0] < self.bounds[1] <= 6553.5:
                raise ValueError('invalid PWM bounds; addressing pulses forbidden')
            self.validate_pwm(self.safe_pwm)
            if self.curve:
                if len(self.curve) < 2 or any(
                    len(point) != 2 or not all(math.isfinite(v) for v in point)
                    for point in self.curve
                ):
                    raise ValueError('invalid thrust/PWM curve')
                if any(a[0] >= b[0] for a, b in zip(self.curve, self.curve[1:])):
                    raise ValueError('thrust values must increase')
                for _, pwm in self.curve:
                    self.validate_pwm(pwm)
        self.link = NetworkLink(config['transport'])
        self.stream = EscStream(self.address)
        self.generation = -1
        self.next_poll = 0.0
        self.last_valid = None
        self.last_status_tick = None
        self.last_tick_at = None
        self.command_at = None
        self.requested_pwm = None
        self.target_thrust_n = None
        self.safety_latched = False
        self.initial_queries = []
        self.last_publish = 0.0
        self.rejected_commands = 0
        self.detail = (
            'read-only; PWM disabled' if not self.pwm_enabled else 'safe PWM; no current command'
        )
        prefix = 'io/esc/' + self.name
        self.feedback_pub = node.create_publisher(String, prefix + '/telemetry', 10)
        self.status_pub = node.create_publisher(String, prefix + '/status', 10)
        self.command_sub = node.create_subscription(
            String, prefix + '/command', self.on_command, 10
        )
        self.safety_sub = node.create_subscription(
            SafetyCommand, 'actuators/mcu_b/command', self.on_safety, 10
        )
        # 当前控制器给 RPM，只处理撤销使能；不能用推力曲线擅自转换 RPM。
        self.actuator_sub = node.create_subscription(
            ActuatorCommand, 'actuators/mcu_a/command', self.on_actuator, 10
        )

    def validate_pwm(self, value):
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError('finite PWM required')
        if not self.bounds[0] <= value <= self.bounds[1]:
            raise ValueError('PWM outside installation limits')
        return float(value)

    def on_safety(self, message):
        if message.emergency_stop:
            self.safety_latched = True
            self.disarm()
            self.detail = 'emergency stop latched; restart required after external safety clearance'

    def disarm(self):
        self.command_at = None
        self.requested_pwm = None
        self.target_thrust_n = None

    def command(self, stamp, value, kind):
        now_ros = self.node.get_clock().now().nanoseconds * 1e-9
        if not self.pwm_enabled or self.safety_latched or not self.link.connected:
            raise ValueError('PWM disabled, safety latched or transport unavailable')
        if not stamp > 0 or not -0.05 <= now_ros - stamp <= self.command_timeout:
            raise ValueError('stale ESC command')
        now = time.monotonic()
        if self.last_tick_at is None or now - self.last_tick_at > self.timeout:
            raise ValueError('fresh advancing ESC status required before PWM')
        pwm = thrust_to_pwm(value, self.curve) if kind == 'thrust_n' else value
        self.requested_pwm = self.validate_pwm(pwm)
        self.target_thrust_n = value if kind == 'thrust_n' else None
        self.command_at = now
        self.detail = 'current command accepted; not a measured thrust execution acknowledgement'

    def on_command(self, message):
        try:
            request = json.loads(message.data)
            if not isinstance(request, dict) or set(request) not in (
                {'stamp_sec', 'thrust_n'},
                {'stamp_sec', 'pwm_us'},
            ):
                raise ValueError('expected stamp_sec and thrust_n OR pwm_us')
            kind = 'thrust_n' if 'thrust_n' in request else 'pwm_us'
            self.command(request['stamp_sec'], request[kind], kind)
        except (ValueError, TypeError, KeyError, OverflowError, struct.error) as exc:
            self.rejected_commands += 1
            self.detail = str(exc)

    def on_actuator(self, message):
        if not message.enabled:
            self.disarm()
            return
        self.detail = 'RPM controller output requires a separate RPM/thrust model; not forwarded'

    def poll(self):
        now = time.monotonic()
        packets = self.link.poll()
        if self.generation != self.link.generation:
            self.generation = self.link.generation
            self.stream.buffer.clear()
            self.last_valid = self.last_tick_at = self.last_status_tick = None
            self.disarm()  # 重连绝不恢复旧油门。
            self.initial_queries = [0x81, 0x84]
        for data in packets:
            for result in self.stream.feed(data):
                if result['function'] == 0x82:
                    tick = result['device_tick_10ms']
                    # 时钟回绕有效；重复时钟不能维持传感器新鲜度。
                    if tick != self.last_status_tick:
                        self.last_tick_at = now
                    self.last_status_tick = tick
                    self.last_valid = now
                    if result['self_test_errors'] or result['run_errors']:
                        self.safety_latched = True
                        self.disarm()
                        self.detail = 'ESC error latched; inspect device before restart'
                result.update(
                    receipt_stamp_sec=self.node.get_clock().now().nanoseconds * 1e-9,
                    protocol_confirmed=self.confirmed,
                    sample_time_known=False,
                    target_thrust_n=self.target_thrust_n,
                    requested_pwm_us=self.requested_pwm,
                    data_fresh=bool(
                        result['function'] == 0x82
                        and self.confirmed
                        and self.last_tick_at is not None
                        and now - self.last_tick_at <= self.timeout
                    ),
                )
                self.feedback_pub.publish(json_message(result))
        fresh = self.last_tick_at is not None and now - self.last_tick_at <= self.timeout
        command_fresh = (
            self.command_at is not None and now - self.command_at <= self.command_timeout
        )
        if not fresh or not command_fresh or not self.link.connected or self.safety_latched:
            self.disarm()
        if now >= self.next_poll and self.link.connected:
            self.next_poll = now + self.period
            # 使能后持续发送标定的安全油门；链路断开时仍须电调自身看门狗停机。
            pwm = self.requested_pwm if self.command_at is not None else self.safe_pwm
            if self.pwm_enabled:
                self.link.send(query(self.address, pwm_us=pwm))
            elif self.initial_queries:
                self.link.send(query(self.address, self.initial_queries.pop(0)))
            else:
                self.link.send(query(self.address))
        if now - self.last_publish >= 0.2:
            self.last_publish = now
            self.status_pub.publish(
                json_message(
                    dict(
                        device=self.name,
                        transport_connected=self.link.connected,
                        protocol_confirmed=self.confirmed,
                        data_fresh=bool(fresh and self.confirmed and self.link.connected),
                        last_valid_age_sec=(
                            None if self.last_valid is None else now - self.last_valid
                        ),
                        device_tick_advancing=fresh,
                        pwm_enabled=self.pwm_enabled,
                        command_fresh=self.command_at is not None,
                        safety_latched=self.safety_latched,
                        rejected_frames=self.stream.rejected,
                        rejected_commands=self.rejected_commands,
                        rx_packets=self.link.rx_packets,
                        tx_packets=self.link.tx_packets,
                        detail=self.link.error or self.detail,
                    )
                )
            )

    def close(self):
        if self.pwm_enabled and self.link.connected:
            self.link.send(query(self.address, pwm_us=self.safe_pwm))
        self.link.close()
