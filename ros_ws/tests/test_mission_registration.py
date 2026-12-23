"""任务注册拒绝不得覆盖当前执行状态。"""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src' / 'mission'))
from mission.mission_manager import MissionManager


def request(mission_id, radius=1.0):
    point = SimpleNamespace(north_m=10.0, east_m=0.0, down_m=0.0,
                            acceptance_radius_m=radius, required_mode='AUV')
    return SimpleNamespace(mission_id=mission_id, waypoints=[point])


class RegistrationTest(unittest.TestCase):
    def test_register_rejects_busy_and_invalid_without_replacing_task(self):
        acks = []
        manager = SimpleNamespace(task=None, mode=None, phase='T0', detail='',
                                  latest_pose=None,
                                  publish_registration_ack=lambda *args: acks.append(args),
                                  tick=lambda: None)
        MissionManager.on_register(manager, request('first'))
        first_task = manager.task
        self.assertEqual(manager.phase, 'T1')

        self.assertEqual(acks[-1], ('first', True, '任务已注册'))

        MissionManager.on_register(manager, request('second'))
        self.assertIs(manager.task, first_task)
        self.assertEqual(manager.phase, 'T1')
        self.assertEqual(acks[-1][:2], ('second', False))

        manager.phase = 'T6'
        MissionManager.on_register(manager, request('invalid', radius=0.0))
        self.assertIs(manager.task, first_task)
        self.assertEqual(manager.phase, 'T6')
        self.assertEqual(acks[-1][:2], ('invalid', False))

        MissionManager.on_register(manager, request('next'))
        self.assertEqual(manager.task.mission_id, 'next')
        self.assertEqual(manager.phase, 'T1')


class RoutePassageTest(unittest.TestCase):
    def test_foil_passage_requires_local_waypoint_encounter(self):
        from mission.waypoint_task import WaypointTask
        points=[SimpleNamespace(north_m=n,east_m=0.,down_m=-.726,
            acceptance_radius_m=2.,required_mode='FOIL') for n in (100.,1000.)]
        task=WaypointTask('near_first_foil',points)
        task.route_start=(0.,0.,1.)
        self.assertFalse(task.reached((300.,0.,-.72),''))
        self.assertEqual(task.index,0)
        self.assertFalse(task.reached((300.,0.,-.72),'FOIL'))
        self.assertTrue(task.reached((100.,0.,-.72),'FOIL'))
        self.assertEqual(task.index,1)
        self.assertFalse(task.reached((1100.,8.,-.72),'FOIL'))
        self.assertFalse(task.reached((1100.,0.,3.),'FOIL'))
        self.assertFalse(task.reached((1100.,0.,-.72),'FOIL'))
        self.assertTrue(task.reached((1000.,0.,-.72),'FOIL'))
        self.assertTrue(task.complete)


if __name__ == '__main__':
    unittest.main()


def test_auv_beyond_waypoint_plane_is_not_arrival():
    from types import SimpleNamespace
    from mission.waypoint_task import WaypointTask
    waypoint=SimpleNamespace(north_m=0.,east_m=25.,down_m=2.,
                             acceptance_radius_m=2.,required_mode='AUV')
    task=WaypointTask('strict_auv',[waypoint]);task.route_start=(0.,0.,0.)
    assert not task.reached((1.9,142.,2.),'AUV')
    assert task.index==0
    assert task.reached((1.,25.,2.),'AUV')
    assert task.complete


def test_foil_local_plane_crossing_outside_3d_sphere_is_not_arrival():
    from mission.waypoint_task import WaypointTask
    waypoint=SimpleNamespace(north_m=100.,east_m=0.,down_m=1.,
                             acceptance_radius_m=3.,required_mode='FOIL')
    task=WaypointTask('strict_foil',[waypoint]);task.route_start=(0.,0.,1.)
    assert not task.reached((100.,2.9,-.726),'FOIL')
    assert not task.reached((102.9,0.,-.726),'FOIL')
    assert task.index==0
    assert task.reached((100.,2.,-.726),'FOIL')
    assert task.complete
