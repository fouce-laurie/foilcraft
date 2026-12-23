"""Run with PYTHONPATH=ros_ws/src/control python3 -m unittest discover ros_ws/src/control/test."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
import numpy as np
from control.takeoff_controller import EntryController, DeploymentController, EmergenceController, scheduled_controller


class TakeoffTest(unittest.TestCase):
    def test_entry(self):
        inverse = Mock()
        EntryController.compute(inverse, 'state', 'feedback', 1.5, 1., 0., .02)
        inverse.compute.assert_called_once_with('state', 'feedback', 1.5, 1., 0., .02,
                                                takeoff_policy=EntryController)
        self.assertEqual(EntryController.recovery_speed(1.5, [0., .3, 0.]), 6.)

    def test_schedule_and_latch(self):
        for stage in range(1, 6):
            policy = scheduled_controller(stage)
            self.assertIs(policy, DeploymentController if stage <= 3 else EmergenceController)
            for deployed in (False, True):
                for draining in (False, True):
                    inverse = Mock(parameters={'native_v14': {'model_version': 15}, 'prop': {'rpm_max': 4000}})
                    inverse.compute.return_value = (3900., [0]*4, 0., {})
                    diag = dict(stage=stage, speed_reference=4., depth_reference=.4)
                    result = policy.compute(inverse, np.zeros(12), None, diag, .2, .02,
                                            deployed, .1, draining)
                    args, kwargs = inverse.compute.call_args
                    self.assertEqual(args[2:], (4.5 if stage == 1 else 4., .4, .2, .02))
                    self.assertEqual(kwargs, dict(glide=deployed, pitch_reference_rad=.1, takeoff_policy=policy))
                    self.assertEqual(result[0], 4000 if deployed and draining else 3900)

    def test_drain(self):
        ballast = SimpleNamespace(water_volume_m3=[1, 1], capacity_m3=[2, 2])
        self.assertEqual(EmergenceController.drain_targets(-.7, .2, 0., ballast),
                         (.12, .2, -np.deg2rad(2.)))

    def test_attitude(self):
        for policy in (DeploymentController, EmergenceController):
            desired = np.array([.12, 0., 0., 0.])
            weights = policy.attitude(desired, np.zeros(12), np.zeros(3), .1, 0., [0., -.3, 0.])
            np.testing.assert_allclose(desired, [.12, 0., .3, -.8])
            self.assertEqual(weights, (1.2, 24., 10., 6.))
