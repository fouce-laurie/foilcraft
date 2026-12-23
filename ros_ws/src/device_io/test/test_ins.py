"""HiPNUC manual vector, malformed streams, coordinates and actual ROS/UDP IO."""
import copy
import math
from pathlib import Path
import socket
import struct
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.ins_gateway import (HI83_FIELDS, InsStream, crc16_xmodem,
                                    decode_payload, to_ned_frd)

# Manual 2.2.1, page 8: keep the manufacturer's bytes/CRC independent of our encoder.
MANUAL = bytes.fromhex('''
5A A5 4C 00 18 4A 91 08 14 23 09 A2 C4 47 08 15 1C 00 CC E8 61 BE
9A 35 56 3E 65 EA 72 3F 31 D0 7C BD 75 DD C5 BB 6B D7 24 BC 89 88 FC 40
01 00 6A 41 AB 2A 70 C2 96 D4 50 41 ED 03 43 41 41 F4 F4 C2 CC CA F8 BE
73 6A 19 BE F0 00 1C 3D 8D 37 5C 3F''')


def frame(payload):
    prefix = b'\x5a\xa5' + struct.pack('<H', len(payload))
    return prefix + struct.pack('<H', crc16_xmodem(prefix + payload)) + payload


def hi91(stamp=1000, status=0x800):
    data = bytearray(76)
    struct.pack_into('<BHbfI', data, 0, 0x91, status, 25, 100000., stamp)
    struct.pack_into('<3f', data, 12, 0., 0., 1.)
    struct.pack_into('<3f', data, 24, 1., 2., 3.)
    struct.pack_into('<4f', data, 60, 1., 0., 0., 0.)
    return frame(data)


def hi83(stamp=1000000, bitmap=0x3B):
    values = [(0., 0., 9.8), (0.1, 0.2, 0.3), (10., 20., 30.),
              (0., 0., 0.), (1., 0., 0., 0.), (stamp,),
              (26, 11, 27, 12, 30, 100, 0, 0), (100000.,), (25.,),
              (0., 0., 0.), (1., 2., 3.), (0.1, 0.2, 0.3)]
    payload = struct.pack('<BHBI', 0x83, 0x800, 0, bitmap)
    for bit, (_, fmt) in enumerate(HI83_FIELDS):
        if bitmap & (1 << bit):
            payload += struct.pack('<' + fmt, *values[bit])
    return frame(payload)


class InsProtocolTests(unittest.TestCase):
    def test_manual_crc_and_values(self):
        self.assertEqual(crc16_xmodem(b'123456789'), 0x31C3)
        self.assertEqual(len(MANUAL), 82)
        self.assertEqual(crc16_xmodem(MANUAL[:4] + MANUAL[6:]), 0x4A18)
        sample = InsStream().feed(MANUAL)[0]
        self.assertEqual(sample['main_status'], 0x1408)
        self.assertEqual(sample['temperature_c'], 35)
        self.assertEqual(sample['system_time_ms'], 1840392)
        self.assertAlmostEqual(sample['acc_mps2'][0], -0.2206 * 9.8, places=3)
        self.assertAlmostEqual(sample['gyr_rps'][0], math.radians(-0.0617), places=5)
        self.assertAlmostEqual(sample['quat_wxyz'][0], -0.4859, places=4)

    def test_fragmentation_noise_crc_and_resync(self):
        for split in range(83):
            stream = InsStream()
            self.assertEqual(len(stream.feed(MANUAL[:split]) + stream.feed(MANUAL[split:])), 1)
        bad = bytearray(MANUAL)
        bad[70] ^= 1
        stream = InsStream()
        samples = stream.feed(b'OK\r\n\x5a\xa5\xff\xff\x00\x00' + bad + hi91() + MANUAL)
        self.assertEqual(len(samples), 2)
        self.assertEqual(stream.rejected, 2)
        stream.feed(b'x' * 100000 + b'\x5a')
        self.assertEqual(stream.buffer, b'\x5a')
        self.assertEqual(len(stream.feed(MANUAL[1:])), 1)

    def test_hi83_bitmap_offsets_optional_fields_and_si_units(self):
        for bitmap in (0, 1, 2, 0x10, 0x3B, 0xFFF):
            sample = InsStream().feed(hi83(bitmap=bitmap))[0]
            self.assertEqual(sample['data_bitmap'], bitmap)
            if bitmap & 2:
                self.assertAlmostEqual(sample['gyr_rps'][0], .1)
        full = InsStream().feed(hi83(bitmap=0xFFF))[0]
        self.assertEqual(full['system_time_us'], 1000000)
        self.assertEqual(full['temperature_c'], 25.)
        self.assertEqual(full['heave_surge_sway_m'], (1., 2., 3.))
        self.assertEqual(len(hi83(bitmap=0xFFF)), 138)
        self.assertEqual(len(hi83()), 74)

    def test_malformed_payloads_and_unknown_tags(self):
        for payload in (b'\x91', b'\x83', struct.pack('<BHBI', 0x83, 0, 0, 0x1000),
                        struct.pack('<BHBI', 0x83, 0, 0, 1),
                        struct.pack('<BHBI', 0x83, 0, 0, 0) + b'\x00'):
            stream = InsStream()
            self.assertEqual(stream.feed(frame(payload) + hi91())[0]['tag'], 0x91)
            self.assertEqual(stream.rejected, 1)
        stream = InsStream()
        self.assertEqual(len(stream.feed(frame(b'\xff') + hi91())), 1)
        self.assertEqual(stream.unknown, 1)

    def test_coordinates_and_heading_offset(self):
        sample = dict(quat_wxyz=(1., 0., 0., 0.), gyr_rps=(1., 2., 3.), acc_mps2=(4., 5., 6.))
        q, gyro, acc = to_ned_frd(sample, 0, 0.)
        self.assertAlmostEqual(abs(q[0]), 1.)  # RFU aligned ENU = forward north, right east.
        self.assertEqual(gyro, (2., 1., -3.))
        self.assertEqual(acc, (5., 4., -6.))
        q, gyro, acc = to_ned_frd(sample, 4, 0.)
        self.assertAlmostEqual(2 * math.atan2(q[3], q[0]) % (2 * math.pi), math.pi / 2)
        self.assertEqual(gyro, (1., -2., -3.))
        self.assertEqual(acc, (4., -5., -6.))
        q, _, _ = to_ned_frd(sample, 0, 90.)
        self.assertAlmostEqual(2 * math.atan2(q[3], q[0]) % (2 * math.pi), math.pi / 2)
        # RFU positive roll rotates about Y; becomes positive FRD roll about X.
        angle = .4
        sample['quat_wxyz'] = (math.cos(angle / 2), 0., math.sin(angle / 2), 0.)
        q, _, _ = to_ned_frd(sample, 0, 0.)
        self.assertAlmostEqual(2 * math.atan2(q[1], q[0]) % (2 * math.pi), angle)

    def test_bad_quaternion_and_missing_values(self):
        for q in ((0., 0., 0., 0.), (2., 0., 0., 0.), (math.nan, 0., 0., 1.)):
            with self.assertRaises(ValueError):
                to_ned_frd(dict(quat_wxyz=q, gyr_rps=(0., 0., 0.)), 0, 0.)
        with self.assertRaises(ValueError):
            to_ned_frd({}, 0, 0.)


class InsRosTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import rclpy
        cls.rclpy = rclpy
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        cls.rclpy.shutdown()

    def setUp(self):
        from device_io.ins_gateway import InsGateway
        from rclpy.parameter import Parameter
        from unittest.mock import patch
        self.folder = tempfile.TemporaryDirectory(prefix='foilcraft_ins_test_')
        self.peer = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.peer.bind(('127.0.0.1', 0))
        import yaml
        self.config = copy.deepcopy(yaml.safe_load((Path(__file__).resolve().parents[1] / 'config/io.yaml').read_text()))
        setting = self.config['ins_gateway']
        setting.update(protocol_confirmed=True, installation_confirmed=True,
                       heading_reference_confirmed=True, upstream_age_bound_sec=.01)
        setting['transport'].update(enabled=True, bind_host='127.0.0.1', bind_port=0,
                                    peer_port=self.peer.getsockname()[1])
        path = Path(self.folder.name) / 'io.yaml'
        path.write_text(yaml.safe_dump(self.config))
        # Use the real Node and its normal config-file parameter, isolated to localhost.
        from rclpy.node import Node
        original_init = Node.__init__
        def node_init(node, name):
            original_init(node, name, parameter_overrides=[Parameter('io_config_file', value=str(path))])
        with patch.object(Node, '__init__', node_init):
            self.node = InsGateway()
        self.node.poll()
        self.destination = self.node.link.sock.getsockname()

    def tearDown(self):
        self.node.destroy_node()
        self.peer.close()
        self.folder.cleanup()

    def send(self, data):
        self.peer.sendto(data, self.destination)
        self.node.poll()

    def test_real_udp_dds_navigation_and_timeout(self):
        from rclpy.node import Node
        from rclpy.qos import qos_profile_sensor_data
        from sensor_msgs.msg import Imu
        observer = Node('ins_test_observer')
        messages = []
        sub = observer.create_subscription(Imu, 'navigation/input/ins', messages.append, qos_profile_sensor_data)
        deadline = time.monotonic() + 3.
        while time.monotonic() < deadline and self.node.navigation_pub.get_subscription_count() == 0:
            self.rclpy.spin_once(observer, timeout_sec=.01)
        try:
            self.assertGreater(self.node.navigation_pub.get_subscription_count(), 0)
            self.send(hi91(1000)[:25])
            self.assertIsNone(self.node.last_valid)
            self.send(hi91(1000)[25:])
            deadline = time.monotonic() + 2.
            while time.monotonic() < deadline and not messages:
                self.rclpy.spin_once(observer, timeout_sec=.01)
            msg = messages[-1]
            self.assertEqual(msg.header.frame_id, 'base_link')
            self.assertAlmostEqual(abs(msg.orientation.w), 1.)
            self.assertAlmostEqual(msg.angular_velocity.x, math.radians(2.))
            self.assertAlmostEqual(msg.linear_acceleration.z, -9.8)
            self.assertGreater(msg.header.stamp.sec, 0)
            # Feed actual gateway message to existing fusion input validation.
            sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'src/navigation'))
            from navigation.navigation_fusion import NavigationFusion
            fusion = NavigationFusion()
            self.addCleanup(fusion.destroy_node)
            fusion.on_ins(msg)
            self.assertIsNotNone(fusion.samples['ins'])
            self.node.last_valid = time.monotonic() - self.node.timeout
            self.node.poll()
            deadline = time.monotonic() + 1.
            while time.monotonic() < deadline and messages[-1].orientation_covariance[0] != -1.:
                self.rclpy.spin_once(observer, timeout_sec=.01)
            self.assertEqual(messages[-1].orientation_covariance[0], -1.)
            fusion.on_ins(messages[-1])
            self.assertIsNone(fusion.samples['ins'])
            self.assertIsNone(self.node.last_valid)
        finally:
            observer.destroy_subscription(sub)
            observer.destroy_node()

    def test_device_faults_and_configuration_gates(self):
        self.send(hi91())
        self.assertIsNotNone(self.node.last_valid)
        for status in (0x808, 0x820, 0x840, 0x880, 0xC10, 0x804):
            self.send(hi91(1010 + status, status))
            self.assertIsNone(self.node.last_valid)
        self.node.device_times.clear()
        self.send(hi91())
        self.assertIsNotNone(self.node.last_valid)
        self.send(hi91())
        self.assertIsNone(self.node.last_valid)
        self.send(hi91(1010))
        self.assertIsNotNone(self.node.last_valid)
        self.node.confirmed = False
        self.send(hi91(1020))
        self.assertIsNone(self.node.last_valid)
        self.node.confirmed = True
        self.node.age_bound = 0.
        self.send(hi91(1030))
        self.assertIsNone(self.node.last_valid)

    def test_hi83_and_daily_wrap_no_fake_velocity(self):
        self.send(hi83())
        self.assertIsNotNone(self.node.last_valid)
        self.send(hi83(1010000))
        self.assertIsNotNone(self.node.last_valid)
        self.send(hi83(1020000, bitmap=3))
        self.assertIsNone(self.node.last_valid)
        self.send(hi91(86399995))
        self.send(hi91(5))
        self.assertIsNotNone(self.node.last_valid)
        self.assertFalse(any('velocity' in name for name, _ in self.node.get_publisher_names_and_types_by_node('ins_gateway', '/')))

    def test_unknown_peer_and_bad_crc_do_not_refresh(self):
        wrong = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            wrong.sendto(hi91(), self.destination)
            self.node.poll()
            self.assertEqual(self.node.link.rejected_peers, 1)
            self.assertEqual(self.node.valid_frames, 0)
        finally:
            wrong.close()
        bad = bytearray(hi91())
        bad[-1] ^= 1
        self.send(bad)
        self.assertEqual(self.node.stream.rejected, 1)
        self.assertIsNone(self.node.last_valid)

    def test_tcp_reconnect_discards_partial_frame_and_old_health(self):
        server = socket.socket()
        server.bind(('127.0.0.1', 0))
        server.listen()
        server.settimeout(1.)
        conn = None

        def until(predicate):
            deadline = time.monotonic() + 2.
            while time.monotonic() < deadline:
                self.node.poll()
                if predicate():
                    return
                time.sleep(.002)
            self.fail('TCP gateway deadline')

        try:
            self.node.link.close()
            self.node.link.mode = 'tcp_client'
            self.node.link.peer = server.getsockname()
            self.node.link.retry = .05
            self.node.link.next_try = 0.
            self.node.poll()
            conn, _ = server.accept()
            until(lambda: self.node.link.connected)
            conn.sendall(hi91())
            until(lambda: self.node.last_valid is not None)
            conn.sendall(hi91(1010)[:20])
            until(lambda: bool(self.node.stream.buffer))
            generation = self.node.link.generation
            conn.close()
            conn = None
            until(lambda: not self.node.link.connected)
            self.assertIsNone(self.node.last_valid)
            until(lambda: self.node.link.connected)
            conn, _ = server.accept()
            self.assertGreater(self.node.link.generation, generation)
            self.assertFalse(self.node.stream.buffer)
            self.assertFalse(self.node.device_times)
            conn.sendall(hi91(5))  # Rebooted device: new connection owns a new baseline.
            until(lambda: self.node.last_valid is not None)
        finally:
            if conn is not None:
                conn.close()
            server.close()

    def test_hi83_uptime_does_not_reset_on_utc_sync_change(self):
        self.send(hi83())
        self.assertIsNotNone(self.node.last_valid)
        payload = bytearray(hi83()[6:])
        struct.pack_into('<H', payload, 1, 0)
        self.send(frame(payload))
        self.assertIsNone(self.node.last_valid)


if __name__ == '__main__':
    unittest.main()
