"""主状态机与航点进度：无需 DDS 和硬件的行为检查。"""

from pathlib import Path
import sys
import time
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src' / 'mission'))
from mission.main_mode import MainMode
from mission.waypoint_task import WaypointTask


class MainModeTest(unittest.TestCase):
    def test_task_driven_cycle_and_transition_id(self):
        machine = MainMode()
        self.assertEqual(machine.state, 'S1')
        self.assertIsNone(machine.set_intent('m1', 'FOIL'))
        self.assertEqual(machine.state, 'S1')
        self.assertIsNone(machine.set_readiness(True))
        self.assertEqual(machine.state, 'S2')
        request = machine.set_intent('m1', 'FOIL')
        self.assertEqual((request[1], request[2]), ('S3', 'S4'))
        self.assertEqual(machine.state, 'S3')
        self.assertFalse(machine.navigation_enabled)
        self.assertFalse(machine.finish('wrong', True, ''))
        self.assertEqual(machine.state, 'S3')
        self.assertTrue(machine.finish(request[0], True, '展开完成'))
        self.assertEqual(machine.state, 'S4')
        self.assertTrue(machine.navigation_enabled)
        request = machine.set_intent('m1', 'AUV')
        self.assertEqual((request[1], request[2]), ('S5', 'S2'))
        self.assertTrue(machine.finish(request[0], True, '入水完成'))
        self.assertEqual(machine.state, 'S2')

    def test_failed_transition_recovers_and_emergency_latches(self):
        machine = MainMode()
        machine.set_readiness(True)
        machine.set_intent('m1', 'AUV')
        request = machine.set_intent('m1', 'FOIL')
        self.assertTrue(machine.finish(request[0], False, '机构无反馈'))
        self.assertEqual(machine.state, 'S5')
        self.assertTrue(machine.controlled_exit)
        self.assertNotEqual(machine.pending_id, request[0])
        self.assertFalse(machine.navigation_enabled)
        self.assertIsNone(machine.set_intent('m1', 'AUV'))
        self.assertTrue(machine.emergency('进水'))
        self.assertEqual(machine.state, 'S6')
        self.assertIsNone(machine.set_intent('m1', 'FOIL'))
        self.assertEqual(machine.state, 'S6')

    def test_transition_timeout_never_implies_success(self):
        machine = MainMode()
        machine.set_readiness(True)
        machine.set_intent('m1', 'AUV')
        request = machine.set_intent('m1', 'FOIL')
        machine.pending_since = time.monotonic() - 61.0
        self.assertTrue(machine.expire(60.0))
        self.assertEqual(machine.state, 'S5')
        self.assertFalse(machine.finish(request[0], True, '过期结果'))
        self.assertIsNone(machine.set_intent('m1', 'FOIL'))
        self.assertEqual(machine.state, 'S5')
        recovery_id = machine.pending_id
        self.assertNotEqual(recovery_id, request[0])
        self.assertTrue(machine.controlled_exit)
        self.assertTrue(machine.finish(recovery_id, True, '速度、浸深、折叠已确认'))
        self.assertEqual(machine.state, 'S2')
        self.assertFalse(machine.controlled_exit)

    def test_exit_timeout_escalates_and_uses_injected_clock(self):
        now=[1.0]
        machine=MainMode(clock=lambda:now[0])
        machine.set_readiness(True);machine.set_intent('m1','AUV')
        old=machine.set_intent('m1','FOIL')[0]
        now[0]=62.0
        self.assertTrue(machine.expire(60.0))
        recovery=machine.pending_id
        self.assertFalse(machine.finish(old,True,'late'))
        machine.set_intent('m1','FOIL')
        self.assertEqual(machine.pending_id,recovery)
        now[0]=123.0
        self.assertTrue(machine.expire(60.0))
        self.assertEqual(machine.state,'S6')
        self.assertFalse(machine.finish(recovery,True,'late recovery'))

    def test_waypoint_requires_mode_and_distance(self):
        points = [
            SimpleNamespace(north_m=10.0, east_m=0.0, down_m=2.0,
                            acceptance_radius_m=1.0, required_mode='AUV'),
            SimpleNamespace(north_m=20.0, east_m=0.0, down_m=0.0,
                            acceptance_radius_m=1.0, required_mode='FOIL'),
        ]
        task = WaypointTask('m1', points)
        self.assertFalse(task.reached((10, 0, 2), 'FOIL'))
        self.assertFalse(task.reached((8, 0, 2), 'AUV'))
        self.assertTrue(task.reached((10, 0, 2), 'AUV'))
        self.assertEqual(task.index, 1)
        self.assertFalse(task.reached((20, 0, 0), 'AUV'))
        self.assertTrue(task.reached((20, 0, 0), 'FOIL'))
        self.assertTrue(task.complete)
        self.assertFalse(task.reached((20, 0, 0), 'FOIL'))


if __name__ == '__main__':
    unittest.main()
