"""Third-screen overlays fed exclusively by decoded telemetry, independent of wire format."""

import os
import unittest
from unittest.mock import patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtPositioning import QGeoCoordinate
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QLayout, QPushButton

from hmi.application.console_state import ConsoleState
from hmi.application.mission_guidance import ned_to_wgs
from hmi.application.wire_device import WireDevice
from hmi.simulation.tuning_device import SimulatedTuningDevice
from hmi.simulation.web_device import Simulator
from hmi.ui.components.online_map import OnlineMap
from hmi.ui.screens import third


ORIGIN = (121.06, 37.05)
REPORT = dict(task='演练', path_id=4, waypoint='02', origin=ORIGIN, guidance=1, arrival=0, path_type=0,
              guidance_mode='LOS直线', start_n=0, start_e=0, end_n=160, end_e=0, look_n=30, look_e=0, cross_track=-6.5)


class GuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.state = ConsoleState()
        self.mission = self.state.mission
        self.guide = self.mission.guidance
        self.addCleanup(self.state.deleteLater)

    def display(self):
        return self.guide.display(self.mission.position, self.mission.fix_source)

    def report(self, **values):
        self.state.report_mission_guidance(dict(REPORT, **values), '真实')

    def test_lookahead_uses_current_fix_and_reported_mode(self):
        self.report()
        self.assertIsNone(self.display()['aim'])
        self.state.publish_position(*ORIGIN)
        for mode in ('直线', '曲线', '盘旋'):
            self.report(guidance_mode=mode)
            self.assertEqual(self.display()['mode'], 'LOS ' + mode)
        aim = self.display()['aim']
        self.assertLess(abs(QGeoCoordinate(*ORIGIN[::-1]).distanceTo(QGeoCoordinate(*aim[::-1])) - 30), .15)
        self.assertAlmostEqual(aim[0], ORIGIN[0])
        self.assertGreater(aim[1], ORIGIN[1])
        self.report(look_n=0, look_e=45)
        self.assertGreater(self.display()['aim'][0], ORIGIN[0])
        self.assertIn('-6.5 m', self.display()['tip'])
        for update in (dict(guidance_mode='其他'), dict(look_e=None), dict(guidance=0), dict(guidance=3), dict(guidance=4)):
            self.report(**update)
            self.assertIsNone(self.display()['aim'])
        self.report()
        self.guide.expire()
        self.assertIsNone(self.display()['aim'])
        self.report()
        self.mission.lose_fix()
        self.assertIsNone(self.display()['aim'])

    def test_waypoint_verdict_survives_advancing_to_next_leg(self):
        self.state.publish_position(*ORIGIN)
        self.report(arrival=1, waypoint_distance=0)
        self.assertEqual(self.display()['markers'][0]['state'], 'inside')
        self.report(arrival=2)
        self.assertEqual(self.display()['markers'][0]['state'], 'reached')
        self.assertIsNone(self.display()['aim'])
        self.report(path_id=5, waypoint=3, start_n=160, end_e=70)
        self.assertEqual([(m['id'], m['state']) for m in self.display()['markers']], [(2, 'reached'), (3, 'target')])
        self.assertEqual(len(self.guide.target_lines()), 2)
        self.state.report_mission_execution({'clear': True}, '真实')
        self.assertEqual(self.display()['markers'], [])
        self.assertEqual(self.guide.target_lines(), [])

    def test_ordered_points_supersede_endpoints_without_a_curve_shortcut(self):
        self.report(path_type=2, guidance_mode='盘旋')
        self.assertEqual(self.guide.target_lines(), [])
        points = [(i * i, -i, 3) for i in range(12)]
        base = dict(path_id=4, total=2)
        self.state.report_mission_path(dict(base, sequence=1, points=points[9:]), '真实')
        self.assertEqual(self.guide.target_lines(), [])
        self.state.report_mission_path(dict(base, sequence=0, points=points[:9]), '真实')
        expected = [ned_to_wgs(ORIGIN, n, e) for n, e, _ in points]
        self.assertEqual(self.guide.target_lines(), [expected])
        self.state.report_mission_path(dict(base, sequence=1, revision=2, points=points[9:]), '真实')
        self.assertEqual(self.guide.target_lines(), [])
        self.state.report_mission_path(dict(path_id=4, points=points), '真实')
        self.assertEqual(self.guide.target_lines(), [expected])

    def test_no_guessed_origin_or_cross_source_vector(self):
        self.state.publish_overview(dict(longitude=121.1, latitude=37.1), '模拟')
        self.report(origin=None)
        self.assertEqual(self.guide.target_lines(), [])
        self.assertIn('原点', self.display()['notice'])
        self.report()
        self.assertIsNone(self.display()['aim'])
        self.state.publish_position(*ORIGIN)
        self.assertIsNotNone(self.display()['aim'])
        self.state.report_mission_guidance(dict(REPORT, path_id=99), '模拟')
        self.assertEqual(self.guide.current['path_id'], 4)
        self.report(task='下一任务', origin=None)
        self.assertEqual(self.guide.target_lines(), [])
        self.assertEqual(self.display()['markers'], [])

    def test_simulator_to_third_screen_and_details_on_demand(self):
        simulator = Simulator(self.state, SimulatedTuningDevice(self.state, state=self.state))
        self.state.wire_device = WireDevice(self.state)
        with patch.object(OnlineMap, 'show'):
            window = third.load_window(state=self.state)
            self.addCleanup(window.deleteLater)
            online = window.findChild(OnlineMap)
            simulator.dispatch(dict(action='mission_path', feedback=dict(path_id=4, origin=ORIGIN, points=[(0,0,1), (30,50,2)])))
            simulator.dispatch(dict(action='telemetry', values=dict(longitude=ORIGIN[0], latitude=ORIGIN[1], fix_valid='有效')))
            simulator.dispatch(dict(action='mission_guidance', feedback=REPORT))
            QTest.qWait(200)
            self.assertEqual(online.nav['guidance']['mode'], 'LOS 直线')
            self.assertEqual(online.nav['position'], ORIGIN)
            self.assertEqual(online.target_lines, [[ned_to_wgs(ORIGIN, 0, 0), ned_to_wgs(ORIGIN, 30, 50)]])
            self.assertIsNone(window.findChild(QLabel, 'lblWireGuidance'))
            details = window.findChild(QPushButton, 'btnWireDetails')
            self.assertGreaterEqual(window.findChild(QLayout, 'mapControls').indexOf(details), 0)
            simulator.dispatch(dict(action='telemetry', values=dict(fix_valid='无效')))
            QTest.qWait(200)
            self.assertIsNone(online.nav['guidance']['aim'])

