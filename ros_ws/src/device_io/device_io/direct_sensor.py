"""独立网转串传感器：厂商协议、单位换算、收发与ROS话题发布。

每个DirectSensor持有自己的设备连接，不依赖MCU对象。
"""

import json
import math
import re
import struct
import time

from std_msgs.msg import String, UInt8MultiArray

from .io_common import NetworkLink, crc16_modbus, json_message


# 设备协议与物理量换算

# 固定的寄存器、读取数量和物理量；超声支持滤波值与实时值两个设备模式。
MODBUS_SENSORS = {
    'level_modbus': (0x0000, 1, 'level'),
    'displacement_modbus': (0x0030, 2, 'position'),
    'ultrasound_modbus': (0x0101, 1, 'range'),
    'ultrasound_modbus_processed': (0x0100, 1, 'range'),
}


def modbus_read(address, register, count):
    if (
        not 1 <= address <= 247
        or not 0 <= register <= 65535
        or not 1 <= count <= 125
        or register + count > 65536
    ):
        raise ValueError('invalid unicast Modbus read')
    body = struct.pack('>BBHH', address, 3, register, count)
    return body + crc16_modbus(body).to_bytes(2, 'little')


def modbus_registers(frame, address, count):
    if len(frame) < 5 or crc16_modbus(frame[:-2]) != int.from_bytes(frame[-2:], 'little'):
        raise ValueError('Modbus CRC')
    if frame[0] != address:
        raise ValueError('unexpected slave')
    if frame[1] == 0x83 and len(frame) == 5:
        raise ValueError(f'Modbus exception {frame[2]}')
    if frame[1] != 3 or frame[2] != 2 * count or len(frame) != 5 + 2 * count:
        raise ValueError('unexpected Modbus response')
    return list(struct.unpack('>' + 'H' * count, frame[3:-2]))


class ModbusStream:
    def __init__(self):
        self.buffer = bytearray()
        self.rejected = 0

    def reset(self):
        self.buffer.clear()

    def feed(self, data, address, count):
        self.buffer.extend(data)
        result = []
        while len(self.buffer) >= 5:
            if self.buffer[0] != address or self.buffer[1] not in (3, 0x83):
                del self.buffer[0]
                continue
            if self.buffer[1] == 3 and self.buffer[2] != 2 * count:
                self.rejected += 1
                del self.buffer[0]
                continue
            size = 5 if self.buffer[1] == 0x83 else 5 + 2 * count
            if len(self.buffer) < size:
                break
            frame = bytes(self.buffer[:size])
            if crc16_modbus(frame[:-2]) != int.from_bytes(frame[-2:], 'little'):
                self.rejected += 1
                del self.buffer[0]
                continue
            result.append(frame)
            del self.buffer[:size]
        return result


def measurement(kind, registers, unit='mm'):
    if kind == 'level_modbus':
        if len(registers) != 1 or unit not in ('mm', 'cm'):
            raise ValueError('level register/unit')
        return registers[0] * (0.001 if unit == 'mm' else 0.01), 'm', True
    if kind == 'displacement_modbus':
        # Manufacturer 0x0030 example: 2E C7 00 01 -> 0x00012EC7.
        if len(registers) != 2:
            raise ValueError('displacement requires two registers')
        value = (registers[1] << 16) | registers[0]
        if value & 0x80000000:
            value -= 1 << 32
        return value * 0.00001, 'm', True
    if kind in ('ultrasound_modbus', 'ultrasound_modbus_processed'):
        if len(registers) != 1:
            raise ValueError('ultrasound requires one register')
        value = registers[0]
        return (math.nan, 'm', False) if value in (0xFFFD, 0xFFFE) else (value * 0.001, 'm', True)
    raise ValueError('unsupported physical conversion')


class DepthStream:
    """MS5837 serial board: T=25.27D=1.21\\r. No wire checksum exists."""

    def __init__(self):
        self.buffer = bytearray()
        self.rejected = 0

    def reset(self):
        self.buffer.clear()

    def feed(self, data):
        self.buffer.extend(data)
        result = []
        while b'\r' in self.buffer:
            line, _, tail = self.buffer.partition(b'\r')
            self.buffer = bytearray(tail)
            match = re.fullmatch(rb'\s*T=([+-]?\d+(?:\.\d+)?)D=([+-]?\d+(?:\.\d+)?)', line)
            if match:
                t, d = map(float, match.groups())
                if -20 <= t <= 85 and -5 <= d <= 300:
                    result.append((t, d))
                    continue
            self.rejected += 1
        if len(self.buffer) > 256:
            self.buffer.clear()
            self.rejected += 1
        return result


def depth_configuration(*, density_kg_m3=None, depth_offset_m=None):
    # No reset/zeroing command is sent automatically on startup.
    if (density_kg_m3 is None) == (depth_offset_m is None):
        raise ValueError('select one operation')
    if density_kg_m3 is not None:
        if not isinstance(density_kg_m3, int) or not 900 <= density_kg_m3 <= 1300:
            raise ValueError('water density')
        return f'!F{density_kg_m3:04d}\r\n'.encode()
    if not math.isfinite(depth_offset_m) or abs(depth_offset_m) > 99.99:
        raise ValueError('depth offset')
    return f'!D{depth_offset_m:+06.2f}\r\n'.encode()


class UltrasoundStream:
    """DYP A22 UART auto/controlled output; 0x0209 must be mm (not us)."""

    def __init__(self):
        self.buffer = bytearray()
        self.rejected = 0

    def reset(self):
        self.buffer.clear()

    def feed(self, data):
        self.buffer.extend(data)
        result = []
        while len(self.buffer) >= 4:
            if self.buffer[0] != 255:
                del self.buffer[0]
                continue
            frame = self.buffer[:4]
            if sum(frame[:3]) & 255 != frame[3]:
                self.rejected += 1
                del self.buffer[0]
                continue
            result.append(measurement('ultrasound_modbus', [(frame[1] << 8) | frame[2]]))
            del self.buffer[:4]
        return result


def cr6061_request(address=1, command='RY'):
    if not 1 <= address <= 99 or command not in ('RY', 'DO'):
        raise ValueError('only documented read commands supported')
    body = f'$!{command}{address:02d}'.encode()
    return body + f'{sum(body)&255:02X}\r\n'.encode()


def cr6061_response(frame, address=1):
    if len(frame) != 16 or frame[:1] != b'*' or frame[-2:] != b'\r\n':
        raise ValueError('CR6061 frame')
    if int(frame[12:14], 16) != sum(frame[:12]) & 255:
        raise ValueError('CR6061 checksum')
    if frame[4:6] != f'{address:02d}'.encode():
        raise ValueError('CR6061 address')
    if frame[1:4] == b'CFV':
        return float(int(frame[6:12], 16)), 'adc', True
    if frame[1:4] == b'RFV':
        value = float(frame[6:12])
        if not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError('CR6061 percent')
        return value, 'percent', True
    raise ValueError('unsupported CR6061 reply')


# 独立传感器收发与ROS发布

class DirectSensor:
    def __init__(self, node, config):
        self.node = node
        self.config = config
        self.name = config['id']
        self.kind = config['kind']
        self.link = NetworkLink(config['transport'])
        self.confirmed = bool(config.get('protocol_confirmed', False))
        self.period = float(config.get('period_sec', 0.5))
        self.timeout = float(config.get('response_timeout_sec', 0.5))
        self.command_timeout = float(config.get('command_timeout_sec', 0.25))
        self.address = int(config.get('address', 1))
        self.unit = config.get('unit', 'mm')
        self.request = None
        if self.kind in MODBUS_SENSORS:
            register, self.count, self.quantity = MODBUS_SENSORS[self.kind]
            self.request = modbus_read(self.address, register, self.count)
            self.stream = ModbusStream()
            if self.kind == 'level_modbus' and self.unit not in ('mm', 'cm'):
                raise ValueError('liquid level unit must be mm or cm')
        elif self.kind == 'level_cr6061':
            self.request = cr6061_request(self.address, config.get('read_command', 'RY'))
            self.stream = None
        elif self.kind == 'depth_ascii':
            self.stream = DepthStream()
        elif self.kind == 'ultrasound_uart':
            self.stream = UltrasoundStream()
            if self.unit != 'mm':
                raise ValueError('UART ultrasound requires mm output setting')
        else:
            raise ValueError('unsupported direct sensor protocol')
        self.buffer = bytearray()
        self.pending = False
        self.sent_at = 0.0
        self.next_query = 0.0
        self.last_valid = None
        self.last_status = 0.0
        self.generation = -1
        self.errors = 0
        self.detail = 'Waiting for sensor'
        self.rejected_commands = 0
        prefix = 'io/direct/' + self.name
        self.raw_pub = node.create_publisher(UInt8MultiArray, prefix + '/rx', 10)
        self.status_pub = node.create_publisher(String, prefix + '/status', 10)
        self.sensor_pub = node.create_publisher(String, 'io/sensor_readings', 10)
        node.create_subscription(String, prefix + '/command', self.on_command, 10)

    def publish(self, quantity, value, unit, valid=True, checksum=True):
        self.sensor_pub.publish(
            json_message(
                dict(
                    receipt_stamp_sec=self.stamp_seconds(),
                    sensor_id=self.name,
                    quantity=quantity,
                    value=value,
                    unit=unit,
                    valid=bool(valid and self.confirmed and math.isfinite(value)),
                    checksum_verified=checksum,
                    sample_time_known=False,
                    detail='Direct serial server; NX receive timestamp',
                )
            )
        )
        self.last_valid = time.monotonic()
        self.detail = (
            'Sensor frame received; sample time unknown'
            if valid
            else 'Sensor returned invalid measurement'
        )

    def receive(self, data):
        if self.kind == 'depth_ascii':
            for temperature, depth in self.stream.feed(data):
                self.publish('temperature', temperature, 'degC', checksum=False)
                self.publish('depth', depth, 'm', checksum=False)
        elif self.kind == 'ultrasound_uart':
            for value, unit, valid in self.stream.feed(data):
                self.publish('range', value, unit, valid)
        elif self.kind == 'level_cr6061':
            self.buffer.extend(data)
            while b'\n' in self.buffer:
                line, _, tail = self.buffer.partition(b'\n')
                self.buffer = bytearray(tail)
                if not self.pending:
                    continue
                value, unit, valid = cr6061_response(bytes(line) + b'\n', self.address)
                self.pending = False
                quantity = 'level_adc' if unit == 'adc' else 'level_fraction'
                self.publish(quantity, value, unit, valid)
            if len(self.buffer) > 256:
                self.buffer.clear()
                raise ValueError('CR6061 overlong line')
        elif self.pending:
            for frame in self.stream.feed(data, self.address, self.count):
                self.pending = False
                registers = modbus_registers(frame, self.address, self.count)
                value, unit, valid = measurement(self.kind, registers, self.unit)
                self.publish(self.quantity, value, unit, valid)
                break

    def poll(self):
        packets = self.link.poll()
        now = time.monotonic()
        if self.generation != self.link.generation:
            self.generation = self.link.generation
            if self.stream is not None:
                self.stream.reset()
            self.buffer.clear()
            self.pending = False
            self.last_valid = None
        for data in packets:
            self.raw_pub.publish(UInt8MultiArray(data=list(data)))
            try:
                self.receive(data)
            except (ValueError, KeyError, OverflowError) as exc:
                self.errors += 1
                self.detail = str(exc)
        if not self.link.connected:
            self.last_valid = None
            self.pending = False
        if self.pending and now - self.sent_at > self.timeout:
            self.pending = False
            if self.stream is not None:
                self.stream.reset()
            self.buffer.clear()
            self.errors += 1
            # RTU没有事务ID；超时后留一段静默期。
            self.next_query = now + self.timeout
            self.detail = 'Sensor response timeout'
        if (
            self.request is not None
            and self.confirmed
            and self.link.connected
            and not self.pending
            and now >= self.next_query
        ):
            if self.stream is not None:
                self.stream.reset()
            self.buffer.clear()
            if self.link.send(self.request):
                self.pending = True
                self.sent_at = now
            self.next_query = now + self.period
        if now - self.last_status >= 0.2:
            self.last_status = now
            age = math.inf if self.last_valid is None else now - self.last_valid
            rejected = self.stream.rejected if self.stream is not None else 0
            self.status_pub.publish(
                json_message(
                    dict(
                        receipt_stamp_sec=self.stamp_seconds(),
                        sensor_id=self.name,
                        transport_connected=self.link.connected,
                        protocol_confirmed=self.confirmed,
                        data_fresh=self.link.connected
                        and age <= max(self.timeout, self.period) * 2,
                        last_valid_age_sec=age,
                        errors=self.errors + rejected,
                        rejected_commands=self.rejected_commands,
                        detail=self.link.error or self.detail,
                    )
                )
            )

    def on_command(self, message):
        try:
            request = json.loads(message.data)
            age = self.stamp_seconds() - request['stamp_sec']
            if not (
                self.kind == 'depth_ascii'
                and self.confirmed
                and self.config.get('tx_enabled', False)
                and self.link.connected
                and request['stamp_sec'] > 0
                and -0.05 <= age <= self.command_timeout
            ):
                raise ValueError('depth configuration gate')
            operation = request['operation']
            if operation == 'density_kg_m3':
                packet = depth_configuration(density_kg_m3=request['value'])
            elif operation == 'depth_offset_m':
                packet = depth_configuration(depth_offset_m=request['value'])
            else:
                raise ValueError('only density/offset configuration supported')
            if not self.link.send(packet):
                raise ValueError('sensor TX failed')
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            self.rejected_commands += 1
            self.detail = str(exc)

    def stamp_seconds(self):
        return self.node.get_clock().now().nanoseconds * 1e-9

    def close(self):
        self.link.close()
