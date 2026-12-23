"""用构造的传感器反馈检查起滑流程，不需要启动 ROS 或仿真服务。"""
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

import numpy as np

from auv14.parameters import default_parameters
from control.state_processing import foil_height_reference
from control.takeoff_control import TakeoffRun
from control.takeoff_control import DeploymentController, EmergenceController


class RunTest(TestCase):
    def setUp(self):
        self.run = TakeoffRun()
        self.x = np.zeros(12)
        self.x[2], self.x[6] = 1., 1.5
        self.feedback = SimpleNamespace(front_fold_deg=0., rear_fold_deg=0.,
            front_tank_m=.04, rear_tank_m=.04, propeller_rpm=1000., fixed_propeller_rpm=1000.,
            foil_deg=[4.]*4, rudder_deg=0., glide_rudder_deg=0.)
        self.cmd = SimpleNamespace()
        p = default_parameters()
        p['native_v14'] = dict(enable=True, model_version=15)
        self.inverse = Mock(parameters=p)
        self.inverse.compute.return_value = (2500., [4.]*4, 1.,
            dict(main_rudder_deg=1., glide_rudder_deg=-1.))

    def entry(self, now, drain=False):
        return self.run.entry(self.cmd, self.inverse, self.x, self.feedback, now, .02, 0.,
            pre_drain=drain, staging_speed=1.5, staging_depth=1., tank_neutral=(.04,.04))

    def test_drain_hold_and_uninterrupted_dwell(self):
        self.entry(0., True)
        self.x[6] = 1.2
        self.entry(1., True)
        self.assertEqual(self.inverse.compute.call_args.args[2], 1.5)
        self.entry(2.)
        self.x[7] = .3
        self.assertIn('sway_mps', self.entry(4.9))
        self.x[7] = 0.
        self.entry(5.)
        self.assertIsNotNone(self.entry(7.99))
        self.assertIsNone(self.entry(8.))
        self.assertEqual(self.run.start_depth, 1.)

    def test_five_stages_and_handoff(self):
        # 缩短阶段时间，仅检查状态机和指令传递。分配器用确定性输出替代。
        from unittest.mock import patch
        self.entry(0.)
        self.assertIsNone(self.entry(3.))
        p = self.inverse.parameters
        fold = float(np.rad2deg(p['fold']['delta_max']))
        opts = dict(post_takeoff_speed_target=5.5, stage1_min_time=.04,
                    deploy_duration=.02, trim_hold_time=.02, lift_duration=.02,
                    progress_min_speed=4., drain_foil_immersion_m=.45, fold_max_deg=fold)
        self.x[6] = 5.5
        def step(i, draining=False):
            with patch('control.control_allocation.limits', return_value=(-np.ones(6)*20, np.ones(6)*20)):
                result = self.run.advance(self.cmd, self.inverse, self.x, self.feedback,
                    3.+i*.02, .02, 0., takeoff_guidance_ok=True, transition_id='a',
                    options=opts, fold_deg=fold, immersion=.2, draining=draining,
                    ballast=SimpleNamespace(water_volume_m3=[1.,1.], capacity_m3=[2.,2.]))
            self.assertEqual(self.cmd.rudder_deg, 1.)
            self.assertEqual(self.cmd.glide_rudder_deg, -1.)
            return result['stage']
        self.assertEqual([step(0), step(1)], [1, 2])
        self.feedback.front_fold_deg = self.feedback.rear_fold_deg = fold
        self.assertEqual(step(2), 3)
        self.assertIs(self.inverse.compute.call_args.kwargs['takeoff_policy'], DeploymentController)
        self.assertTrue(self.inverse.compute.call_args.kwargs['glide'])
        self.assertEqual(step(3, True), 4)
        self.assertIs(self.inverse.compute.call_args.kwargs['takeoff_policy'], EmergenceController)
        self.assertFalse(self.run.ready_for_cruise(self.x, self.feedback, p, .2, 5.5))
        self.x[2], self.x[4] = foil_height_reference(fold, fold, p, .2)
        self.assertEqual(step(4), 5)
        self.assertTrue(self.run.ready_for_cruise(self.x, self.feedback, p, .2, 5.5))
        self.assertFalse(self.run.ready_for_cruise(self.x, self.feedback, p, .2, 6.))
