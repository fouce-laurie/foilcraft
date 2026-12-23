"""HiPNUC惯导：HI91/HI83协议、FRD/NED换算与独立ROS节点。

从独立网转串接收字节，发布Imu和接收诊断。
"""

import binascii
import math
from pathlib import Path
import struct
import time

import rclpy
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Imu
from std_msgs.msg import String, UInt8MultiArray
import yaml

from .io_common import NetworkLink, json_message


# HiPNUC报文解析与坐标换算

def crc16_xmodem(data):
    return binascii.crc_hqx(data, 0)


HI83_FIELDS = (
    ('acc_mps2', '3f'), ('gyr_rps', '3f'), ('mag_ut', '3f'),
    ('rpy_deg', '3f'), ('quat_wxyz', '4f'), ('system_time_us', 'Q'),
    ('utc_raw', '8B'), ('air_pressure_pa', 'f'), ('temperature_c', 'f'),
    ('inclination_deg', '3f'), ('heave_surge_sway_m', '3f'),
    ('heave_surge_sway_hz', '3f'),
)


def decode_payload(data):
    if not data:
        raise ValueError('empty INS payload')
    tag = data[0]
    if tag == 0x91:
        if len(data) != 76:
            raise ValueError('HI91 payload must be 76 bytes')
        result = dict(tag=tag, main_status=struct.unpack_from('<H', data, 1)[0],
                      temperature_c=struct.unpack_from('<b', data, 3)[0],
                      air_pressure_pa=struct.unpack_from('<f', data, 4)[0],
                      system_time_ms=struct.unpack_from('<I', data, 8)[0])
        for name, offset, count, scale in (
                ('acc_mps2', 12, 3, 9.8), ('gyr_rps', 24, 3, math.pi / 180),
                ('mag_ut', 36, 3, 1), ('rpy_deg', 48, 3, 1),
                ('quat_wxyz', 60, 4, 1)):
            result[name] = tuple(v * scale for v in struct.unpack_from('<' + str(count) + 'f', data, offset))
        return result
    if tag != 0x83:
        return None
    if len(data) < 8:
        raise ValueError('short HI83 header')
    _, status, ins_status, bitmap = struct.unpack_from('<BHBI', data)
    if bitmap & ~0xFFF:
        raise ValueError('undefined HI83 bitmap bits')
    result = dict(tag=tag, main_status=status, ins_status=ins_status, data_bitmap=bitmap)
    offset = 8
    for bit, (name, fmt) in enumerate(HI83_FIELDS):
        if not bitmap & (1 << bit):
            continue
        size = struct.calcsize('<' + fmt)
        if offset + size > len(data):
            raise ValueError('truncated HI83 segment')
        values = struct.unpack_from('<' + fmt, data, offset)
        result[name] = values[0] if len(values) == 1 else values
        offset += size
    if offset != len(data):
        raise ValueError('HI83 length does not match bitmap')
    return result


class InsStream:
    """重组半帧/粘包；坏长度/CRC仅丢一字节以恢复同步。"""

    def __init__(self):
        self.buffer = bytearray()
        self.rejected = 0
        self.unknown = 0

    def reset(self):
        self.buffer.clear()

    def feed(self, data):
        self.buffer.extend(data)
        result = []
        while self.buffer:
            index = self.buffer.find(b'\x5a\xa5')
            if index < 0:
                self.buffer[:] = self.buffer[-1:] if self.buffer[-1] == 0x5A else b''
                break
            del self.buffer[:index]
            if len(self.buffer) < 6:
                break
            length, crc = struct.unpack_from('<HH', self.buffer, 2)
            if not 1 <= length <= 512:
                self.rejected += 1
                del self.buffer[0]
                continue
            if len(self.buffer) < length + 6:
                break
            payload = bytes(self.buffer[6:6 + length])
            if crc16_xmodem(bytes(self.buffer[:4]) + payload) != crc:
                self.rejected += 1
                del self.buffer[0]
                continue
            del self.buffer[:6 + length]
            try:
                sample = decode_payload(payload)
            except ValueError:
                self.rejected += 1
                continue
            if sample is None:
                self.unknown += 1
            else:
                result.append(sample)
        return result


def quaternion_multiply(a, b):
    """Hamilton product，顺序 WXYZ。"""
    w, x, y, z = a
    v, i, j, k = b
    return (w*v-x*i-y*j-z*k, w*i+x*v+y*k-z*j,
            w*j-x*k+y*v+z*i, w*k+x*j-y*i+z*v)


def to_ned_frd(sample, coord, yaw_offset_deg):
    """q_NED_FRD = q_NED_outputWorld * q_outputWorld_outputBody * q_outputBody_FRD。

    URFR须已在设备内补偿安装方向。COORD0的world为ENU；COORD4遵循
    REP-103。yaw_offset_deg把已确认的设备水平参考旋转到真北（顺时针正）。
    """
    if coord not in (0, 4) or not math.isfinite(yaw_offset_deg):
        raise ValueError('unsupported INS coordinate configuration')
    q = sample.get('quat_wxyz', ())
    gyro = sample.get('gyr_rps', ())
    if len(q) != 4 or len(gyro) != 3 or not all(math.isfinite(v) for v in (*q, *gyro)):
        raise ValueError('INS requires finite quaternion and angular velocity')
    norm = math.sqrt(sum(v*v for v in q))
    if not 0.9 <= norm <= 1.1:
        raise ValueError('INS quaternion is not unit length')
    q = tuple(v / norm for v in q)
    s = math.sqrt(0.5)
    enu_to_ned = (0., s, s, 0.)
    body_inverse = enu_to_ned if coord == 0 else (0., 1., 0., 0.)
    half_yaw = math.radians(yaw_offset_deg) / 2
    offset = (math.cos(half_yaw), 0., 0., math.sin(half_yaw))
    orientation = quaternion_multiply(offset, quaternion_multiply(
        enu_to_ned, quaternion_multiply(q, body_inverse)))

    def vector(values):
        if coord == 0:
            return (values[1], values[0], -values[2])
        return (values[0], -values[1], -values[2])

    acc = sample.get('acc_mps2', ())
    acceleration = vector(acc) if len(acc) == 3 and all(math.isfinite(v) for v in acc) else None
    return orientation, vector(gyro), acceleration


# 惯导ROS节点

class InsGateway(Node):
    def __init__(self):
        super().__init__('ins_gateway')
        from ament_index_python.packages import get_package_share_directory
        default = str(Path(get_package_share_directory('device_io')) / 'config/io.yaml')
        self.declare_parameter('io_config_file', default, ParameterDescriptor(read_only=True))
        content = yaml.safe_load(Path(self.get_parameter('io_config_file').value).read_text(encoding='utf8'))
        self.config = content['ins_gateway']
        self.coord = self.config['coord']
        if type(self.coord) is not int or self.coord not in (0, 4):
            raise ValueError('INS coord must match device COORD 0 or 4 readback')
        self.timeout = float(self.config['rx_timeout_sec'])
        self.age_bound = float(self.config['upstream_age_bound_sec'])
        self.yaw_offset = float(self.config['yaw_offset_ned_deg'])
        if not (math.isfinite(self.timeout) and 0 < self.timeout <= 10
                and math.isfinite(self.age_bound) and 0 <= self.age_bound < self.timeout
                and math.isfinite(self.yaw_offset)):
            raise ValueError('invalid INS timeout / upstream age bound / yaw offset')
        self.confirmed = all(self.config.get(name, False) is True for name in (
            'protocol_confirmed', 'installation_confirmed', 'heading_reference_confirmed'))
        self.link = NetworkLink(self.config['transport'])
        self.stream = InsStream()
        self.generation = -1
        self.last_valid = None
        self.last_status = 0.
        self.device_times = {}
        self.valid_frames = 0
        self.rejected_samples = 0
        self.detail = 'waiting for HiPNUC data'
        self.sensors_ins_pub = self.create_publisher(Imu, 'sensors/ins', qos_profile_sensor_data)
        self.navigation_pub = self.create_publisher(Imu, 'navigation/input/ins', qos_profile_sensor_data)
        self.raw_pub = self.create_publisher(UInt8MultiArray, 'io/ins/rx', 10)
        self.telemetry_pub = self.create_publisher(String, 'io/ins/telemetry', 10)
        self.status_pub = self.create_publisher(String, 'io/ins/status', 10)
        self.create_timer(.005, self.poll)
        if not self.confirmed or not self.age_bound:
            self.get_logger().warn('INS尚未确认协议/安装/真北参考/上游年龄界限；仅输出接收诊断')

    def invalidate(self):
        self.last_valid = None
        # 新鲜的无效样本使导航层立即清空上一条INS；全零四元数亦无效。
        message = Imu()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'base_link'
        message.orientation_covariance[0] = -1.
        message.angular_velocity_covariance[0] = -1.
        message.linear_acceleration_covariance[0] = -1.
        self.sensors_ins_pub.publish(message)
        self.navigation_pub.publish(message)

    def check_time(self, sample):
        """只检查设备时间推进；绝不将开机时间或当日毫秒冒充ROS时间。"""
        tag = sample['tag']
        unsynced = bool(sample['main_status'] & 0x800)
        key = 'system_time_ms' if tag == 0x91 else 'system_time_us'
        if key not in sample:
            raise ValueError('INS navigation sample requires device timestamp')
        value = sample[key]
        if tag == 0x91 and value >= 86400000:
            raise ValueError('HI91 timestamp outside one day')
        previous = self.device_times.get(tag)
        self.device_times[tag] = (value, unsynced)
        if previous is None or (tag == 0x91 and previous[1] != unsynced):
            return
        delta = value - previous[0]
        if tag == 0x91:
            delta = (delta + 86400000) % 86400000
        limit = self.timeout * (1000 if tag == 0x91 else 1000000)
        if delta <= 0 or delta > limit:
            raise ValueError('INS timestamp repeated, reordered or discontinuous; realigning')

    def receive(self, sample):
        self.valid_frames += 1
        self.telemetry_pub.publish(json_message(dict(
            receipt_stamp_sec=self.get_clock().now().nanoseconds * 1e-9,
            sample_time_known=False, checksum_verified=True, sample=sample)))
        try:
            self.check_time(sample)
            if not self.confirmed or self.age_bound <= 0:
                raise ValueError('INS protocol/installation/heading/upstream age not confirmed')
            status = sample['main_status']
            if status & 7 != self.coord:
                raise ValueError('INS COORD differs from configured readback')
            # WB_CONV/ATT_CONV/saturation invalid; MAG_DIST matters when aiding is active.
            if status & 0xE8 or (status & 0x400 and status & 0x10):
                raise ValueError('INS not converged, saturated or magnetic disturbance')
            orientation, angular, acceleration = to_ned_frd(sample, self.coord, self.yaw_offset)
        except ValueError as exc:
            self.rejected_samples += 1
            self.detail = str(exc)
            self.invalidate()
            return
        message = Imu()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'base_link'  # 本项目此frame使用FRD，姿态参考NED。
        message.orientation.w, message.orientation.x, message.orientation.y, message.orientation.z = orientation
        message.angular_velocity.x, message.angular_velocity.y, message.angular_velocity.z = angular
        if acceleration is None:
            message.linear_acceleration_covariance[0] = -1.
        else:
            message.linear_acceleration.x, message.linear_acceleration.y, message.linear_acceleration.z = acceleration
        # 全零协方差按ROS表示未知；navigation_fusion使用其显式默认方差。
        self.sensors_ins_pub.publish(message)
        self.navigation_pub.publish(message)
        self.last_valid = time.monotonic()
        self.detail = 'FRD/NED attitude; ROS receipt timestamp, bounded upstream age'

    def poll(self):
        packets = self.link.poll()
        now = time.monotonic()
        if self.generation != self.link.generation:
            self.generation = self.link.generation
            self.stream.reset()
            self.device_times.clear()
            self.invalidate()
        for data in packets:
            self.raw_pub.publish(UInt8MultiArray(data=list(data)))
            for sample in self.stream.feed(data):
                self.receive(sample)
        if self.last_valid is not None and (
                not self.link.connected or now - self.last_valid > self.timeout - self.age_bound):
            self.detail = 'INS disconnected or data timeout'
            self.invalidate()
        if now - self.last_status >= .2:
            self.last_status = now
            age = None if self.last_valid is None else max(0., now - self.last_valid)
            self.status_pub.publish(json_message(dict(
                receipt_stamp_sec=self.get_clock().now().nanoseconds * 1e-9,
                transport_connected=self.link.connected, configuration_confirmed=self.confirmed,
                data_fresh=age is not None and self.link.connected,
                last_valid_age_sec=age, upstream_age_bound_sec=self.age_bound,
                valid_frames=self.valid_frames, rejected_samples=self.rejected_samples,
                rejected_frames=self.stream.rejected, unknown_frames=self.stream.unknown,
                rx_packets=self.link.rx_packets, rejected_peers=self.link.rejected_peers,
                transport_errors=self.link.errors, detail=self.link.error or self.detail)))

    def destroy_node(self):
        self.link.close()
        return super().destroy_node()


def main():
    rclpy.init()
    node = None
    try:
        node = InsGateway()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
