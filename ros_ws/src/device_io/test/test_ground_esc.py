"""设备边界与失败行为；使用真实 ROS 消息，假网络/异步服务可确定地注入故障。"""

import copy
import json
import math
from pathlib import Path
import struct
import sys
import time
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.esc import EscLink, EscStream, decode_response, query, thrust_to_pwm
from device_io.ground_link import GroundIO
from device_io.ground_link import decode_parameter_page, telemetry
from device_io.ground_link import ControlStream, crc16, decode_control

CONFIG = yaml.safe_load((Path(__file__).resolve().parents[1] / 'config/io.yaml').read_text())


class Publisher:
    def __init__(self):
        self.messages = []

    def publish(self, message):
        self.messages.append(message)


class Node:
    def __init__(self):
        self.counts = dict(received=0, invalid=0, duplicate=0, tx_error=0)
        self.last_valid = None
        self.publishers = {}
        self.subscriptions = []
        for name in (
            'tx_pub',
            'report_pub',
            'decoded_pub',
            'emergency_pub',
            'link_status_pub',
            'link_detail_pub',
        ):
            setattr(self, name, Publisher())

    def create_publisher(self, kind, topic, depth):
        self.publishers[topic] = Publisher()
        return self.publishers[topic]

    def create_subscription(self, *args):
        self.subscriptions.append(args)
        return args

    def create_client(self, *args):
        return NS(service_is_ready=lambda: False)

    def create_timer(self, *args):
        return args

    def get_clock(self):
        return NS(now=lambda: NS(nanoseconds=10000000000))


class Link:
    def __init__(self):
        self.connected = True
        self.generation = 1
        self.received = []
        self.sent = []
        self.mode = 'tcp_client'
        self.error = ''
        self.rx_packets = self.tx_packets = 0

    def poll(self):
        data, self.received = self.received, []
        return data

    def send(self, data):
        if not self.connected:
            return False
        self.sent.append(data)
        self.tx_packets += 1
        return True

    def close(self):
        self.connected = False


def esc_response(tick=1, errors=0, address=255):
    body = bytes([0x82, address]) + struct.pack(
        '<hhHHHhhhHHHh', -1000, -12, 480, 333, 15000, 351, 280, 31, 0, errors, tick, -50
    )
    return b'\xaa\x55' + bytes([len(body)]) + body + bytes([sum(body) & 255])


def control(code=0x22, switch=0, cycle=1, values=(1.2, 12.0), query_flag=0, page=1):
    raw = bytearray(64)
    raw[:3] = b'\xeb\x90\x11'
    raw[4], raw[9], raw[10] = cycle, switch, code
    raw[11], raw[12], raw[40] = 1, page, query_flag
    struct.pack_into('<dd', raw, 17, *values)
    raw[42:44] = crc16(raw[1:42], 'crc16_modbus').to_bytes(2, 'little')
    return bytes(raw)


def ground():
    config = copy.deepcopy(CONFIG['ground_link'])
    config.update(input='ros_bytes', protocol_confirmed=True)
    return GroundIO(Node(), config)


def response(io, status='applied', **extra):
    request = json.loads(io.request_pub.messages[-1].data)
    value = dict(
        request_id=request['request_id'],
        stamp_sec=10.0,
        cycle=request['cycle'],
        kind=1,
        code=request['combination_code'],
        injection_hex=request['injection_hex'],
        status=status,
    )
    value.update(extra)
    return NS(data=json.dumps(value))


class EscTests(unittest.TestCase):
    def make_link(self, enabled=True):
        config = copy.deepcopy(CONFIG['esc_links'][0])
        config.update(
            protocol_confirmed=True,
            pwm_enabled=enabled,
            pwm_limits_us=[1100, 1900],
            safe_pwm_us=1500,
            thrust_pwm_curve=[[-10.0, 1100.0], [0.0, 1500.0], [10.0, 1900.0]],
        )
        esc = EscLink(Node(), config)
        esc.link = Link()
        esc.poll()
        esc.link.received = [esc_response()]
        esc.poll()
        return esc

    def test_known_query_and_pwm_bytes(self):
        self.assertEqual(query(255).hex(), 'aaa50282ff81')
        self.assertEqual(query(1, pwm_us=1500).hex(), 'aaa505820101983a56')
        with self.assertRaises(ValueError):
            query(255, 0x83)

    def test_status_units_signedness_ids_and_crc_recovery(self):
        stream = EscStream(255)
        bad = bytearray(esc_response())
        bad[-1] ^= 1
        packet = esc_response()
        self.assertEqual(stream.feed(b'noise' + bad + packet[:12]), [])
        values = stream.feed(packet[12:] + esc_response(address=2))
        self.assertEqual(len(values), 1)
        self.assertEqual(values[0]['rpm'], -1000)
        self.assertAlmostEqual(values[0]['bus_current_a'], -5.0)
        self.assertAlmostEqual(values[0]['iq_current_a'], -1.2)
        self.assertAlmostEqual(values[0]['mos_temperature_c'], 35.1)
        self.assertEqual(values[0]['mcu_temperature_c'], 31)
        self.assertEqual(stream.rejected, 2)
        self.assertLess(len(stream.buffer), 30)

    def test_thrust_placeholder_interpolation_no_extrapolation(self):
        self.assertEqual(thrust_to_pwm(5.0, [[0.0, 1500.0], [10.0, 1900.0]]), 1700.0)
        for curve in ([],):
            with self.assertRaises(ValueError):
                thrust_to_pwm(1, curve)
        with self.assertRaises(ValueError):
            thrust_to_pwm(20, [[0.0, 1500.0], [10.0, 1900.0]])

    def test_empty_installation_data_cannot_enable_pwm(self):
        config = copy.deepcopy(CONFIG['esc_links'][0])
        config.update(pwm_enabled=True, protocol_confirmed=True)
        with self.assertRaises(ValueError):
            EscLink(Node(), config)

    def test_curve_is_checked_at_initialization(self):
        for curve in (
            [[0, 1500]],
            [[1, 1500], [1, 1600]],
            [[0, 1500], [1, math.nan]],
            [[0, 1500], [1, 2000]],
        ):
            config = copy.deepcopy(CONFIG['esc_links'][0])
            config.update(
                protocol_confirmed=True,
                pwm_enabled=True,
                pwm_limits_us=[1100, 1900],
                safe_pwm_us=1500,
                thrust_pwm_curve=curve,
            )
            with self.assertRaises(ValueError):
                EscLink(Node(), config)

    def test_command_watchdog_reconnect_and_error_latch(self):
        esc = self.make_link()
        esc.command(10.0, 5.0, 'thrust_n')
        self.assertEqual(esc.requested_pwm, 1700.0)
        esc.next_poll = 0
        esc.poll()
        self.assertEqual(esc.link.sent[-1], query(255, pwm_us=1700.0))
        esc.command_at = time.monotonic() - 1
        esc.next_poll = 0
        esc.poll()
        self.assertEqual(esc.link.sent[-1], query(255, pwm_us=1500.0))
        esc.command(10.0, 1600.0, 'pwm_us')
        esc.link.generation += 1
        esc.next_poll = 0
        esc.poll()
        self.assertIsNone(esc.requested_pwm)
        self.assertEqual(esc.link.sent[-1], query(255, pwm_us=1500.0))
        esc.link.received = [esc_response(tick=2, errors=1)]
        esc.poll()
        self.assertTrue(esc.safety_latched)
        with self.assertRaises(ValueError):
            esc.command(10.0, 5.0, 'thrust_n')

    def test_repeated_tick_and_disabled_or_stale_command(self):
        esc = self.make_link()
        esc.last_tick_at = time.monotonic() - 2
        esc.link.received = [esc_response()]
        esc.poll()
        with self.assertRaises(ValueError):
            esc.command(10.0, 1.0, 'thrust_n')
        esc = self.make_link(enabled=False)
        with self.assertRaises(ValueError):
            esc.command(10.0, 1.0, 'thrust_n')
        self.assertTrue(all(len(packet) == 6 for packet in esc.link.sent))
        esc = self.make_link()
        with self.assertRaises(ValueError):
            esc.command(9.0, 1.0, 'thrust_n')
        esc.on_actuator(NS(enabled=True))
        self.assertIsNone(esc.requested_pwm)


class GroundTests(unittest.TestCase):
    def test_all_frame_positions_unknown_values_and_sum(self):
        scales = CONFIG['ground_link']['telemetry_scales']
        raw = telemetry(
            0x51,
            dict(longitude_deg=120.0, latitude_deg=30.0, u_mps=20.0, depth_m=10.0),
            scales,
            255,
        )
        self.assertEqual(raw[:4], b'\xeb\x90\x51\xff')
        self.assertEqual(struct.unpack_from('<dd', raw, 4), (120.0, 30.0))
        self.assertEqual(raw[20], 228)
        self.assertEqual(raw[33], 20)
        self.assertEqual(raw[32], 255)
        self.assertEqual(raw[63], sum(raw[:63]) & 255)
        unknown = telemetry(0x51, {}, scales)
        self.assertTrue(math.isnan(struct.unpack_from('<d', unknown, 4)[0]))
        report = telemetry(0x56, {}, scales, 7, (1, 0x22, bytes(range(31)), 'applied'))
        self.assertEqual(report[3:7], bytes([7, 1, 0x22, 0]))
        self.assertEqual(report[35], 29)
        self.assertEqual(report[44], 3)
        self.assertEqual(telemetry(0x54, {}, scales)[3:46], b'\xff' * 43)
        with self.assertRaises(ValueError):
            telemetry(0x52, {}, scales)

    def test_valid_requests_forwarded_without_business_decision(self):
        io = ground()
        bad = bytearray(control())
        bad[42] ^= 1
        io.feed(bad + control(code=0x23)[:20])
        io.feed(control(code=0x23)[20:] + control(code=0x26) + control(switch=0x69))
        messages = [json.loads(m.data) for m in io.request_pub.messages]
        self.assertEqual([m['combination_code'] for m in messages], [0x23, 0x26, 0x22])
        self.assertEqual(messages[-1]['switch_code'], 0x69)
        self.assertEqual(messages[-1]['raw_hex'], control(switch=0x69).hex())
        self.assertEqual(io.counts['invalid'], 1)
        self.assertFalse(io.responses)
        self.assertFalse(io.node.report_pub.messages)
        self.assertFalse(io.node.emergency_pub.messages)

    def test_io_never_opens_business_services_or_subscribes_control(self):
        class StrictNode(Node):
            def create_client(self, *args):
                raise AssertionError('IO may not create business services')

        config = copy.deepcopy(CONFIG['ground_link'])
        config.update(input='ros_bytes', protocol_confirmed=True)
        io = GroundIO(StrictNode(), config)
        self.assertEqual(
            {s[1] for s in io.node.subscriptions},
            {'ground/rx_bytes', 'io/ground/response', 'io/ground/telemetry'},
        )
        io.feed(control())
        self.assertEqual(len(io.request_pub.messages), 1)
        self.assertFalse(io.responses)  # 没有业务响应就不能自行回报成功。

    def test_duplicates_always_reach_business(self):
        io = ground()
        io.feed(control() + control())
        requests = [json.loads(m.data) for m in io.request_pub.messages]
        self.assertEqual(len(requests), 2)
        self.assertNotEqual(requests[0]['request_id'], requests[1]['request_id'])
        self.assertFalse(io.responses)

    def test_supplied_business_result_encoded_without_redeciding(self):
        io = ground()
        io.feed(control(query_flag=1))
        io.on_response(response(io, status='queried', parameter_values=[2.0, 13.0]))
        packet = io.packet(0x56, io.responses[0])
        self.assertEqual(packet[44], 4)
        self.assertEqual(struct.unpack_from('<dd', packet, 12), (2.0, 13.0))
        self.assertFalse(io.node.emergency_pub.messages)

    def test_telemetry_values_are_forwarded_and_expire_to_unknown(self):
        io = ground()
        io.on_telemetry(
            NS(
                data=json.dumps(
                    dict(stamp_sec=10.0, values=dict(depth_m=12.0, communication_bits=5))
                )
            )
        )
        self.assertEqual(io.packet(0x51)[33], 24)
        self.assertEqual(io.packet(0x56)[40], 5)  # IO不重新推导健康状态。
        io.telemetry_at = time.monotonic() - 10
        self.assertEqual(io.packet(0x51)[33], 255)
        self.assertEqual(io.packet(0x56)[40], 255)

    def test_response_queue_expiry_and_old_connection_rejection(self):
        io = ground()
        io.feed(control())
        good = response(io)
        for _ in range(80):
            io.on_response(good)
        self.assertEqual(len(io.responses), 32)
        self.assertEqual(io.dropped_reports, 48)
        old = io.counts['invalid_dds']
        io.on_response(response(io, request_id='another-session/0/1'))
        io.on_response(response(io, stamp_sec=1.0))
        self.assertEqual(io.counts['invalid_dds'], old + 2)
        io.poll()
        self.assertEqual(io.tx_pub.messages[0].data[2], 0x56)

    def test_parameter_codec_has_no_node_or_physical_limits(self):
        frame = decode_control(control(values=(-100.0, 3000.0)), 'crc16_modbus')
        decoded = decode_parameter_page(frame.injection)
        self.assertEqual(decoded['values'], (-100.0, 3000.0))
        self.assertEqual(decoded['operation'], 0)
        # 数值能解码；是否允许写入是业务层及目标节点的职责。


if __name__ == '__main__':
    unittest.main()
