"""Exercise both screens through the same byte link and frame panel as --simulator."""

import os
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QLineEdit, QListWidget, QPushButton

from hmi.application.console_state import ConsoleState
from hmi.application.mission_guidance import ned_to_wgs
from hmi.application.wire_device import NO_MISSION_FIX, NO_MISSION_ROUTE, WireDevice
from hmi.protocol.frame_decoder import T1, T2, T3, T4
from hmi.protocol.frame_encoder import EMPTY_PARAMS
from hmi.simulation.web_device import Simulator
from hmi.simulation.wire_bench import WireBench
from hmi.simulation.wire_boat import simulator_profile
from hmi.simulation.wire_web import WireWebDevice
from hmi.ui.components.mission_views import RouteMap
from hmi.ui.components.online_map import OnlineMap
from hmi.ui.screens import second, third


ORIGIN = (121.067, 37.051)
WAYPOINTS = ((7, (200, 0)), (3, (200, 180)), (12, (350, 180)))
PROFILE = Path(__file__).resolve().parents[1] / 'telemetry-direct.json'


class TaskSwitchNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.now = 1000.0
        self.state = ConsoleState()
        self.mission = self.state.mission
        self.device = self.state.wire_device = WireDevice(
            self.state, profile=simulator_profile(PROFILE), source='模拟', clock=lambda: self.now,
        )
        self.bench = WireBench(self.device)
        self.boat = self.bench.boat
        self.web = Simulator(self.state, WireWebDevice(self.bench), wire_boat=self.boat)
        self.second = second.load_window(state=self.state)
        with patch.object(OnlineMap, 'show'):
            self.third = third.load_window(state=self.state)
        self.offline = self.third.findChild(RouteMap)
        self.online = self.third.findChild(OnlineMap)
        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(self.state.deleteLater)
        self.addCleanup(self.second.deleteLater)
        self.addCleanup(self.third.deleteLater)
        self.addCleanup(self.bench.close)
        self.bench.open()
        self.web.dispatch(dict(action='frame', operation='stopAll'))

    def frame(self, kind, **values):
        self.web.dispatch(dict(action='frame', kind=kind, operation='once', values=values))

    def fix(self, point):
        self.frame(T1, longitude=point[0], latitude=point[1])

    def click_switch(self, button):
        self.second.findChild(QPushButton, 'btnPrepareCommand').click()
        self.second.findChild(QPushButton, button).click()

    def select_route(self, row):
        routes = self.third.findChild(QListWidget, 'routesList')
        routes.setCurrentRow(row)
        routes.itemClicked.emit(routes.item(row))

    def upload(self, waypoints=WAYPOINTS):
        get = self.third.findChild
        message = get(QLabel, 'lblMissionMessage')
        for index, (number, local) in enumerate(waypoints):
            get(QPushButton, 'btnAppend').click()
            get(QLineEdit, 'editWaypointNumber').setText(str(number))
            last = index + 1 == len(waypoints)
            get(QLineEdit, 'editNextWaypoint').setText('' if last else str(waypoints[index + 1][0]))
            lon, lat = ned_to_wgs(ORIGIN, *local)
            get(QLineEdit, 'editLongitude').setText(f'{lon:.6f}')
            get(QLineEdit, 'editLatitude').setText(f'{lat:.6f}')
            get(QPushButton, 'btnAppendBottom').click()
            self.assertEqual((self.boat.last_control.combo_code, self.boat.last_control.params[1]), (0x2C, number))
            self.assertIn('等待艇端回报', message.text())
            for _ in range(len(waypoints) + 1):
                self.frame(T3)
                self.app.processEvents()  # An affected predecessor can be sent after the edited point's reply.
                if '艇端已确认' in message.text():
                    break
            self.assertIn('艇端已确认', message.text())
        before = self.boat.last_control
        reserved = get(QPushButton, 'btnSend')
        self.assertFalse(reserved.isEnabled())
        reserved.click()
        self.assertIs(self.boat.last_control, before)

    def maps(self, position):
        QTest.qWait(150)
        self.assertEqual(self.offline.position, position)
        self.assertEqual(self.online.nav['position'], position)
        self.assertEqual(self.offline.nav, self.online.nav)
        self.assertEqual(self.offline.target_lines, self.online.target_lines)
        return self.online.nav, self.online.target_lines

    def test_uploaded_route_from_click_to_end_and_restart(self):
        self.fix((121.066, 37.051))
        nav, lines = self.maps((121.066, 37.051))
        self.assertEqual(nav['segments'], [])
        self.assertFalse(lines)
        self.assertIsNone(nav['guidance']['aim'])
        self.upload()
        self.assertEqual([(packet[1], packet[3], packet[4]) for packet in self.boat.waypoints.values()],
                         [(7, 3, 0), (3, 12, 1), (12, 0, 3)])

        self.fix(ORIGIN)
        self.click_switch('btnStartMission')
        self.assertEqual((self.mission.origin, self.boat.mission_origin), (ORIGIN, ORIGIN))
        self.assertEqual(self.boat.last_control.params, EMPTY_PARAMS)
        self.assertEqual(self.boat.last_control.switch_code, 0x62)
        self.assertEqual(self.online.nav['segments'], [[ORIGIN]])
        self.assertIsNotNone(self.device.pending_row)  # Capture beats the EB 92 reply.
        moved = ned_to_wgs(ORIGIN, 20, -10)
        self.fix(moved)
        self.frame(T2)
        self.frame(T3)
        nav, lines = self.maps(moved)
        self.assertEqual(nav['segments'], [[ORIGIN, moved]])
        self.assertEqual(lines, [[ORIGIN, ned_to_wgs(ORIGIN, *WAYPOINTS[0][1])]])
        self.assertEqual(nav['guidance']['markers'][0]['id'], 7)
        self.assertIsNotNone(nav['guidance']['aim'])

        for index, (number, local) in enumerate(WAYPOINTS):
            self.fix(ned_to_wgs(ORIGIN, *local))
            for verdict in (1, 2):
                self.frame(T2)
                fields = self.device.latest[T2].fields
                self.assertEqual((fields['waypoint'], fields['arrival']), (number, verdict))
            self.frame(T2)
            next_number = WAYPOINTS[min(index + 1, len(WAYPOINTS) - 1)][0]
            self.assertEqual(self.device.latest[T2].fields['waypoint'], next_number)
            self.assertEqual(self.mission.origin, ORIGIN)
        self.assertEqual(list(self.mission.guidance.reached), [7, 3, 12])

        self.click_switch('btnEndMission')
        self.assertEqual(self.boat.last_control.switch_code, 0x63)
        frozen = self.mission.track.copy()
        new_origin = (121.069, 37.052)
        self.fix(new_origin)
        self.frame(T2, guidance=1)  # A late guidance packet cannot reopen the completed task.
        self.frame(T3)
        nav, _ = self.maps(new_origin)
        self.assertEqual(nav['segments'], [frozen])
        self.assertIsNone(nav['guidance']['aim'])
        self.click_switch('btnStartMission')
        self.assertEqual((self.mission.origin, self.boat.mission_origin), (new_origin, new_origin))
        self.assertEqual(self.online.nav['segments'], [[new_origin]])
        self.assertFalse(self.online.target_lines)
        self.frame(T2)
        self.assertEqual(self.mission.guidance.target_lines()[0][0], new_origin)

    def test_route_click_gives_the_selected_route_for_the_next_start(self):
        self.assertIsNone(self.boat.last_control)  # The default UI selection sends nothing.
        self.upload()
        self.third.findChild(QPushButton, 'btnNewRoute').click()
        self.upload(((21, (-180, 0)), (22, (-300, 0))))
        self.assertEqual(self.boat.uploaded_route, 2)
        self.assertIsNone(self.boat.selected_route)
        self.fix(ORIGIN)

        self.select_route(0)
        selected = self.boat.last_control
        self.assertEqual((selected.switch_code, selected.combo_code, selected.params),
                         (0, 0x38, b'\x01' + bytes(30)))
        self.assertFalse(self.boat.auto_guidance)
        self.assertFalse(self.mission.active)
        self.click_switch('btnStartMission')
        self.assertIs(self.boat.last_control, selected)  # Wait for the selected route's EB 92.
        self.frame(T3)
        self.device.tick()
        self.assertEqual(self.boat.last_control.switch_code, 0x62)
        self.assertEqual([number for number, _ in self.boat.mission_points], [7, 3, 12])
        self.assertEqual(self.boat.mission_origin, ORIGIN)
        self.frame(T2)
        targets = self.mission.guidance.target_lines()
        self.assertEqual(targets, [[ORIGIN, ned_to_wgs(ORIGIN, *WAYPOINTS[0][1])]])
        self.frame(T3)

        self.select_route(1)
        self.assertEqual(self.boat.last_control.params, b'\x02' + bytes(30))
        self.frame(T3)
        self.assertEqual([number for number, _ in self.boat.mission_points], [7, 3, 12])
        self.click_switch('btnEndMission')
        self.frame(T3)
        self.click_switch('btnStartMission')
        self.assertEqual([number for number, _ in self.boat.mission_points], [21, 22])

    def test_unconfirmed_route_does_not_send_a_waiting_start(self):
        self.upload()
        self.fix(ORIGIN)
        self.select_route(0)
        selected = self.boat.last_control
        self.click_switch('btnStartMission')
        self.now += self.device.reply_idle_s + 0.1
        self.device.tick()
        self.assertIs(self.boat.last_control, selected)
        self.assertFalse(self.mission.active)
        self.assertEqual(self.mission.track, [])
        label = self.second.findChild(QLabel, 'lblOperationStatus')
        self.assertEqual(label.text(), NO_MISSION_ROUTE)

        self.frame(T3)  # A delayed acknowledgement cannot revive the cancelled start.
        self.click_switch('btnStartMission')
        self.assertIs(self.boat.last_control, selected)
        self.assertEqual(label.text(), NO_MISSION_ROUTE)

    def test_curves_los_and_reconnect_use_only_current_frames(self):
        self.upload()
        self.fix(ORIGIN)
        self.click_switch('btnStartMission')
        self.frame(T3)
        curve = [(i * 10, i * i, 4) for i in range(12)]
        packets = [dict(sequence=i + 1, total=2, count=len(points), **{
            f'{index}_{axis}': value for index, point in enumerate(points, 1)
            for axis, value in zip(('path_n', 'path_e', 'path_d'), point)
        }) for i, points in enumerate((curve[:9], curve[9:]))]
        report = dict(waypoint=7, arrival=0, path_id=42, path_type=1, guidance=1, guidance_mode=1,
                      start_n=0, start_e=0, end_n=11, end_e=12, look_n=4, look_e=3)
        self.web.frames.automatic[T4] = False
        self.frame(T4, **packets[0])
        self.assertFalse(self.mission.guidance.pages)  # Pre-click EB 91 is still available as raw data only.
        self.frame(T2, **report)
        self.frame(T4, **packets[0])
        self.assertEqual(self.mission.guidance.target_lines(), [])

        self.bench.close()
        self.bench.open()
        self.assertTrue(self.mission.active)
        self.assertEqual(self.mission.origin, ORIGIN)
        self.frame(T4, **packets[1])
        self.assertFalse(self.mission.guidance.pages)
        self.frame(T2, **report)
        self.frame(T4, **packets[1])
        self.assertEqual(self.mission.guidance.target_lines(), [])  # First page from the old link was discarded.
        self.frame(T4, **packets[0])
        self.fix(ORIGIN)
        nav, lines = self.maps(ORIGIN)
        self.assertEqual(lines, [[ned_to_wgs(ORIGIN, n, e) for n, e, _ in curve]])
        aim = ned_to_wgs(ORIGIN, 40, 30)
        self.assertEqual(nav['guidance']['aim'], aim)

        moved = (121.0673, 37.0512)
        self.fix(moved)
        nav, _ = self.maps(moved)
        self.assertEqual(nav['segments'][-1][-1], nav['position'])
        self.assertEqual(nav['guidance']['aim'], aim)
        self.frame(T2, look_n=8, look_e=6)
        nav, _ = self.maps(moved)
        self.assertEqual(nav['guidance']['aim'], ned_to_wgs(ORIGIN, 80, 60))
        self.frame(T2, guidance=0)
        self.assertIsNone(self.maps(moved)[0]['guidance']['aim'])
        self.frame(T2, guidance=1)
        self.boat.fix_valid = False
        self.frame(T1)
        self.assertIsNone(self.maps(None)[0]['guidance']['aim'])
        self.assertIsNone(self.mission.track[-1])
        self.boat.fix_valid = True
        self.fix(moved)
        self.assertIsNotNone(self.maps(moved)[0]['guidance']['aim'])

    def test_start_requires_a_fresh_valid_eb90(self):
        self.now += 15
        self.click_switch('btnStartMission')
        label = self.second.findChild(QLabel, 'lblOperationStatus')
        self.assertEqual(label.text(), NO_MISSION_FIX)
        self.assertFalse(self.mission.active)
        self.assertIsNone(self.boat.last_control)

        self.boat.fix_valid = False
        self.frame(T1)
        self.click_switch('btnStartMission')
        self.assertEqual(label.text(), NO_MISSION_FIX)
        self.assertIsNone(self.boat.last_control)
        self.assertEqual(self.mission.track, [])

    def test_unsent_start_returns_to_waiting(self):
        def fail_write(_):
            raise OSError('测试发送失败')

        self.device.attach('测试链路', fail_write)
        self.fix(ORIGIN)
        self.click_switch('btnStartMission')
        self.assertFalse(self.mission.active)
        self.assertIsNone(self.mission.origin)
        self.assertEqual(self.mission.track, [])
        self.assertIn('测试发送失败', self.second.findChild(QLabel, 'lblOperationStatus').text())
