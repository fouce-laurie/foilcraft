"""Exercise the frame controls through the same session API used by the browser."""

import csv
import os
from pathlib import Path
from time import monotonic
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton

from hmi.application.console_state import ConsoleState
from hmi.application.wire_device import WireDevice
from hmi.protocol.frame_encoder import T1, T2, T3, T4, crc16
from hmi.protocol.parameters import Profile
from hmi.simulation.web_device import Simulator
from hmi.simulation.wire_bench import WireBench
from hmi.simulation.wire_web import WireWebDevice


class FramePanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def connect(self, profile=None, **device_options):
        self.state = ConsoleState()
        self.device = WireDevice(self.state, profile=profile or Profile(direct_counts=True), source='模拟', **device_options)
        self.bench = WireBench(self.device)
        self.web = Simulator(self.state, WireWebDevice(self.bench), wire_boat=self.bench.boat)
        self.bench.open()
        self.web.dispatch(dict(action='frame', operation='stopAll'))
        self.received = []
        self.device.frame_received.connect(self.received.append)
        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(self.state.deleteLater)
        self.addCleanup(self.bench.close)

    def operate(self, kind, operation='once', **data):
        return self.web.dispatch(dict(action='frame', kind=kind, operation=operation, **data))

    def test_every_documented_field_has_its_own_editor_and_decimal_example(self):
        self.connect()
        with Path(__file__).with_name('fixtures').joinpath('v11_telemetry_fields.csv').open(encoding='utf-8-sig') as src:
            fields = list(csv.DictReader(src))
        for schema in self.web.schema['frames']:
            kind = schema['kind']
            expected = [r for r in fields if r['frame'] == f'EB{kind:02X}']
            spans = [f'B{int(r["first"]):02}' + (f'～B{int(r["last"]):02}' if r['last'] != r['first'] else '') for r in expected]
            self.assertEqual([f['slot'] for f in schema['fields']], spans)
            values = {f['key']: f['example'] for f in schema['fields']}
            result = self.operate(kind, values=values, automatic=False)
            packet = self.received[-1].raw
            self.assertEqual((packet[:2], len(packet), result['crc']), (bytes((235, kind)), 64, f'{crc16(packet[:-2]):04X}H'))
        self.assertEqual([f.kind for f in self.received], [T1, T2, T3, T4])

    def test_single_reading_frame_and_no_partial_send_on_error(self):
        self.connect()
        values = dict(accel_x=10, accel_y=11, accel_z=12, dvl_x=13, dvl_y=14, dvl_z=15, dvl_height=165,
                      angular_y=253, actual_level=165, mast_direction=1)
        self.operate(T2, values=values)
        only, = self.received
        self.assertEqual({k: only.fields[k] for k in values}, values)
        self.assertEqual(self.state.parts['mast'][0], 0)
        for invalid in ({'accel_x': 55, 'dvl_height': 256}, {'longitude': 10}, {'mast_direction': 2}):
            with self.assertRaises(ValueError):
                self.operate(T2, 'start', interval=40, values=invalid)
        self.assertEqual(self.web.frames.values(T2)['accel_x'], 10)
        self.assertEqual(self.received, [only])
        self.assertFalse(self.web.frames.timers[T2].isActive())

    def test_manual_and_automatic_receipt_and_decimal_history(self):
        self.connect()
        self.device.set_axes((165, 127, 0, 255))
        self.device.save_parameters(('Depth',), {'editDepthSetpoint': 253}, None)
        self.operate(T3, automatic=True)
        self.assertEqual((self.received[-1].fields['echo_code'], self.received[-1].fields['params'][0]), (0x2A, 253))
        overview = self.web.dispatch({'action': 'overview'})
        log = {e['类型']: e['内容'] for e in reversed(overview['events'])}
        self.assertEqual(log['遥控帧']['CRC16'], overview['control']['crc'])
        self.assertEqual(log['遥控帧']['组合功能码'], '2AH')
        self.assertEqual(log['遥控帧']['四轴'], [165,127,0,255])
        self.assertEqual((log['遥测 EB 92']['回报功能码'], log['遥测 EB 92']['P1～P31'][0]), ('2AH', 253))
        self.operate(T3, automatic=False, values={'code': 0x2A, 'P1': 165, 'P31': 255})
        self.assertEqual(self.received[-1].fields['params'], bytes([165]) + bytes(29) + bytes([255]))
        self.operate(T3, automatic=True)
        self.assertEqual(self.received[-1].fields['echo_code'], 0)
        with self.assertRaises(ValueError):
            self.operate(T3, automatic=False, values={'code': 0x22})

    def test_same_deployment_retry_after_timeout_updates_first_screen(self):
        from unittest.mock import patch
        from PySide6.QtWidgets import QLabel, QLineEdit, QPushButton, QTableWidget
        from hmi.ui.components.instruments import VehicleDiagram
        from hmi.ui.screens import first, second

        self.connect(reply_frames=3, clock=lambda: 10.0)
        self.state.wire_device = self.device
        with patch.object(first, 'bind_models'):
            one = first.load_window(state=self.state)
        two = second.load_window(self.device, state=self.state)

        def release_windows():
            self.bench.close()
            one.deleteLater()
            two.deleteLater()

        self.addCleanup(release_windows)
        table = one.findChild(QTableWidget, 'exchangeLog')
        diagram = one.findChild(VehicleDiagram, 'vehicleDiagram')
        status = two.findChild(QLabel, 'lblOperationStatus')
        edit = two.findChild(QPushButton, 'btnDeploymentSet')
        prepare = two.findChild(QPushButton, 'btnPrepareCommand')
        send = two.findChild(QPushButton, 'btnDeploymentSend')

        edit.click()
        two.findChild(QLineEdit, 'editDeploymentAngle').setText('20')
        edit.click()
        prepare.click()
        send.click()
        old, = self.device.ledger.rows
        self.assertEqual((old.sent_code, old.params[:2]), (0x23, bytes((0, 20))))
        self.assertFalse(send.isEnabled())
        for _ in range(2):
            self.operate(T3, automatic=False, values={'code': 0x2A, 'P1': 42})
            self.assertTrue(old.waiting)
        self.operate(T3)  # The third sample is still the wrong function code.
        self.assertEqual(table.item(0, 5).text(), '收不到回报')
        self.assertIn('收不到回报', status.text())
        self.assertTrue(send.isEnabled())

        self.operate(T3, automatic=True)  # The original receipt arrives after expiry.
        self.assertEqual(self.received[-1].fields['echo_code'], 0x23)
        self.assertEqual(diagram.wire_readings['forward_deployment'], '-')
        prepare.click()
        send.click()
        self.assertEqual(self.device.pending_row.params, old.params)
        self.operate(T3)  # The simulator separates identical receipts with an idle frame.
        self.assertEqual(self.received[-1].fields['echo_code'], 0)
        self.operate(T3)
        self.assertEqual([table.item(i, 5).text() for i in range(2)], ['已响应', '收不到回报'])
        self.assertEqual(status.text(), '艇端已确认接收')
        for part in ('forward_deployment', 'aft_deployment'):
            self.assertEqual(diagram.wire_readings[part], '指令角 20°')

    def test_multibyte_path_signedness_order_count_and_unused_slots(self):
        profile = Profile(path_sequence_base=0, rx={'path_n': dict(scale=2, signed=True, byteorder='big', unit='cm'),
                                                   'path_e': dict(scale=1, byteorder='little', unit='m')})
        self.connect(profile)
        values = dict(sequence=1, total=2, count=1)
        values.update({'1_path_n': -257, '1_path_e': 1025, '1_path_d': 65535, '9_path_e': 1000})
        self.operate(T4, values=values)
        packet = self.received[-1].raw
        self.assertEqual(packet[3:12], bytes((1,2,1,254,255,1,4,255,255)))
        self.assertEqual(packet[12:62], bytes(50))
        record = self.web.dispatch({'action': 'overview'})['events'][0]['内容']
        self.assertEqual(record['B07～B08 点 1 · 北'], -257)
        self.assertFalse(any('点 9' in k for k in record))
        with self.assertRaises(ValueError):
            self.operate(T4, values={'sequence': 2})
        self.assertEqual(len(self.received), 1)

    def test_periods_and_stop_controls_are_independent_of_http_polling(self):
        self.connect()
        self.operate(T1, 'start', interval=23)
        self.operate(T2, 'start', interval=41)
        deadline = monotonic() + 2
        while [f.kind for f in self.received].count(T2) < 3 and monotonic() < deadline:
            QTest.qWait(10)
        self.assertGreaterEqual([f.kind for f in self.received].count(T2), 3)
        self.operate(T2, 'stop')
        self.received.clear()
        deadline = monotonic() + 2
        while len(self.received) < 2 and monotonic() < deadline:
            QTest.qWait(10)
        self.assertGreaterEqual(len(self.received), 2)
        self.assertEqual({f.kind for f in self.received}, {T1})
        self.web.dispatch(dict(action='frame', operation='stopAll'))
        counters = [f.counter for f in self.received]
        QTest.qWait(80)
        self.assertEqual([f.counter for f in self.received], counters)

    def test_link_badges_follow_selection_and_window_shutdown(self):
        from hmi.ui.screens import third

        self.connect()
        self.state.wire_device = self.device
        self.operate(T2, values=dict(comm_status=0, main_link=1))
        with patch.object(third.OnlineMap, 'show'):
            window = third.load_window(state=self.state)
        try:
            fiber = window.findChild(QLabel, 'lblHeaderFiberLink')
            lora = window.findChild(QLabel, 'lblHeaderLoraLink')
            self.assertTrue(fiber.graphicsEffect().isEnabled())
            self.state.publish_overview({'primary_link': 'lora'}, self.device.source)
            self.assertFalse(fiber.graphicsEffect().isEnabled())
            self.assertTrue(lora.graphicsEffect().isEnabled())
        finally:
            window.deleteLater()
        # A disconnect can arrive after the window is released but before deferred deletion finishes.
        with patch('sys.excepthook') as slot_error:
            self.bench.close()
            slot_error.assert_not_called()

    def test_standalone_simulator_serves_existing_host_over_tcp(self):
        from hmi.simulation.web_peer import WebPeer
        from hmi.simulation.wire_boat import simulator_profile
        from hmi.transport.qt_stream import QtStream
        from hmi.ui.screens import first, second, third

        def wait_for(condition):
            until = monotonic() + 3
            while not condition() and monotonic() < until:
                QTest.qWait(10)
            self.assertTrue(condition())

        profile = simulator_profile(Path(__file__).resolve().parents[1] / 'telemetry-direct.json')
        boat_state, pc_state = ConsoleState(), ConsoleState()
        peer = WebPeer(boat_state, profile)
        web = Simulator(boat_state, WireWebDevice(peer), wire_boat=peer.boat)
        peer.listen('127.0.0.1', 0)
        pc = pc_state.wire_device = WireDevice(pc_state, profile=profile)
        transport = QtStream(pc, tcp=('127.0.0.1', peer.server.serverPort()))
        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(boat_state.deleteLater)
        self.addCleanup(pc_state.deleteLater)
        self.addCleanup(peer.close)
        with patch.object(first, 'bind_models'):
            one = first.load_window(state=pc_state)
        self.addCleanup(one.deleteLater)
        two = second.load_window(pc, state=pc_state)
        self.addCleanup(two.deleteLater)
        with patch.object(third.OnlineMap, 'show'):
            three = third.load_window(state=pc_state)
        self.addCleanup(three.deleteLater)
        self.addCleanup(transport.close)
        self.assertFalse(any(label.property('linkBadge') for label in two.findChildren(QLabel)))
        self.assertIsNone(three.findChild(QLabel, 'wirePrimaryLink'))
        connection = two.findChild(QLabel, 'connectionStatus')

        def texts(*names):
            return tuple(one.findChild(QLabel, name).text() for name in names)

        def send(kind, **data):
            return web.dispatch(dict(action='frame', kind=kind, operation='once', **data))

        def check_badges(states, primary=None):
            colors = {'offline': '#8299ac', 'waiting': '#8299ac', 'online': '#a8f3c6'}
            for window in (one, three):
                for suffix, status in zip(('Fiber', 'Lora', 'Satellite'), states, strict=True):
                    with self.subTest(window=window.objectName(), link=suffix):
                        badge = window.findChild(QLabel, f'lblHeader{suffix}Link')
                        self.assertEqual(badge.property('linkState'), status)
                        self.assertEqual(badge.property('primaryLink'), suffix == primary)
                        self.assertEqual(badge.graphicsEffect().isEnabled(), suffix == primary)
                        expected_color = '#e1fcff' if suffix == primary else colors[status]
                        self.assertEqual(badge.palette().windowText().color().name(), expected_color)
                        self.assertEqual('主链路' in badge.text(), suffix == primary)

        check_badges(('offline',) * 3)
        web.dispatch(dict(action='frame', operation='stopAll'))
        pending = web.dispatch(dict(action='frame', kind=T2, operation='start', interval=75, values={'actual_level': 161}))
        self.assertTrue(pending['enabled'])
        self.assertFalse(pending['running'])
        transport.open()
        wait_for(lambda: T2 in pc.latest)
        self.assertEqual(set(pc.latest), {T2})
        self.assertEqual(pc.latest[T2].fields['actual_level'], 161)
        self.assertEqual(connection.text(), pc.connection_label)
        web.dispatch(dict(action='frame', operation='stopAll'))
        send(T2, values=dict(actual_level=165, dvl_height=253, main_status=0x27, safety_status=3, comm_status=5, main_link=2))
        wait_for(lambda: pc.latest[T2].fields['actual_level'] == 165)
        self.assertEqual(pc.latest[T2].fields['dvl_height'], 253)
        self.assertEqual(pc.latest[T2].raw[50:54], b'\x27\x03\x05\x02')
        self.assertEqual(set(pc.latest), {T2})
        self.assertEqual(texts('lblStatusNavigation', 'lblSafetyStop', 'lblSafetyRelease'), ('故障', '已触发', '已卸载'))
        check_badges(('offline', 'online', 'offline'), 'Lora')
        wait_for(lambda: '主链路 LoRa' in texts('overviewFooter')[0])

        send(T1, values=dict(target_rpm_front=3000, rpm_front=256, target_rpm_rear=1200, rpm_rear=3900,
                             actual_servo_1=23, target_servo_10=29))
        wait_for(lambda: T1 in pc.latest)
        self.assertEqual(pc.latest[T1].raw[31:39], bytes.fromhex('B8 0B 00 01 B0 04 3C 0F'))
        self.assertEqual(pc.latest[T1].raw[40], 23)  # B41, front port foil actual angle.
        self.assertEqual(pc.latest[T1].raw[57], 29)  # B58, tailplane target angle.
        self.assertEqual(pc_state.parts['forward_port_foil'][0], 23)
        self.assertEqual(texts('rpmFrontValue', 'rpmRearValue'), ('256 r/min', '3900 r/min'))
        check_badges(('offline', 'online', 'offline'), 'Lora')
        query = two.findChild(QPushButton, 'btnPropulsorSpeedQuery')
        editors = [two.findChild(QLineEdit, f'editPropulsorSpeedPropulsor{i}') for i in (1, 2)]
        query.click()
        self.assertEqual([editor.text() for editor in editors], ['3000', '1200'])

        results = []
        pc.save_parameters(('PropulsorSpeed',), dict(zip((e.objectName() for e in editors), (3900, 512))), results.append)
        wait_for(lambda: peer.boat.last_control is not None and peer.boat.last_control.code == 0x34)
        send(T3, automatic=True)
        wait_for(lambda: results)
        self.assertEqual(results[-1].detail, '已响应')
        overview = web.dispatch(dict(action='overview'))
        control = next(e for e in overview['events'] if e['类型'] == '遥控帧')
        self.assertEqual((control['方向'], control['内容']['组合功能码']), ('艇端接收', '34H'))
        self.assertEqual(control['内容']['P1～P31'][:4], [0x3C, 0x0F, 0, 2])
        self.assertEqual(overview['control']['crc'], control['内容']['CRC16'])
        send(T1)
        send(T1)
        wait_for(lambda: texts('rpmFrontValue', 'rpmRearValue') == ('3900 r/min', '512 r/min'))
        query.click()
        self.assertEqual([editor.text() for editor in editors], ['3900', '512'])
        for selection, primary in ((1, 'Fiber'), (2, 'Lora'), (3, 'Satellite'), (0, None)):
            send(T2, values=dict(comm_status=0, main_link=selection))
            wait_for(lambda: pc.latest[T2].fields['main_link'] == selection)
            check_badges(('online',) * 3, primary)
        send(T2, values=dict(comm_status=1, main_link=1))  # Selected fiber reports offline.
        wait_for(lambda: pc.latest[T2].fields['comm_status'] == 1)
        check_badges(('offline', 'online', 'online'))
        self.assertFalse(pc.stream.crc_errors)
        transport.close()
        check_badges(('waiting',) * 3)
        self.assertEqual(connection.text(), pc.connection_label)
