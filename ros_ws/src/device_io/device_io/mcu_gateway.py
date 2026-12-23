"""MCU_A/B：固定四包协议、网络收发与ROS话题发布。

一个对象持有一块MCU的连接与缓存，由宿主节点调用poll和close。
外帧：AA55 | version=0 | type | uint16 LE长度 | 小端数据体 | CRC16-MODBUS LE。
"""

import json
import math
import struct
import time

from sensor_msgs.msg import BatteryState, JointState, Temperature
from std_msgs.msg import String, UInt8MultiArray
from vehicle_interfaces.msg import ActuatorCommand, DepthMeasurement, SafetyCommand

from .io_common import NetworkLink, crc16_modbus, json_message


# MCU字段、外帧与编解码

SCHEMAS = {
    'mcu_a_rx': [
        ('depth_m', 'f'),
        ('depth_valid', 'B'),
        ('temperature_c', 'f'),
        ('batt_id', 'B'),
        ('batt_voltage_v', 'f'),
        ('batt_current_a', 'f'),
        ('batt_soc_pct', 'f'),
        ('batt_temp_c', 'f'),
        ('bms_alarm_bitmap', 'B'),
        ('bms_online', 'B'),
        ('front_level_mm', 'f'),
        ('front_level_valid', 'B'),
        ('front_wave_height_m', '2f'),
        ('front_wave_valid', '2B'),
        ('front_actr_angle_deg', 'f'),
        ('front_actr_target_deg', 'f'),
        ('front_actr_motion_state', 'B'),
        ('front_buoy_pos_mm', 'f'),
        ('front_buoy_target_mm', 'f'),
        ('front_buoy_motion_state', 'B'),
        ('front_pump_out_state', 'B'),
        ('front_pump_target_speed_rpm', 'f'),
        ('front_valve_out_state', '2B'),
        ('front_mast_out_state', 'B'),
        ('front_mast_light_state', 'B'),
        ('rear_level_mm', 'f'),
        ('rear_level_valid', 'B'),
        ('rear_wave_height_m', '2f'),
        ('rear_wave_valid', '2B'),
        ('rear_actr_angle_deg', 'f'),
        ('rear_actr_target_deg', 'f'),
        ('rear_actr_motion_state', 'B'),
        ('rear_buoy_pos_mm', 'f'),
        ('rear_buoy_target_mm', 'f'),
        ('rear_buoy_motion_state', 'B'),
        ('rear_pump_out_state', 'B'),
        ('rear_pump_target_speed_rpm', 'f'),
        ('rear_valve_out_state', '2B'),
    ],
    'mcu_b_rx': [
        ('power_state', '7B'),
        ('current_a', '8f'),
        ('current_valid', '8B'),
        ('overcurrent_alarm', '8B'),
        ('k10_online', 'B'),
        ('leak_state', 'B'),
    ],
    'mcu_a_tx': [
        ('control_enable', 'B'),
        ('fold_enable', '2B'),
        ('fold_target_deg', '2f'),
        ('main_foil_enable', '4B'),
        ('main_foil_target_deg', '4f'),
        ('drive_select_request', '2B'),
        ('buoy_enable', '2B'),
        ('buoy_mode', '2B'),
        ('buoy_target_mm', '2f'),
        ('pump_enable', '2B'),
        ('pump_target_rpm', '2f'),
        ('valve_target', '4B'),
        ('mast_request', 'B'),
        ('mast_light_enable', 'B'),
        ('mast_light_color', 'B'),
    ],
    'mcu_b_tx': [
        ('power_request', '7B'),
        ('emergency_stop_request', 'B'),
        ('release_request', 'B'),
        ('release_request_id', 'I'),
    ],
}


PACKET_TYPES = {'mcu_a_rx': 0x01, 'mcu_b_rx': 0x02, 'mcu_a_tx': 0x81, 'mcu_b_tx': 0x82}
BODY_FIELDS = {
    name: [(key, struct.Struct('<' + fmt)) for key, fmt in fields]
    for name, fields in SCHEMAS.items()
}
SIZES = {name: sum(codec.size for _, codec in fields) for name, fields in BODY_FIELDS.items()}
PREFIXES = {
    name: b'\xaa\x55' + struct.pack('<BBH', 0, packet_type, SIZES[name])
    for name, packet_type in PACKET_TYPES.items()
}


def decode_body(name, data):
    if len(data) != SIZES[name]:
        raise ValueError(f'{name}: body length {len(data)} != {SIZES[name]}')
    result = {}
    offset = 0
    for key, codec in BODY_FIELDS[name]:
        values = codec.unpack_from(data, offset)
        result[key] = list(values) if len(values) > 1 else values[0]
        offset += codec.size
    return result


def encode_body(name, data):
    """按字段打包；struct负责数量、数值类型及整数范围。浮点null表示不更新。"""
    body = bytearray()
    for key, codec in BODY_FIELDS[name]:
        value = data[key]
        values = value if isinstance(value, (list, tuple)) else [value]
        if codec.format.endswith('f'):
            values = [math.nan if item is None else item for item in values]
        body.extend(codec.pack(*values))
    return bytes(body)


def encode_frame(name, body):
    if len(body) != SIZES[name]:
        raise ValueError('wrong fixed body size')
    frame = PREFIXES[name] + body
    return frame + struct.pack('<H', crc16_modbus(frame))


class FrameStream:
    """单一包型的半包/粘包重组；检查固定前缀和CRC后返回数据体。"""

    def __init__(self, name):
        self.prefix = PREFIXES[name]
        self.size = SIZES[name] + 8
        self.buffer = bytearray()
        self.rejected = 0
        self.discarded = 0

    def reset(self):
        self.buffer.clear()

    def feed(self, data):
        self.buffer.extend(data)
        bodies = []
        while self.buffer:
            start = self.buffer.find(b'\xaa\x55')
            if start < 0:
                keep = 1 if self.buffer[-1] == 0xAA else 0
                cut = len(self.buffer) - keep
                self.discarded += cut
                del self.buffer[:cut]
                break
            self.discarded += start
            del self.buffer[:start]
            if len(self.buffer) < 6:
                break
            if self.buffer[:6] != self.prefix:
                self.rejected += 1
                del self.buffer[0]
                continue
            if len(self.buffer) < self.size:
                break
            frame = self.buffer[: self.size]
            if crc16_modbus(frame[:-2]) != int.from_bytes(frame[-2:], 'little'):
                self.rejected += 1
                del self.buffer[0]
                continue
            bodies.append(bytes(frame[6:-2]))
            del self.buffer[: self.size]
        return bodies


# MCU收发与ROS发布

ACTUATOR_TARGETS = (
    ('fold_enable', 'fold_target_deg'),
    ('main_foil_enable', 'main_foil_target_deg'),
    ('buoy_enable', 'buoy_target_mm'),
    ('pump_enable', 'pump_target_rpm'),
)


class McuGateway:

    def __init__(self, node, board, config):
        """复用宿主节点的DDS接口；由宿主调用poll和close。"""
        self.node = node
        self.name = 'mcu_' + board + '_gateway'
        self.board = board
        self.config = config
        self.link = NetworkLink(self.config['transport'])
        self.confirmed = bool(self.config.get('protocol_confirmed', False))
        self.tx_enabled = bool(self.config.get('tx_enabled', False))
        self.timeout = float(self.config.get('rx_timeout_sec', 1.0))
        self.command_timeout = float(self.config.get('command_timeout_sec', 0.25))
        if not 0.01 <= self.timeout <= 60 or not 0.01 <= self.command_timeout <= 5:
            raise ValueError('invalid IO freshness timeout')
        self.last_valid = None
        self.rejected_frames = 0
        self.rejected_commands = 0
        self.generation = -1
        self.detail = 'No validated data received'
        self.last_status = 0.0
        prefix = 'io/' + self.name
        self.raw_pub = node.create_publisher(UInt8MultiArray, prefix + '/rx', 10)
        self.link_pub = node.create_publisher(String, prefix + '/status', 10)
        self.rx_name = 'mcu_' + board + '_rx'
        self.tx_name = 'mcu_' + board + '_tx'
        self.stream = FrameStream(self.rx_name)
        calibration = self.config.get('depth', {})
        self.depth_calibration = None
        if self.confirmed and calibration.get('calibrated', False):
            values = [
                float(calibration[k])
                for k in ('scale', 'offset_m', 'variance_m2', 'upstream_age_bound_sec')
            ]
            if (
                not all((math.isfinite(v) for v in values))
                or values[0] == 0
                or values[2] <= 0
                or (not 0 < values[3] <= self.timeout)
            ):
                raise ValueError(
                    'invalid depth calibration or upstream age bound exceeds RX timeout'
                )
            self.depth_calibration = calibration
        self.telemetry_pub = node.create_publisher(String, 'io/mcu_' + board + '/telemetry', 10)
        self.sensor_pub = node.create_publisher(String, 'io/sensor_readings', 10)
        node.create_subscription(String, 'io/mcu_' + board + '/command', self.on_command, 10)
        if board == 'a':
            self.depth_pub = node.create_publisher(DepthMeasurement, 'navigation/input/depth', 10)
            self.depth_sensor_pub = node.create_publisher(DepthMeasurement, 'sensors/depth', 10)
            self.mechanism_pub = node.create_publisher(JointState, 'io/mcu_a/mechanism', 10)
            self.battery_pub = node.create_publisher(BatteryState, 'io/mcu_a/battery', 10)
            self.temperature_pub = node.create_publisher(
                Temperature, 'sensors/water_temperature', 10
            )
            node.create_subscription(
                ActuatorCommand, 'actuators/mcu_a/command', self.on_actuator_command, 10
            )
        else:
            self.power_pub = node.create_publisher(String, 'io/mcu_b/power', 10)
            self.safety_pub = node.create_publisher(String, 'io/mcu_b/safety_io', 10)
            node.create_subscription(SafetyCommand, 'actuators/mcu_b/command', self.on_safety, 10)

    def poll(self):
        """一次上行流程：收字节→原始记录→解析/发布→更新链路状态。5ms是轮询周期，不是传感器采样周期。"""
        packets = self.link.poll()
        if self.generation != self.link.generation:
            self.generation = self.link.generation
            self.last_valid = None
            self.stream.reset()
        for data in packets:
            self.raw_pub.publish(UInt8MultiArray(data=list(data)))
            self.receive(data)
        if not self.link.connected:
            self.last_valid = None
        now = time.monotonic()
        if now - self.last_status >= 0.2:
            self.last_status = now
            age = math.inf if self.last_valid is None else now - self.last_valid
            status = {
                "receipt_stamp_sec": self.stamp_seconds(),
                "device": self.name,
                "transport_connected": self.link.connected,
                "protocol_confirmed": self.confirmed,
                "data_fresh": self.link.connected and age <= self.timeout,
                "measurement_time_known": False,
                "last_valid_age_sec": age,
                "rx_packets": self.link.rx_packets,
                "tx_packets": self.link.tx_packets,
                "rejected_frames": self.rejected_frames,
                "rejected_commands": self.rejected_commands,
                "transport_errors": self.link.errors,
                "rejected_peers": self.link.rejected_peers,
                "detail": self.link.error or self.detail,
            }
            self.link_pub.publish(json_message(status))

    def receive(self, data):
        """一次MCU帧流程：外帧检查→数据体解码→发布整包和各测量。"""
        old = self.stream.rejected
        bodies = self.stream.feed(data)
        self.rejected_frames += self.stream.rejected - old
        for body in bodies:
            values = decode_body(self.rx_name, body)
            stamp = self.node.get_clock().now().to_msg()
            envelope = dict(
                receipt_stamp_sec=self.stamp_seconds(),
                sample_time_known=False,
                protocol_confirmed=self.confirmed,
                body=values,
            )
            self.telemetry_pub.publish(json_message(envelope))
            self.last_valid = time.monotonic()
            self.detail = 'Validated frame; stamp is NX receive time, not sensor sample time'
            if self.board == 'a':
                self.publish_a(values, stamp)
            else:
                self.power_pub.publish(json_message(envelope))
                self.safety_pub.publish(json_message(envelope))

    def publish_a(self, v, stamp):
        """将A板字段转换为传感器话题；深度满足标定条件后才进入导航。"""
        self.reading(stamp, 'depth', 'depth', v['depth_m'], 'm', v['depth_valid'])
        self.reading(stamp, 'water_temperature', 'temperature', v['temperature_c'], 'degC', True)
        for part in ('front', 'rear'):
            self.reading(
                stamp,
                part + '_level',
                'level',
                v[part + '_level_mm'] * 0.001,
                'm',
                v[part + '_level_valid'],
            )
            self.reading(
                stamp, part + '_encoder', 'angle', v[part + '_actr_angle_deg'], 'deg', True
            )
            self.reading(
                stamp,
                part + '_displacement',
                'position',
                v[part + '_buoy_pos_mm'] * 0.001,
                'm',
                True,
            )
            for index in range(2):
                self.reading(
                    stamp,
                    f'{part}_wave_{index + 1}',
                    'wave_height',
                    v[part + '_wave_height_m'][index],
                    'm',
                    v[part + '_wave_valid'][index],
                )
        depth = DepthMeasurement()
        depth.header.stamp = stamp
        depth.header.frame_id = 'sensor_depth'
        depth.depth_m = float(v['depth_m'])
        depth.valid = bool(v['depth_valid'] and self.confirmed and math.isfinite(depth.depth_m))
        self.depth_sensor_pub.publish(depth)
        calibration = self.depth_calibration
        if calibration is not None:
            depth.header.frame_id = 'map_ned'
            depth.depth_m = depth.depth_m * float(calibration['scale']) + float(
                calibration['offset_m']
            )
            depth.variance_m2 = float(calibration['variance_m2'])
            depth.valid = bool(depth.valid and math.isfinite(depth.depth_m))
            self.depth_pub.publish(depth)
        joint = JointState()
        joint.header.stamp = stamp
        joint.header.frame_id = 'base_link'
        for part in ('front', 'rear'):
            value = v[part + '_actr_angle_deg']
            if self.confirmed and math.isfinite(value):
                joint.name.append(part + '_fold_sensor')
                joint.position.append(math.radians(value))
        self.mechanism_pub.publish(joint)
        battery = BatteryState()
        battery.header.stamp = stamp
        battery.present = bool(v['bms_online'] and self.confirmed)
        battery.voltage = float(v['batt_voltage_v']) if battery.present else math.nan
        battery.current = -float(v['batt_current_a']) if battery.present else math.nan
        battery.percentage = float(v['batt_soc_pct']) / 100 if battery.present else math.nan
        battery.temperature = float(v['batt_temp_c']) if battery.present else math.nan
        battery.charge = battery.capacity = battery.design_capacity = math.nan
        self.battery_pub.publish(battery)
        if self.confirmed and math.isfinite(v['temperature_c']):
            temp = Temperature()
            temp.header.stamp = stamp
            temp.temperature = float(v['temperature_c'])
            temp.variance = 0.0
            self.temperature_pub.publish(temp)

    def reading(self, stamp, name, quantity, value, unit, valid):
        self.sensor_pub.publish(
            json_message(
                dict(
                    receipt_stamp_sec=stamp.sec + stamp.nanosec * 1e-09,
                    sensor_id=name,
                    quantity=quantity,
                    value=value,
                    unit=unit,
                    valid=bool(valid and self.confirmed and math.isfinite(value)),
                    checksum_verified=True,
                    sample_time_known=False,
                    detail='MCU aggregate; sensor acquisition time unavailable',
                )
            )
        )

    def on_actuator_command(self, message):
        """总禁用可转发；完整运动目标需按MCU与独立主推电调路径拆分，当前未接通。"""
        if not message.enabled:
            body = {}
            for key, fmt in SCHEMAS[self.tx_name]:
                count = int(fmt[:-1] or 1)
                value = None if fmt[-1] == 'f' else 255
                body[key] = [value] * count if count > 1 else value
            body['control_enable'] = 0
            self.send_command(message.header.stamp.sec + message.header.stamp.nanosec * 1e-09, body)
            return
        self.rejected_commands += 1
        self.detail = 'ActuatorCommand routing incomplete: RPM-to-thrust controller interface and MCU mechanism feedback need integration'

    def on_safety(self, message):
        if not message.emergency_stop:
            return
        self.send_command(
            message.header.stamp.sec + message.header.stamp.nanosec * 1e-09,
            dict(
                power_request=[0] * 7,
                emergency_stop_request=1,
                release_request=0,
                release_request_id=0,
            ),
        )

    def on_command(self, message):
        """DDS入口只解析JSON；内部命令直接调用send_command。"""
        try:
            request = json.loads(message.data)
            self.send_command(request['stamp_sec'], request['body'])
        except (ValueError, KeyError, TypeError) as exc:
            self.rejected_commands += 1
            self.detail = str(exc)

    def send_command(self, stamp, body):
        """统一发送入口：使能/时效、安装限值、打包和发送。"""
        try:
            age = self.stamp_seconds() - stamp
            if not (
                self.confirmed
                and self.tx_enabled
                and self.link.connected
                and stamp > 0
                and -0.05 <= age <= self.command_timeout
            ):
                raise ValueError('TX rejected: profile, enable, age or transport')
            packet = encode_frame(self.tx_name, encode_body(self.tx_name, body))
            if self.board == 'a':
                for enable, target in ACTUATOR_TARGETS:
                    for flag, value in zip(body[enable], body[target]):
                        if value is None or math.isnan(value):
                            if flag == 1:
                                raise ValueError('enabled actuator needs a target: ' + target)
                            continue
                        low, high = self.config['command_limits'][target]
                        if not low <= value <= high:
                            raise ValueError('out-of-range command: ' + target)
            else:
                if body['emergency_stop_request'] == 0 and not self.config.get(
                    'allow_clear_stop', False
                ):
                    raise ValueError('stop-latch clear capability disabled')
                if body['release_request'] and not self.config.get('allow_release', False):
                    raise ValueError('release capability disabled')
                if body['power_request'][6] and not self.config.get('allow_jetson_power', False):
                    raise ValueError('self-power switching disabled')
            if not self.link.send(packet):
                raise ValueError('TX failed; no stale command queued')
            return True
        except (ValueError, KeyError, TypeError, OverflowError, struct.error) as exc:
            self.rejected_commands += 1
            self.detail = str(exc)
            return False

    def stamp_seconds(self):
        return self.node.get_clock().now().nanoseconds * 1e-09

    def close(self):
        self.link.close()
