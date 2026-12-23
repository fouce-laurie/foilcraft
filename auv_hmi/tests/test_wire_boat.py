"""Regression tests at the boat boundary, using the existing PC encoder and decoder."""

import json
import os
from pathlib import Path
import struct
from threading import Thread
from time import monotonic
import unittest

from hmi.protocol.control_decoder import ControlStream, decode_control
from hmi.protocol.frame_decoder import T1, T2, T3, T4, decode_telemetry
from hmi.protocol.frame_encoder import BENCH_AXES, CONFIG_QUERY_PARAMS, EMPTY_PARAMS, crc16, encode_command, encode_telemetry
from hmi.protocol.parameters import GROUP_CODES, SERVO_UI_SLOTS, TARGETS, Profile
from hmi.simulation.wire_boat import WireBoat, demo_profile

VECTORS = {name: bytes.fromhex(text) for name, text in json.loads(
    Path(__file__).with_name('fixtures').joinpath('v11_frames.json').read_text()).items()}


def samples(boat):
    return [decode_telemetry(raw) for raw in boat.frames()]


def echoes(frames):
    return [(f.fields['echo_code'], f.fields['params']) for f in frames if f.kind == T3]


class BoatTests(unittest.TestCase):
    def test_uplink_vectors_and_every_split(self):
        for name in ('U1', 'U2', 'U3', 'U_IDLE'):
            raw = VECTORS[name]
            frame = decode_control(raw)
            self.assertEqual((frame.counter, frame.axes, frame.switch_code, frame.combo_code, frame.params),
                             (raw[2], tuple(raw[3:7]), raw[7], raw[8], raw[9:40]))
            for split in range(1, 64):
                stream = ControlStream()
                self.assertEqual(stream.feed(b'junk\xeb' + raw[:split]), [])
                self.assertEqual(stream.feed(raw[split:]), [frame])
                self.assertFalse(stream.buffer)

    def test_bad_uplink_is_never_applied_and_next_valid_frame_survives(self):
        good = VECTORS['U3']
        damaged = bytearray(good)
        damaged[40] ^= 1
        boat = WireBoat()
        bad_frames = []
        for switch, combo, p1 in ((0x61, 0x21, 0), (0, 0x38, 0), (0x7A, 0, 0), (0, 0, 1), (0x61, 0, 1)):
            bad = bytearray(good)
            bad[7:10] = bytes((switch, combo, p1))
            bad[40:42] = crc16(bad[1:40]).to_bytes(2, 'little')
            bad_frames.append(bad)
        tail = good[:42] + b'\xaa' * 22  # Reserved trailer is not part of the control checksum or parameters.
        boat.receive(b'\xeb' + damaged + b''.join(bad_frames) + good[:24] + tail)
        self.assertEqual(boat.stream.format_errors, 5)
        self.assertGreaterEqual(boat.stream.crc_errors, 2)
        self.assertEqual(boat.power, {'Ins': True})
        self.assertEqual(boat.parameters, {})
        self.assertEqual(echoes(samples(boat)), [(0x6A, EMPTY_PARAMS)])

    def test_all_pc_target_groups_return_target_then_measurement(self):
        boat = WireBoat(demo_profile())
        profile = boat.profile
        values = {
            'Depth': {'editDepthSetpoint': 8}, 'Speed': {'editSpeedLongitudinal': 0},
            'Heading': {'editHeadingSetpoint': 185},
            'ServoAngles': {f'editServoAnglesServo{slot}': i - 6 for i, slot in enumerate(SERVO_UI_SLOTS)},
            'PropulsorSpeed': {'editPropulsorSpeedPropulsor1': 600, 'editPropulsorSpeedPropulsor2': 1800},
            'Buoyancy': {'editBuoyancyParam1': 175, 'editBuoyancyParam2': 800},
            'Drainage': {'comboDrainageDirection': '进水', 'editDrainageTargetLevel': 1.5, 'editDrainageSpeed': 0.6},
        }
        expected_echo = []
        for counter, (group, settings) in enumerate(values.items()):
            params = profile.parameters(group, settings)
            code = GROUP_CODES[group]
            raw = encode_command(counter, (1, 2, 3, 4), code, params)
            self.assertEqual(boat.receive(raw), [])
            expected_echo.append((code, params))
        first = samples(boat)
        self.assertEqual(echoes(first), expected_echo)
        self.assertEqual(boat.axes, (1, 2, 3, 4))
        second = {f.kind: f for f in samples(boat)}
        for group, (kind, targets) in TARGETS.items():
            initial = next(f for f in first if f.kind == kind)
            reported, _ = profile.target_values(group, initial)
            for editor, target in targets.items():
                self.assertAlmostEqual(reported[editor], values[group][editor])
                name = target[7:]
                actual = 'actual_' + name if name.startswith('servo_') or name == 'level' else name
                self.assertAlmostEqual(profile.rx[actual].decode(second[kind].fields[actual]), values[group][editor])
        self.assertEqual(first[0].fields['depth'], 42)
        self.assertEqual((second[T2].fields['pump_direction'], second[T2].fields['outflow_speed']), (1, 6))

    def test_independent_scales_and_atomic_rejection(self):
        tx_rule = dict(scale=0.25, offset=-10, signed=True, byteorder='big')
        profile = Profile(tx={f'editPropulsorSpeedPropulsor{i}': tx_rule for i in (1, 2)},
                          rx={name: dict(scale=2 if name.startswith('target') else 4, offset=-20, signed=True)
                              for name in ('target_rpm_front', 'rpm_front', 'target_rpm_rear', 'rpm_rear')})
        boat = WireBoat(profile)
        def send(front, rear):
            params = profile.parameters('PropulsorSpeed', {'editPropulsorSpeedPropulsor1': front,
                                                           'editPropulsorSpeedPropulsor2': rear})
            return boat.receive(encode_command(4, BENCH_AXES, 0x34, params))
        self.assertFalse(send(-32, 80))
        first = samples(boat)[0]
        self.assertEqual((first.fields['target_rpm_front'], first.fields['target_rpm_rear']), (0xFFFA, 50))
        self.assertEqual(samples(boat)[0].fields['rpm_front'], 0xFFFD)
        self.assertEqual(profile.telemetry_value('rpm_front', 0xFFFD), -32)
        self.assertTrue(send(40, 1002))  # The second actual RPM is off its RX step.
        self.assertEqual(boat.parameters['PropulsorSpeed']['editPropulsorSpeedPropulsor1'], -32)
        last = samples(boat)
        self.assertEqual((last[0].fields['target_rpm_front'], echoes(last)), (0xFFFA, [(0, EMPTY_PARAMS)]))

    def test_idle_repeats_wrap_and_reconnect(self):
        boat = WireBoat(demo_profile())
        boat.counter = 255
        axis_only = encode_command(0, (0, 128, 44, 255), 0)
        boat.receive(VECTORS['U2'] * 2 + axis_only)
        burst = samples(boat)
        self.assertEqual([f.counter for f in burst], [255, 0, 1, 2, 3, 4])
        self.assertEqual(echoes(burst), [(0x30, VECTORS['U2'][9:40]), (0, EMPTY_PARAMS), (0x30, VECTORS['U2'][9:40])])
        self.assertEqual(boat.axes, (0, 128, 44, 255))
        self.assertEqual(echoes(samples(boat)), [(0, EMPTY_PARAMS)])
        boat.receive(VECTORS['U3'] + axis_only[:14])
        boat.reset_link()
        boat.receive(axis_only[14:])
        self.assertIsNone(boat.last_control)
        self.assertEqual(echoes(samples(boat)), [(0, EMPTY_PARAMS)])
        self.assertTrue(boat.power['Ins'])

    def test_controller_write_and_query_are_skipped_before_depth_command(self):
        boat = WireBoat()
        page = bytearray(range(31))
        page[0:2] = (1, 1)
        page[29] = 0
        write = encode_command(1, BENCH_AXES, 0x22, page)
        page[29] = 1
        query = encode_command(2, (4, 3, 2, 1), 0x22, page)
        initial = {kind: bytes(payload) for kind, payload in boat.data.items()}
        self.assertEqual(boat.receive(write + query), [])
        self.assertEqual(boat.axes, (4, 3, 2, 1))
        self.assertEqual(boat.data, initial)
        self.assertEqual(echoes(samples(boat)), [(0, EMPTY_PARAMS)])
        with self.assertRaises(ValueError):
            boat.apply_settings('Controller', bytes(page))
        self.assertEqual((boat.configs, boat.parameters), ({}, {}))

        depth = boat.profile.parameters('Depth', {'editDepthSetpoint': 8})
        self.assertEqual(boat.receive(write + query + encode_command(3, BENCH_AXES, 0x2A, depth)), [])
        received = samples(boat)
        self.assertEqual(echoes(received), [(0x2A, depth)])
        self.assertEqual(boat.configs, {0x2A: depth})
        self.assertEqual((received[0].fields['target_depth'], samples(boat)[0].fields['depth']), (8, 8))

    def test_path_replacement_uses_profile_for_all_pages_and_identifier(self):
        rules = {axis: dict(scale=10, signed=True, byteorder='big', unit='cm')
                 for axis in ('path_n', 'path_e', 'path_d')}
        boat = WireBoat(Profile(rx=rules, path_sequence_base=0))
        points = [(-i, 2 * i, i / 10) for i in range(50)]
        boat.set_path(19, points)
        received = []
        for page in range(6):
            t1, t2, t3, t4 = samples(boat)
            self.assertEqual((t2.fields['path_id'], t4.fields['sequence'], t4.fields['total']), (19, page, 6))
            received.extend(boat.profile.path_point(slot) for slot in t4.fields['point_slots'])
        for actual, expected in zip(received, points, strict=True):
            for value, wanted in zip(actual, expected):
                self.assertAlmostEqual(value, wanted)
        with self.assertRaises(ValueError):
            boat.set_path(20, [(100000, 0, 0)])
        self.assertEqual(boat.raw_field('path_id'), 19)
        boat.set_path(20, [])
        self.assertEqual(samples(boat)[-1].fields['point_count'], 0)

    def test_switches_config_query_and_waypoint_storage(self):
        boat = WireBoat(demo_profile())
        def command(code, params=EMPTY_PARAMS):
            self.assertFalse(boat.receive(encode_command(0, BENCH_AXES, code, params)))
            return samples(boat)
        for code in (0x66, 0x66, 0x69, 0x6B, 0x6D, 0x77):
            self.assertEqual(echoes(command(code))[-1], (code, EMPTY_PARAMS))
        t1, t2, *_ = samples(boat)
        self.assertEqual((t2.fields['main_status'], t2.fields['mast_direction'], t1.fields['rpm_front']), (23, 1, 0))
        self.assertEqual((t1.fields['ins_status'], t1.fields['dvl_status']), (0, 0))
        cmd = bytearray(31)
        cmd[:3] = bytes((1, 30, 100))
        command(0x24, cmd)
        query = bytearray(31)
        query[29] = 255
        self.assertEqual(echoes(command(0x24, query)), [(0x24, cmd[:29] + query[29:])])
        self.assertEqual(boat.parameters['DepthProtection']['editDepthProtectionLevel2'], 10)
        cmd[:2] = bytes((2, 4))
        struct.pack_into('<dd', cmd, 6, 121.123456, -31.654321)
        command(0x2C, cmd)
        self.assertEqual(boat.waypoints[(2, 4)], bytes(cmd))
        fix = command(0x28, cmd)[0].fields
        self.assertEqual((fix['longitude'], fix['latitude']), (121.123456, -31.654321))
        command(0x2E, cmd)
        self.assertFalse(boat.waypoints)


class DesktopBoatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from PySide6.QtCore import QCoreApplication, QEvent
        from hmi.application.console_state import ConsoleState
        from hmi.application.wire_device import WireDevice
        from hmi.simulation.wire_boat import demo_profile
        self.state = ConsoleState()
        self.device = WireDevice(self.state, source='模拟', profile=demo_profile())

        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(self.state.deleteLater)
        self.addCleanup(self.device.detach)

    def test_browser_and_second_screen_use_same_wire_boat(self):
        from hmi.simulation.web_device import Simulator
        from hmi.simulation.wire_bench import WireBench
        from hmi.simulation.wire_web import WireWebDevice
        bench = WireBench(self.device)
        web = Simulator(self.state, WireWebDevice(bench), wire_boat=bench.boat)
        bench.open()
        bench.timer.stop()  # Drive the two telemetry samples separately.
        replies = []
        self.device.save_parameters(('Depth',), {'editDepthSetpoint': 8}, replies.append)
        overview = web.dispatch({'action': 'overview'})
        self.assertEqual(overview['parameters']['Depth']['editDepthSetpoint'], 8)
        self.assertEqual(overview['control']['code'], 0x2A)
        bench.cycle()
        self.assertEqual(replies[-1].detail, '已响应')
        self.assertEqual(self.state.overview['depth'], 4.2)
        bench.cycle()
        self.assertEqual(self.state.overview['depth'], 8)
        result = web.dispatch({'action': 'telemetry', 'values': {'depth': 7.5, 'raw.dvl_x': 255, 'fix_valid': '无效'}})
        self.assertEqual(result['errors'], {})
        self.assertEqual(self.state.overview['depth'], 7.5)
        self.assertEqual(self.device.latest[T2].fields['dvl_x'], 255)
        self.assertIsNone(self.device.latest[T1].fields['longitude'])
        web.dispatch({'action': 'telemetry', 'values': {'fix_valid': '有效'}})
        self.assertEqual(self.device.latest[T1].fields['longitude'], 121.06)
        self.device.query_parameters(('Depth',), replies.append)
        self.assertEqual(replies[-1].values, {'editDepthSetpoint': 8})
        bench.close()

    def test_decimal_actuals_drive_mast_servos_and_both_cabin_labels(self):
        from PySide6.QtWidgets import QLabel
        from hmi.simulation.wire_bench import WireBench
        from hmi.simulation.wire_web import WireWebDevice
        from hmi.ui.components.instruments import VehicleDiagram
        from hmi.ui.screens import first
        self.device.profile = Profile(
            direct_counts=True,
            rx={'angular_z': dict(scale=1, signed=True, unit='rad/s')},
            tx={'editAttitudeProtectionPitch': dict(scale=1, unit='°'),
                'editAttitudeProtectionRoll': dict(scale=1, unit='°'),
                'editTimeoutProtectionThreshold': dict(scale=1, unit='s')},
        )
        self.state.wire_device = self.device
        window = first.load_window(state=self.state)
        self.addCleanup(window.deleteLater)
        diagram = window.findChild(VehicleDiagram, 'vehicleDiagram')
        thresholds = ('lblSafetyPitch', 'lblSafetyRoll', 'lblSafetyTimeout')

        def texts(*names):
            return tuple(window.findChild(QLabel, name).text() for name in names)

        self.assertEqual(texts(*thresholds), ('-', '-', '-'))
        self.assertEqual(texts('lblLongitude', 'lblAngularZ', 'controlBatteryPercent', 'lblStatusNavigation'),
                         ('-', '-', '-', '-'))
        self.assertEqual(diagram.wire_readings['forward_deployment'], '-')
        bench = WireBench(self.device)
        bench.open()
        bench.timer.stop()
        self.addCleanup(bench.close)
        web = WireWebDevice(bench)
        samples = {key: field.example for key, field in web.telemetry.fields.items()}
        samples.update({'raw.angular_x': 253, 'angular_z': -3, 'raw.target_level': 2,
                        'raw.actual_level': 165, 'raw.mast_direction': 1, 'raw.safety_status': 0})
        for i in range(1, 11):
            samples[f'raw.actual_servo_{i}'] = i + 20
            samples[f'raw.target_servo_{i}'] = i
        result = web.telemetry.send(samples)
        self.assertEqual(result['errors'], {})
        self.assertCountEqual(result['accepted'], samples)
        self.assertEqual(self.device.latest[T2].raw[18:22], bytes((2, 165, samples['raw.outflow_speed'], 1)))
        self.assertEqual(diagram.values[4:6], ('165 mm', '165 mm'))
        self.assertEqual(texts('lblAngularX', 'lblAngularZ'), ('253', '-3 rad/s'))
        self.assertFalse(window.findChild(QLabel, 'lblAngularZ').property('missingReading'))
        self.assertEqual(texts('lblSafetyStop', 'lblSafetyRelease'), ('未触发', '未卸载'))
        self.assertEqual(texts(*thresholds), ('-', '-', '-'))
        self.assertEqual(self.state.parts['mast'], (0, '模拟'))
        parts = ('forward_port_foil', 'forward_starboard_foil', 'aft_port_foil', 'aft_starboard_foil',
                 'sim_servo_3', 'sim_servo_4', 'servo_9', 'servo_10', 'sim_servo_1', 'sim_servo_2')
        self.assertEqual([self.state.parts[p][0] for p in parts], list(range(21, 31)))
        self.assertEqual(diagram.angle_readings['forward_port_foil'], '21°')
        self.assertNotIn('forward_deployment', self.state.parts)
        web.telemetry.send({'raw.mast_direction': 0, 'raw.actual_level': 0, 'raw.target_servo_1': 92})
        self.assertEqual(self.state.parts['mast'][0], 1)
        self.assertEqual(self.state.parts['forward_port_foil'][0], 21)
        self.assertEqual(diagram.values[4:6], ('0 mm', '0 mm'))
        web.telemetry.send({'raw.mast_direction': 255, 'raw.actual_level': 255})
        self.assertEqual(self.state.parts['mast'][0], 1)
        self.assertEqual(diagram.values[4:6], ('255 mm', '255 mm'))
        damaged = bytearray(self.device.latest[T2].raw)
        damaged[19] = 0
        damaged[21] = 1
        self.device.feed(damaged)
        self.assertEqual((self.state.parts['mast'][0], diagram.values[4:6]), (1, ('255 mm', '255 mm')))

        self.device.save_parameters(('AttitudeProtection',), {
            'comboAttitudeProtectionEnabled': '启用', 'editAttitudeProtectionPitch': 12, 'editAttitudeProtectionRoll': 18,
        }, None)
        bench.cycle()
        self.assertEqual(texts(*thresholds), ('12 °', '18 °', '-'))
        self.device.save_parameters(('TimeoutProtection',), {
            'comboTimeoutProtectionEnabled': '启用', 'editTimeoutProtectionThreshold': 0,
        }, None)
        bench.cycle()
        self.assertEqual(texts(*thresholds), ('12 °', '18 °', '0 s'))

        web.telemetry.send({'fix_valid': '无效'})
        self.assertEqual(texts('lblLongitude', 'lblLatitude'), ('-', '-'))
        bench.close()
        self.assertEqual(texts(*thresholds), ('-', '-', '-'))

    def test_overview_converts_demo_levels_and_preserves_missing_units(self):
        from PySide6.QtWidgets import QLabel
        from hmi.ui.screens import first

        window = first.load_window(state=self.state)
        self.addCleanup(window.deleteLater)
        battery = window.findChild(QLabel, 'controlBatteryPercent')
        self.state.publish_overview({'forward_level': 0.38, 'aft_level': 0.31, 'control_soc': None}, '模拟')
        self.assertEqual(self.state.readings[4:6], ('380 mm', '310 mm'))
        self.assertEqual(battery.text(), '-')

        self.state.publish_overview({'forward_level': None, 'aft_level': 0, 'control_soc': 0}, '模拟')
        self.assertEqual(self.state.readings[4:6], ('-', '0 mm'))
        self.assertEqual(battery.text(), '0%')

    def test_deployment_preview_requires_matched_automatic_receipt(self):
        self.device.profile = Profile(direct_counts=True)
        self.device.attach('测试', len)
        observed = []
        self.device.deployment_preview_changed.connect(observed.append)
        def receipt(mode, value):
            body = bytes((0x23, mode, value)) + bytes(56)
            self.device.feed(encode_telemetry(T3, 5, body))
        receipt(0, 20)
        self.device.save_parameters(('Deployment',), {'comboDeploymentMode': '自动', 'editDeploymentAngle': 23}, None)
        receipt(0, 22)
        self.assertEqual(observed, [])
        receipt(0, 23)
        self.assertEqual(observed, [23])
        self.assertNotIn('forward_deployment', self.state.parts)
        self.device.save_parameters(('Deployment',), {'comboDeploymentMode': '手动', 'comboDeploymentDirection': '反转'}, None)
        receipt(1, 1)
        self.assertEqual(observed, [23, None])

    def test_bulk_examples_encodable_on_bench_and_protection_query_is_on_wire(self):
        from hmi.simulation.wire_bench import WireBench
        from hmi.simulation.wire_web import WireWebDevice
        bench = WireBench(self.device)
        bench.open()
        bench.timer.stop()
        self.addCleanup(bench.close)
        web = WireWebDevice(bench)
        examples = {key: field.example for key, field in web.telemetry.fields.items()}
        self.assertEqual(web.telemetry.send(examples)['errors'], {})
        self.assertEqual(self.state.overview['rpm_rear'], examples['rpm_rear'])
        config = {'comboAttitudeProtectionEnabled': '启用', 'editAttitudeProtectionPitch': 12, 'editAttitudeProtectionRoll': 18}
        self.device.save_parameters(('AttitudeProtection',), config, None)
        self.assertEqual(self.device.confirmed_protections, {})
        bench.cycle()
        received = []
        self.device.query_parameters(('AttitudeProtection',), received.append)
        self.assertEqual(bench.boat.last_control.params, CONFIG_QUERY_PARAMS)
        bench.cycle()
        self.assertEqual((received[0].values, self.device.confirmed_protections[0x26]), (config, config))

    def test_host_matches_only_the_config_bytes_permitted_to_change_on_query(self):
        from hmi.simulation.wire_bench import WireBench
        bench = WireBench(self.device)
        bench.open()
        bench.timer.stop()
        replies = []
        code = 0x24
        def inject_changed_byte(params, index):
            payload = bytearray(59)
            payload[0], payload[1:32] = code, params
            payload[index + 1] ^= 1
            self.device.feed(encode_telemetry(T3, 7, payload))

        saved = bytes((1, 30, 100)) + bytes(28)
        self.device.submit(code, saved, '超深保护装订', replies.append)
        inject_changed_byte(saved, 1)  # Even P2 must match an ordinary write exactly.
        self.assertEqual(self.device.pending_row.status, '已响应 · 参数不一致')
        self.assertEqual(replies, [])
        bench.cycle()
        self.assertEqual(replies.pop().detail, '已响应')

        query = CONFIG_QUERY_PARAMS
        with self.assertRaises(ValueError):
            self.device.submit(code, b'\x01' + query[1:], '非法查询', replies.append)
        expected = saved[:3] + bytes(query[3:])
        self.device.submit(code, query, '超深保护查询', replies.append)
        for index in (3, 29, 30):  # P4, P30 and P31 are still part of the request signature.
            inject_changed_byte(expected, index)
            self.assertEqual(self.device.pending_row.status, '已响应 · 参数不一致')
            self.assertEqual(replies, [])
        bench.cycle()
        self.assertEqual(replies.pop().detail, '已响应')
        self.assertEqual(self.device.latest[T3].fields['params'], expected)
        self.assertEqual(bench.boat.configs[code], saved)
        bench.close()

    def test_real_tcp_host_to_boat_to_host(self):
        from PySide6.QtTest import QTest
        from hmi.simulation.boat_server import BoatServer
        from hmi.transport.qt_stream import QtStream
        def wait_for(condition):
            deadline = monotonic() + 3
            while not condition() and monotonic() < deadline:
                QTest.qWait(5)
            self.assertTrue(condition())
        with BoatServer(('127.0.0.1', 0), demo_profile()) as server:
            worker = Thread(target=server.serve_forever, kwargs={'poll_interval': .02}, daemon=True)
            worker.start()
            link = QtStream(self.device, tcp=server.server_address)
            try:
                link.open()
                wait_for(lambda: T4 in self.device.latest)
                replies = []
                self.device.save_parameters(('Depth',), {'editDepthSetpoint': 8}, replies.append)
                wait_for(lambda: replies and self.state.overview.get('depth') == 8)
                self.assertEqual(replies[0].detail, '已响应')
                self.device.query_parameters(('Depth',), replies.append)
                self.assertEqual(replies[-1].values, {'editDepthSetpoint': 8})
                self.assertEqual(self.device.latest[T1].raw[25:27], b'\x50\x50')
            finally:
                link.close()
                server.shutdown()
                worker.join(2)
