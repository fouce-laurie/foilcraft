"""Exercise the real bounded solver with a deterministic, rudder-sensitive plant."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from control import control_allocation as v14_allocation
from legacy_control.disturbance_pid import DisturbancePID


class PIDAllocationTest(unittest.TestCase):
    def test_only_wings_move_even_when_rudders_have_authority(self):
        feedback = SimpleNamespace(foil_deg=[4.] * 4, rudder_deg=3., glide_rudder_deg=-2.,
                                   front_fold_deg=50., rear_fold_deg=50., propeller_rpm=3000.,
                                   front_tank_m=.04, rear_tank_m=.04)
        state = np.zeros(12)
        state[6] = 5.5
        pid = DisturbancePID(dict(env={}, fixed_prop={}, takeoff={}, native_v14={}))
        observed, allocated = [], []

        def plant(x, u, dt, p, *args, **kwargs):
            rudders = u[[3, 9]].copy()
            (allocated if 'evaluation_cache' in kwargs else observed).append(rudders)
            d = np.zeros(12)
            d[8:12] = np.asarray(p['takeoff']['main_foil_total_incidence_deg']) - 4.
            d[9] += u[3]
            d[11] += u[9]
            return d

        bounds = (-20. * np.ones(6), 20. * np.ones(6))
        with patch.object(v14_allocation, 'limits', return_value=bounds), \
             patch.object(v14_allocation, 'state_transition', plant), \
             patch('legacy_control.disturbance_pid.state_transition', plant), \
             patch('legacy_control.disturbance_pid.speed_rpm', return_value=3000.):
            _, wings, rudder, diag = pid.compute(state, feedback, 5.5, .2, .1, .02, 0.)
        np.testing.assert_equal(observed[0], [3., -2.])
        self.assertTrue(allocated)
        np.testing.assert_equal(np.asarray(allocated), 0.)
        self.assertEqual(diag['surface_jacobian'].shape, (4, 4))
        self.assertEqual((diag['main_rudder_deg'], diag['glide_rudder_deg'], rudder), (0., 0., 0.))
        self.assertTrue(diag['solver_success'])
        self.assertGreater(np.linalg.norm(np.asarray(wings) - 4.), 0.)
