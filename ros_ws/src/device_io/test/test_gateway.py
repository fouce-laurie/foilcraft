from pathlib import Path
import math
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.mcu_gateway import McuGateway
from device_io.mcu_gateway import SCHEMAS, FrameStream, decode_body
from device_io.direct_sensor import DirectSensor


def a_command():
    body = {}
    for key, fmt in SCHEMAS['mcu_a_tx']:
        count = int(fmt[:-1] or 1)
        value = None if fmt.endswith('f') else 255
        body[key] = [value] * count if count > 1 else value
    return body


class GatewayTests(unittest.TestCase):
    def test_direct_sensor_queries_follow_device_kind(self):
        node = NS(create_publisher=lambda *args: None, create_subscription=lambda *args: None)
        transport = dict(enabled=False, mode='udp', peer_host='127.0.0.1', peer_port=1)
        for kind, request in (
            ('level_modbus', '010300000001'),
            ('displacement_modbus', '010300300002'),
            ('ultrasound_modbus', '010301010001'),
            ('ultrasound_modbus_processed', '010301000001'),
        ):
            with self.subTest(kind=kind):
                sensor = DirectSensor(node, dict(id='sensor', kind=kind, transport=transport))
                self.assertEqual(sensor.request[:6], bytes.fromhex(request))

    def gateway(self, board='a'):
        gateway = McuGateway.__new__(McuGateway)
        gateway.board = board
        gateway.tx_name = 'mcu_' + board + '_tx'
        gateway.confirmed = gateway.tx_enabled = True
        gateway.command_timeout = 0.25
        gateway.rejected_commands = 0
        gateway.detail = ''
        gateway.config = {'command_limits': {'fold_target_deg': [0.0, 55.0]}}
        gateway.node = NS(get_clock=lambda: NS(now=lambda: NS(nanoseconds=10_000_000_000)))
        gateway.sent = []
        gateway.link = NS(connected=True, send=lambda packet: gateway.sent.append(packet) or True)
        return gateway

    def test_command_age_enable_profile_gates(self):
        gateway = self.gateway()
        body = a_command()
        self.assertTrue(gateway.send_command(9.9, body))
        self.assertFalse(gateway.send_command(9.0, body))
        for name in ('confirmed', 'tx_enabled'):
            setattr(gateway, name, False)
            self.assertFalse(gateway.send_command(10.0, body))
            setattr(gateway, name, True)
        gateway.link.connected = False
        self.assertFalse(gateway.send_command(10.0, body))
        self.assertEqual(gateway.rejected_commands, 4)
        self.assertEqual(len(gateway.sent), 1)

    def test_wire_shape_errors_are_rejected_at_encoding(self):
        gateway = self.gateway()
        for body in (
            dict(a_command(), fold_enable=[1]),
            dict(a_command(), mast_request=-1),
            dict(a_command(), fold_target_deg=['bad', 1]),
        ):
            self.assertFalse(gateway.send_command(10.0, body))
        self.assertFalse(gateway.sent)
        self.assertEqual(gateway.rejected_commands, 3)

    def test_enabling_target_requires_installation_limit_and_value(self):
        gateway = self.gateway()
        body = dict(a_command(), fold_enable=[1, 1])
        self.assertFalse(gateway.send_command(10.0, body))
        body['fold_target_deg'] = [10.0, 10.0]
        gateway.config['command_limits'] = {}
        self.assertFalse(gateway.send_command(10.0, body))
        gateway.config['command_limits']['fold_target_deg'] = [0.0, 55.0]
        self.assertTrue(gateway.send_command(10.0, body))
        body['fold_target_deg'] = [56.0, 10.0]
        self.assertFalse(gateway.send_command(10.0, body))
        frame = FrameStream('mcu_a_tx').feed(gateway.sent[0])[0]
        self.assertEqual(decode_body('mcu_a_tx', frame)['fold_target_deg'], [10.0, 10.0])

    def test_safety_features_require_explicit_enable(self):
        gateway = self.gateway('b')
        body = dict(
            power_request=[0] * 7, emergency_stop_request=1, release_request=0, release_request_id=0
        )
        self.assertTrue(gateway.send_command(10.0, body))
        for key, value, setting in (
            ('release_request', 1, 'allow_release'),
            ('power_request', [0] * 6 + [1], 'allow_jetson_power'),
            ('emergency_stop_request', 0, 'allow_clear_stop'),
        ):
            request = dict(body, **{key: value})
            self.assertFalse(gateway.send_command(10.0, request))
            gateway.config[setting] = True
            self.assertTrue(gateway.send_command(10.0, request))

    def test_disabled_controller_calls_sender_without_json(self):
        gateway = self.gateway()
        message = NS(enabled=False, header=NS(stamp=NS(sec=10, nanosec=0)))
        with patch(
            'device_io.mcu_gateway.json.loads', side_effect=AssertionError('JSON roundtrip')
        ):
            gateway.on_actuator_command(message)
        frame = FrameStream('mcu_a_tx').feed(gateway.sent[0])[0]
        body = decode_body('mcu_a_tx', frame)
        self.assertEqual(body['control_enable'], 0)
        self.assertEqual(body['fold_enable'], [255, 255])
        self.assertTrue(all(math.isnan(v) for v in body['fold_target_deg']))
        message.enabled = True
        gateway.on_actuator_command(message)
        self.assertEqual(len(gateway.sent), 1)

    def test_safety_true_calls_sender_false_does_not_clear_latch(self):
        gateway = self.gateway('b')
        message = NS(emergency_stop=False, header=NS(stamp=NS(sec=10, nanosec=0)))
        gateway.on_safety(message)
        self.assertFalse(gateway.sent)
        message.emergency_stop = True
        with patch(
            'device_io.mcu_gateway.json.loads', side_effect=AssertionError('JSON roundtrip')
        ):
            gateway.on_safety(message)
        frame = FrameStream('mcu_b_tx').feed(gateway.sent[0])[0]
        self.assertEqual(decode_body('mcu_b_tx', frame)['emergency_stop_request'], 1)
