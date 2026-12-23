"""Golden wire bytes and regression coverage for target queries and the first-screen table."""

import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QPushButton, QTableWidget

from hmi.protocol.frame_decoder import T1, T2, T3, T4, TelemetryStream, decode_telemetry
from hmi.protocol.frame_encoder import BENCH_AXES, EMPTY_PARAMS, encode_command, encode_control, encode_path_frame, crc16
from hmi.protocol.parameters import Profile, TARGETS, SERVO_UI_SLOTS
from hmi.application.console_state import ConsoleState
from hmi.application.wire_device import WireDevice
from hmi.simulation.wire_bench import WireBench, demo_profile, telemetry_bytes

VECTORS = {key: bytes.fromhex(value) for key, value in json.loads(
    Path(__file__).with_name('fixtures').joinpath('v11_frames.json').read_text()).items()}
DOWN = [v for k, v in VECTORS.items() if k.startswith('T')]
P = VECTORS['U1'][9:40]


def echo(code, params=EMPTY_PARAMS, *, counter=33):
    return telemetry_bytes(T3, counter, bytes((code,)) + params + bytes(27))


class CodecTests(unittest.TestCase):
    def test_golden_transmit(self):
        self.assertEqual(crc16(b'123456789'), 0x4B37)
        for name in ('U1', 'U2', 'U3', 'U_IDLE'):
            b = VECTORS[name]
            self.assertEqual(encode_control(b[2], b[3:7], switch_code=b[7], combo_code=b[8], params=b[9:40]), b)
        for kw in ({'switch_code':0x61, 'combo_code':0x21}, {'combo_code':0x39}, {'params': b''}, {'switch_code':1}):
            with self.assertRaises(ValueError):
                encode_control(0, BENCH_AXES, **kw)
        self.assertEqual(encode_command(0, (0, 255, 17, 63), 0)[3:7], bytes((0,255,17,63)))

    def test_mission_route_uses_one_injection_byte(self):
        for route in (1, 10, 255):
            params = bytes((route,)) + bytes(30)
            raw = encode_command(0, BENCH_AXES, 0x38, params)
            self.assertEqual(raw[7:40], bytes((0, 0x38)) + params)
        for params in (EMPTY_PARAMS, b'\x01\x02' + bytes(29)):
            with self.assertRaises(ValueError):
                encode_command(0, BENCH_AXES, 0x38, params)

    def test_telemetry_layout(self):
        f = decode_telemetry(VECTORS['T1']).fields
        self.assertEqual((f['longitude'], f['latitude']), (120, 30))
        self.assertEqual(tuple(f[key] for key in ('target_rpm_front', 'rpm_front', 'target_rpm_rear', 'rpm_rear')),
                         (3900, 256, 1234, 3000))
        self.assertEqual((f['target_servo_1'], f['actual_servo_10']), (0x31, 0x94))
        self.assertTrue(f.keys().isdisjoint({'main_status', 'safety_status', 'comm_status', 'main_link'}))
        self.assertIsNone(decode_telemetry(VECTORS['T1_NAN']).fields['latitude'])
        f = decode_telemetry(VECTORS['T2']).fields
        self.assertEqual((f['path_id'],f['control_capacity'],f['power_capacity']), (9,0x41,0x51))
        self.assertNotIn('point_count', f)
        self.assertEqual(tuple(f[key] for key in ('main_status', 'safety_status', 'comm_status', 'main_link')),
                         (15, 4, 0x46, 1))
        self.assertEqual(f['reserved'], bytes(range(0xA2, 0xAA)))
        for name, code in [('T3',0x30),('T3_QUERY',0x30),('T3_SWITCH',0x6A),('T3_IDLE',0)]:
            self.assertEqual(decode_telemetry(VECTORS[name]).fields['echo_code'],code)
        self.assertEqual(decode_telemetry(VECTORS['T3']).fields['params'], VECTORS['U2'][9:40])

    def test_path_crc_slots_and_packet_bounds(self):
        import struct
        for name, counter, page, points in (
                ('T4_FULL', 41, 1, [(i*208-720, 400-i*96, 16+i) for i in range(9)]),
                ('T4_LAST', 0, 2, [(-300, 1350, 12), (0, -2, 0)])):
            slots = tuple(struct.pack('<hhh', *p) for p in points)
            raw = VECTORS[name]
            self.assertEqual(encode_path_frame(counter, page, 2, slots, sequence_base=1), raw)
            f = decode_telemetry(raw).fields
            self.assertEqual((f['sequence'], f['total'], f['point_count'], f['point_slots']), (page, 2, len(slots), slots))
        body = bytearray(VECTORS['T4_LAST'][3:62])
        body[15:] = bytes(range(44))  # Deliberate nonzero unused slots and B61/B62, all covered by CRC.
        padded = telemetry_bytes(T4, 0, body)
        self.assertEqual(decode_telemetry(padded).fields['point_slots'], slots)
        for index in (0, 5, 17, 40, 60, 61, 62, 63):
            damaged = bytearray(padded); damaged[index] ^= 1
            with self.assertRaises(ValueError):
                decode_telemetry(damaged)
        for header in ((1, 1, 10), (0, 0, 0), (3, 2, 1)):
            body[:3] = bytes(header)
            bad = telemetry_bytes(T4, 3, body)
            stream = TelemetryStream()
            self.assertEqual([f.raw for f in stream.feed(bad + padded)], [padded])
            self.assertEqual((stream.format_errors[T4], stream.crc_errors[T4]), (1, 0))
        empty = encode_path_frame(255, 0, 1, [], sequence_base=0)
        self.assertEqual(decode_telemetry(empty).fields['point_slots'], ())
        for index, total, points in ((0, 2, ()), (1, 0, ()), (2, 2, [bytes(6)] * 10), (1, 2, [bytes(5)])):
            with self.assertRaises(ValueError):
                encode_path_frame(0, index, total, points, sequence_base=1)

    def test_stream_every_split_and_resync(self):
        for payload in DOWN:
            for split in range(1,64):
                stream = TelemetryStream()
                self.assertEqual(stream.feed(b'noise'+payload[:split]), [])
                self.assertEqual([f.raw for f in stream.feed(payload[split:])], [payload])
                self.assertEqual(len(stream.buffer),0)
        corrupt = bytearray(DOWN[0]); corrupt[61] ^= 1
        for payload in (bytes(corrupt), DOWN[0][:-1]):
            stream = TelemetryStream()
            frames = stream.feed(payload+b''.join(DOWN)+b'\xeb')
            self.assertEqual([f.raw for f in frames], DOWN)
            self.assertGreaterEqual(sum(stream.crc_errors.values()),1)
            self.assertEqual(stream.buffer,b'\xeb')


class SessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.t = 1000.0
        self.sent, self.events, self.results = [], [], []
        self.state = ConsoleState()
        # Release test windows before their shared device/state and before another Qt event loop runs.
        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(self.state.deleteLater)
        self.dev = self.state.wire_device = WireDevice(self.state, profile=demo_profile(), axes=BENCH_AXES, clock=lambda: self.t)
        self.state.command_exchange.connect(lambda r, s, v: self.events.append((r,r.echo_code,v)))
        self.dev.attach('test', lambda b: self.sent.append(bytes(b)) or len(b))

    def tearDown(self):
        self.dev.detach()

    def query(self, group):
        self.dev.query_parameters((group,), self.results.append)
        return self.results.pop()

    def test_query_targets_only(self):
        self.assertEqual(self.query('Depth').values,{})
        raw = bytearray(59)
        raw[20:28] = bytes((24,18,60,42,0,87,3,2))
        raw[28:36] = bytes((60, 0, 50, 0, 75, 0, 70, 0))
        raw[36:56] = bytes(range(1, 21))
        self.dev.feed(telemetry_bytes(T1,2,raw))
        self.assertEqual(self.query('Depth').values, {'editDepthSetpoint':6})
        self.assertEqual(self.state.overview['depth'],4.2)
        self.assertAlmostEqual(self.query('Speed').values['editSpeedLongitudinal'],2.4)
        self.assertEqual(self.query('Heading').values['editHeadingSetpoint'],0)
        self.assertEqual(list(self.query('PropulsorSpeed').values.values()),[1200,1500])
        servo = self.query('ServoAngles').values
        self.assertEqual([servo[f'editServoAnglesServo{s}'] for s in SERVO_UI_SLOTS], list(range(1,21,2)))
        self.dev.feed(VECTORS['T2'] + VECTORS['T3_QUERY'])
        self.assertEqual(self.query('Depth').values['editDepthSetpoint'],6)
        self.assertEqual(self.query('Buoyancy').values, {'editBuoyancyParam1':0x31*5,'editBuoyancyParam2':0x33*5})
        self.assertAlmostEqual(self.query('Drainage').values['editDrainageTargetLevel'],0x20*.1)
        self.assertEqual(self.query('Controller').values,{})
        self.assertEqual(self.sent,[])
        self.dev.profile = Profile()
        self.assertEqual(self.query('Depth').values['editDepthSetpoint'], '0x3C (B26)')
        broken = bytearray(telemetry_bytes(T1,2,bytes(59))); broken[-1] ^= 1
        self.dev.feed(broken)
        self.assertEqual(self.query('Depth').values['editDepthSetpoint'],'0x3C (B26)')
        self.dev.detach()
        self.assertEqual(self.query('Depth').values,{})

    def test_ui_zero_then_timeout_ignores_late_echo(self):
        from hmi.ui.screens import first, second
        from hmi.ui.components.trend_board import TrendBoard
        with patch.object(first, 'bind_models'):
            one = first.load_window(state=self.state)
        two = second.load_window(self.dev, state=self.state)
        self.addCleanup(one.deleteLater); self.addCleanup(two.deleteLater)
        get = two.findChild
        btn = lambda name: get(QPushButton,name).click()
        bench = WireBench(self.dev)
        # Deliver fixed packets to the real widgets, without a simulator for UI callbacks.
        bench.cycle()
        inp = get(QLineEdit,'editDepthSetpoint')
        self.assertEqual(inp.text(),'')
        btn('btnDepthQuery')
        self.assertEqual(inp.text(),'6')
        trend = get(TrendBoard).data
        self.assertEqual(trend.samples['depth'][-1][1],4.2)
        self.assertEqual(trend.targets['depth'][-1][1],6)
        bench.data[T1][22] = 70
        bench.cycle()
        self.assertEqual(inp.text(),'6')
        btn('btnDepthQuery'); self.assertEqual(inp.text(),'7')
        btn('btnPrepareCommand'); btn('btnInsPowerOn')
        table = one.findChild(QTableWidget,'exchangeLog')
        cells = lambda: [table.item(0,i).text() for i in (2,3,4,5)]
        self.assertEqual(cells(),['6AH','已发送','-','等待回包'])
        self.dev.feed(VECTORS['T3_IDLE'] * 3)
        self.assertEqual(cells(), ['6AH', '已发送', '00H', '等待回报'])
        for counter in range(4, 8):
            self.dev.feed(echo(0, counter=counter))
        self.assertEqual(cells(), ['6AH', '已发送', '00H', '收不到回报'])
        self.assertIn('5 帧', table.item(0, 5).toolTip())
        self.assertIn('收不到回报', get(QLabel, 'lblOperationStatus').text())
        self.dev.feed(VECTORS['T3_SWITCH'] * 2 + VECTORS['T3_IDLE'])
        self.assertEqual(table.rowCount(), 1)
        self.assertEqual(cells(), ['6AH', '已发送', '00H', '收不到回报'])
        self.assertEqual(len(self.sent),1)
        one.wire_inspector.refresh()
        self.assertIn('B26',one.wire_inspector.pages[0].toPlainText())

    def test_no_cross_matching_and_mismatched_params(self):
        self.dev.submit(0x30, P, '航线查询',self.results.append)
        row = self.events[-1][0]
        self.dev.feed(VECTORS['T3_IDLE']+echo(0x6A))
        self.assertTrue(row.waiting)
        bad = bytearray(P); bad[-1] ^= 1
        self.dev.feed(echo(0x30,bytes(bad)))
        self.assertIn('P31',row.detail)
        self.assertEqual(self.results,[])
        self.dev.feed(VECTORS['T3_QUERY'])
        self.assertEqual(row.status,'已响应')
        self.assertEqual(len(self.results),1)
        self.dev.submit(0x30,P,'再次查询',self.results.append)
        new = self.events[-1][0]
        self.dev.feed(echo(0x30, VECTORS['T3_QUERY'][4:35], counter=2))
        self.assertEqual(new.status, '回报归属待定')
        self.dev.feed(VECTORS['T3_IDLE']+VECTORS['T3_QUERY']); self.assertEqual(new.status,'已响应')

    def test_fifth_fresh_eb92_can_still_confirm_after_counter_wrap(self):
        previous = echo(0, counter=247)
        self.dev.feed(previous)
        self.dev.submit(0x6A, EMPTY_PARAMS, '惯导上电', self.results.append)
        self.dev.feed(previous)  # Replay of the last frame from before the send.
        damaged = bytearray(echo(0x6A))
        damaged[-1] ^= 1
        for counter in (251, 255, 0, 4):
            self.t += 0.3  # Each gap is within the idle limit, even when the total exceeds it.
            idle = echo(0, counter=counter)
            self.dev.feed(VECTORS['T1'] + VECTORS['T2'] + damaged + idle + idle)
            self.dev.tick()
            self.assertIsNotNone(self.dev.pending_row)
            self.assertEqual(self.results, [])
        self.assertEqual(self.dev.stream.crc_errors[T3], 4)
        self.t += 0.3
        self.dev.feed(echo(0x6A, counter=8))
        self.assertEqual([reply.detail for reply in self.results], ['已响应'])

    def test_idle_timeout_releases_queue_and_late_frame_cannot_confirm(self):
        self.dev.submit(0x6A, EMPTY_PARAMS, '惯导上电', self.results.append)
        self.dev.submit(0x6B, EMPTY_PARAMS, '惯导下电', self.results.append)
        old, = self.dev.ledger.rows
        self.t += 0.75
        self.dev.feed(VECTORS['T3_IDLE'])
        self.t += 0.75
        self.dev.feed(VECTORS['T3_IDLE'] + VECTORS['T2'])
        self.dev.tick()
        self.assertTrue(old.waiting)
        self.assertEqual(len(self.sent), 1)
        self.t += 0.25
        self.dev.tick()
        self.assertEqual((old.status, old.waiting, old.response_failed), ('收不到回报', False, True))
        self.assertIn('连续 1 秒', self.results[0].error)
        self.assertEqual(len(self.sent), 2)
        self.t += 1
        self.dev.feed(echo(0x6B))  # Reaches RX after the idle deadline, before the next tick.
        self.assertEqual([row.status for row in self.dev.ledger.rows], ['收不到回报', '收不到回报'])
        self.assertEqual(len(self.results), 2)
        self.assertTrue(all(reply.error for reply in self.results))

    def test_already_received_frames_are_outside_the_next_commands_window(self):
        def send_next(reply):
            self.results.append(reply)
            self.dev.submit(0x6B, EMPTY_PARAMS, '惯导下电', self.results.append)

        self.dev.submit(0x6A, EMPTY_PARAMS, '惯导上电', send_next)
        stale = echo(0x6B, counter=2) + b''.join(echo(0, counter=i) for i in range(3, 8))
        self.dev.feed(echo(0x6A, counter=1) + stale)
        self.assertEqual(len(self.sent), 2)
        self.assertEqual(len(self.results), 1)
        self.assertEqual(self.dev.pending_row.status, '等待回包')
        self.dev.feed(echo(0x6B, counter=8))
        self.assertEqual([reply.detail for reply in self.results], ['已响应', '已响应'])

    def test_short_write_wrap_reconnect(self):
        accepted = bytearray()
        parts = iter((17,0,47))
        def writer(b):
            n = next(parts); accepted.extend(b[:n]); return n
        self.dev.attach('test',writer)
        self.dev.counter = 255
        self.dev.submit(0x6A,EMPTY_PARAMS,'惯导上电',self.results.append)
        self.dev.feed(b''.join(echo(0, counter=i) for i in range(5)))
        self.t += 1.5
        self.dev.tick(); self.assertEqual((self.dev.counter,len(self.events)),(255,0))
        self.dev.tick(); self.assertEqual(self.dev.counter,0)
        self.assertEqual(self.dev.pending_row.status, '等待回包')
        self.assertEqual(bytes(accepted), encode_command(255,BENCH_AXES,0x6A))
        self.dev.feed(VECTORS['T3_IDLE']+VECTORS['T3_SWITCH'][:13])
        old = self.events[0][0]
        self.dev.attach('new',lambda b: len(b)); self.dev.feed(VECTORS['T3_SWITCH'][13:])
        self.assertEqual(old.status,'连接已断开')
        self.dev.feed(VECTORS['T3_SWITCH']); self.assertEqual(old.status,'连接已断开')

    def test_waypoint_binding_sends_the_point_and_waits_for_linked_updates(self):
        from struct import unpack_from
        from PySide6.QtWidgets import QComboBox, QTableWidget
        from hmi.ui.screens import third

        with patch('hmi.ui.components.online_map.OnlineMap.show'):
            window = third.load_window(state=self.state)
            self.addCleanup(window.deleteLater)
            get = window.findChild
            message = get(QLabel, 'lblMissionMessage')
            commit = get(QPushButton, 'btnAppendBottom')
            reserved = get(QPushButton, 'btnSend')
            table = get(QTableWidget, 'waypointsTable')

            def add_point(number, successor, kind, lon, button='btnAppend'):
                get(QPushButton, button).click()
                get(QLineEdit, 'editWaypointNumber').setText(number)
                get(QLineEdit, 'editNextWaypoint').setText(successor)
                get(QComboBox, 'comboWaypointType').setCurrentText(kind)
                get(QLineEdit, 'editLongitude').setText(str(lon))
                get(QLineEdit, 'editLatitude').setText('30')
                commit.click()

            add_point('7', '12', '起始', 120.0)
            self.assertEqual(table.item(0, 0).text(), '07')
            self.assertEqual(len(self.sent), 1)
            first = self.sent[0]
            self.assertEqual((first[8], first[9], first[10], first[12], first[13]), (0x2C, 1, 7, 12, 0))
            self.assertEqual(unpack_from('<dd', first, 15), (120.0, 30.0))
            self.assertIn('等待艇端回报', message.text())
            self.assertFalse(reserved.isEnabled())
            reserved.click()
            self.dev.feed(echo(0, EMPTY_PARAMS))
            mismatch = first[9:12] + bytes((3,)) + first[13:40]
            self.dev.feed(echo(0x2C, mismatch))
            self.assertEqual(len(self.sent), 1)
            self.assertIn('等待艇端回报', message.text())
            self.dev.feed(echo(0x2C, first[9:40]))
            self.assertIn('艇端已确认', message.text())

            add_point('12', '', '结束', 120.5)
            self.assertEqual(len(self.sent), 2)
            last = self.sent[-1]
            self.assertEqual((last[10], last[12], last[13]), (12, 0, 3))
            self.dev.feed(echo(0x2C, last[9:40]))
            self.assertIn('艇端已确认', message.text())

            table.selectRow(0)
            add_point('3', '12', '航行', 120.3, button='btnInsert')
            self.assertEqual(len(self.sent), 3)
            self.assertEqual(table.item(0, 1).text(), '03')
            inserted = self.sent[-1]
            self.assertEqual((inserted[10], inserted[12], inserted[13]), (3, 12, 1))
            self.assertIn('等待艇端回报', message.text())
            self.dev.feed(echo(0x2C, inserted[9:40]))
            self.app.processEvents()
            self.assertEqual(len(self.sent), 4)
            previous = self.sent[-1]
            self.assertEqual((previous[10], previous[12], previous[13]), (7, 3, 0))
            self.assertIn('等待艇端回报', message.text())
            self.dev.feed(echo(0x2C, previous[9:40]))
            self.assertIn('艇端已确认（2 个航点）', message.text())
            reserved.click()
            self.assertEqual(len(self.sent), 4)

    def test_waypoint_binding_keeps_local_data_when_link_or_echo_fails(self):
        from PySide6.QtWidgets import QTableWidget
        from hmi.ui.screens import third

        with patch('hmi.ui.components.online_map.OnlineMap.show'):
            self.dev.detach()
            window = third.load_window(state=self.state)
            self.addCleanup(window.deleteLater)
            get = window.findChild
            message = get(QLabel, 'lblMissionMessage')
            commit = get(QPushButton, 'btnAppendBottom')
            get(QPushButton, 'btnAppend').click()
            get(QLineEdit, 'editLongitude').setText('120.0')
            get(QLineEdit, 'editLatitude').setText('30')
            commit.click()
            self.assertEqual(get(QTableWidget, 'waypointsTable').rowCount(), 1)
            self.assertEqual(self.sent, [])
            self.assertIn('未下发', message.text())

            self.dev.attach('test', lambda raw: self.sent.append(bytes(raw)) or len(raw))
            get(QPushButton, 'btnApply').click()
            commit.click()
            self.assertEqual(len(self.sent), 1)
            self.t += self.dev.reply_idle_s + 0.1
            self.dev.tick()
            self.assertIn('未获确认', message.text())

            get(QPushButton, 'btnApply').click()
            commit.click()
            self.assertEqual(len(self.sent), 2)
            self.dev.feed(echo(0x2C, self.sent[-1][9:40]))
            self.assertIn('艇端已确认', message.text())
            self.assertEqual(get(QTableWidget, 'waypointsTable').rowCount(), 1)

    def test_wire_pages_to_map_and_both_inspector_tabs(self):
        from PySide6.QtTest import QTest
        from hmi.application.mission_guidance import ned_to_wgs
        from hmi.simulation.wire_bench import DEMO_PATH
        from hmi.ui.components.mission_views import RouteMap
        from hmi.ui.components.online_map import OnlineMap
        from hmi.ui.screens import third

        with patch.object(OnlineMap, 'show'):
            window = third.load_window(state=self.state)
            self.addCleanup(window.deleteLater)
            online, offline = window.findChild(OnlineMap), window.findChild(RouteMap)
            bench = WireBench(self.dev)
            bench.cycle()
            self.assertIsNone(self.state.mission.guidance.current)  # Cached raw frames do not start a task.
            self.dev.submit_switch('btnStartMission', None)
            bench.boat.path_tick = 0
            bench.cycle()
            self.assertEqual(self.state.mission.guidance.target_lines(), [])  # 9/12 points, curve still incomplete.
            bench.cycle()
            QTest.qWait(160)
            origin = (121.06, 37.05)
            self.assertEqual(online.nav['position'], origin)
            self.assertEqual(offline.nav, online.nav)
            self.assertEqual(online.target_lines, [[ned_to_wgs(origin, n, e) for n, e, _ in DEMO_PATH]])
            self.assertEqual(offline.target_lines, online.target_lines)
            guide = online.nav['guidance']
            self.assertEqual((guide['mode'], guide['aim']), ('LOS 曲线', ned_to_wgs(origin, 240, 80)))
            self.assertEqual(guide['markers'], [dict(id=7, point=ned_to_wgs(origin, 160, 800), state='target')])
            for text in ('-6.5 m', '前视距离 250 m', '距航点（三维） 820 m'):
                self.assertIn(text, guide['tip'])
            inspector = window.wire_inspector
            inspector.tabs.setCurrentIndex(3)
            self.assertIn('共 12 点', inspector.pages[3].toPlainText())
            self.assertIn('B19–B24    点 3', inspector.pages[3].toPlainText())
            self.assertNotIn('点 4 ', inspector.pages[3].toPlainText())
            inspector.tabs.setCurrentIndex(1)
            self.assertIn('B55–B62    预留', inspector.pages[1].toPlainText())
            bench.data[T2][37] = 1  # B41, inside radius does not confirm arrival.
            bench.cycle()
            self.assertEqual(self.state.mission.guidance.display(origin, '真实')['markers'][0]['state'], 'inside')
            bench.data[T2][37] = 2
            bench.cycle()
            QTest.qWait(160)
            self.assertIsNone(offline.nav['guidance']['aim'])
            self.assertEqual(online.nav['guidance']['markers'][0]['state'], 'reached')

    def test_path_association_out_of_order_and_interrupted_transfer(self):
        self.dev.feed(VECTORS['T1'])
        self.dev.submit_switch('btnStartMission', None)
        guide = self.state.mission.guidance
        full, last = VECTORS['T4_FULL'], VECTORS['T4_LAST']
        data = WireBench(self.dev).data[T2]
        def report(path):
            data[38] = path  # B42
            self.dev.feed(telemetry_bytes(T2, 12, data))

        self.dev.feed(last)
        report(9)
        self.assertFalse(guide.pages)  # No retrospective attribution to a later B42.
        self.dev.feed(last + last)
        self.assertFalse(guide.target_lines())
        self.dev.feed(full)
        self.assertEqual(guide.pages[9].line[-2:], ((-300, 1350, 12), (0, -2, 0)))
        self.assertEqual(len(guide.pages[9].line), 11)
        # A new response can repeat an unchanged first page, then replace only the tail.
        single = encode_path_frame(255, 2, 2, [bytes(6)], sequence_base=1)
        self.dev.feed(full + single)
        self.assertEqual(len(guide.pages[9].line), 10)
        report(10)
        self.dev.feed(full)
        report(11)
        self.dev.feed(last)
        self.assertFalse(guide.pages)
        self.assertIn('等待本路径首包', self.dev.path_note)
        self.dev.feed(full + last)
        self.assertEqual(len(guide.pages[11].line), 11)
        self.t += 16
        self.dev.feed(single)
        self.assertIn('仅保留原码', self.dev.path_note)
        self.dev.attach('新连接', lambda raw: len(raw))
        self.dev.feed(last)
        self.assertFalse(guide.pages)
        self.assertIsNone(guide.current)

    def test_map_profile_uncalibrated_and_zero_based_big_endian(self):
        import struct
        from hmi.ui.components.wire_panels import details

        self.dev.profile = Profile(mission_origin=(121.06, 37.05))
        t2 = telemetry_bytes(T2, 1, WireBench(self.dev).data[T2])
        self.dev.feed(VECTORS['T1'])
        self.dev.submit_switch('btnStartMission', None)
        self.dev.feed(t2 + VECTORS['T4_LAST'])
        guide = self.state.mission.guidance
        self.assertEqual(guide.origin, (120, 30))
        self.assertFalse(guide.pages)
        self.assertIsNone(guide.display(self.state.position, '真实')['aim'])
        self.assertIn('D4 FE 46 05 0C 00', details(self.dev.latest[T4], self.dev))
        self.assertIn('分包序号起点待确认', self.dev.path_note)
        self.dev.profile = Profile(path_sequence_base=0, rx={
            'path_n': dict(scale=1, unit='cm', signed=True, byteorder='big'),
            'path_e': dict(scale=1, unit='mm', signed=False, byteorder='big')})
        slots = [struct.pack('>hHH', -300, 40123, 99), bytes(6)]
        self.dev.feed(t2 + encode_path_frame(1, 0, 1, slots, sequence_base=0))
        self.assertEqual(guide.pages[9].line, ((-3.0, 40.123, None), (0, 0, None)))
        self.assertEqual(len(guide.target_lines()[0]), 2)
        self.assertEqual(guide.target_lines()[0][-1], (120, 30))
        self.dev.feed(VECTORS['T4_LAST'])  # B04=2/B05=2 is out of bounds in a zero-based profile.
        self.assertEqual(self.dev.stream.format_errors[T4], 1)
        self.assertEqual(len(guide.pages[9].line), 2)

    def test_joystick_during_outstanding_command(self):
        self.dev.submit(0x30, P, '航线查询', self.results.append)
        self.dev.send_axes((0, 128, 222, 255))
        self.assertEqual(self.sent[-1], encode_command(1, (0, 128, 222, 255), 0))
        self.assertEqual(len(self.dev.ledger.rows), 1)
        self.dev.feed(VECTORS['T3_IDLE'] + VECTORS['T3_QUERY'])
        self.assertEqual(self.events[-1][2], '已响应')

    def test_tcp_loopback_with_real_qt_transport(self):
        from PySide6.QtNetwork import QHostAddress, QTcpServer
        from PySide6.QtTest import QTest
        from time import monotonic
        from hmi.transport.qt_stream import QtStream

        def wait_until(check):
            until = monotonic() + 2
            while not check() and monotonic() < until:
                QTest.qWait(5)
            self.assertTrue(check())

        self.dev.detach()
        server = QTcpServer()
        self.assertTrue(server.listen(QHostAddress.SpecialAddress.LocalHost, 0), server.errorString())
        stream = QtStream(self.dev, tcp=('127.0.0.1', server.serverPort()))
        try:
            stream.open()
            wait_until(lambda: server.hasPendingConnections() and self.dev.writer is not None)
            peer = server.nextPendingConnection()
            self.dev.submit(0x30, P, '航线查询', self.results.append)
            wait_until(lambda: peer.bytesAvailable() == 64)
            self.assertEqual(bytes(peer.readAll()), encode_command(0, BENCH_AXES, 0x30, P))
            peer.write(VECTORS['T2'] + VECTORS['T3_IDLE'] + VECTORS['T3_QUERY'][:11]); peer.flush()
            wait_until(lambda: self.events[-1][2] == '等待回报')
            peer.write(VECTORS['T3_QUERY'][11:]); peer.flush()
            wait_until(lambda: self.events[-1][2] == '已响应')
            self.assertEqual(len(self.results), 1)
            self.assertTrue(self.query('Buoyancy').values)
            peer.write(VECTORS['T1']); peer.flush()
            wait_until(lambda: self.state.position is not None)
            self.dev.submit_switch('btnStartMission', None)
            wait_until(lambda: peer.bytesAvailable() == 64)
            self.assertEqual(bytes(peer.readAll()), encode_command(1, BENCH_AXES, 0x62))
            peer.write(VECTORS['T2'] + VECTORS['T4_LAST'] + VECTORS['T4_FULL']); peer.flush()
            wait_until(lambda: len(self.state.mission.guidance.target_lines()) == 1)
            self.assertEqual(len(self.state.mission.guidance.pages[9].line), 11)
        finally:
            stream.close()
            server.close()

    def test_early_reply_held_until_submission(self):
        def writer(b):
            self.dev.feed(VECTORS['T3_QUERY'])
            self.assertEqual(self.results,[])
            return len(b)
        self.dev.attach('test',writer)
        self.dev.submit(0x30,P,'航线查询',self.results.append)
        self.assertEqual(self.events[-1][2],'已响应')
        self.assertEqual(len(self.results),1)


if __name__ == '__main__':
    unittest.main()
