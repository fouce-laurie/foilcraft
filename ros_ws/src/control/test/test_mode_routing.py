"""Check mode boundaries without ROS transport."""
from unittest.mock import Mock

import numpy as np
import pytest

from control.auv_control import FeedbackControl
from control.foil_control import CascadePD
from control import control_allocation
from auv14 import v14_allocation


def test_model_compatibility_uses_same_solver():
    for name in ('allocate', 'attached_flow_limits', 'limits', 'speed_rpm'):
        assert getattr(v14_allocation, name) is getattr(control_allocation, name)


def test_s4_uses_cruise_controller_and_keeps_transition_observer_separate():
    controller = FeedbackControl({'native_v14': dict(control_phase='S4', foil_feedback_mode='cascade_pd')})
    assert isinstance(controller.cascade_pd, CascadePD)
    assert controller.transition_load is not controller.cascade_pd
    assert not hasattr(controller, 'cascade')
    controller.cascade_pd.compute = Mock(return_value=(3000., [4.]*4, 1., {'controller': 'cascade_pd'}))
    controller.compute(np.zeros(12), Mock(foil_deg=[4.]*4), 5.5, -.7, 0., .02, glide=True)
    controller.cascade_pd.compute.assert_called_once()
    assert controller.last_diagnostics['controller'] == 'cascade_pd'


@pytest.mark.parametrize('phase', ['S3', 'S5'])
def test_deployed_transition_does_not_run_s4_cruise(phase):
    controller = FeedbackControl({'native_v14': dict(control_phase=phase, foil_feedback_mode='cascade_pd')})
    controller.cascade_pd.compute = Mock(side_effect=AssertionError('unexpected S4 path'))
    # Stop at the first model evaluation in the shared inverse controller.
    controller.dynamics = Mock(side_effect=StopIteration)
    from auv14.parameters import default_parameters
    controller.parameters.update(default_parameters())
    controller.parameters['native_v14'] = dict(control_phase=phase, foil_feedback_mode='cascade_pd')
    feedback = Mock(front_fold_deg=50., rear_fold_deg=50., front_tank_m=.04, rear_tank_m=.04,
                    foil_deg=[4.]*4, propeller_rpm=3000., fixed_propeller_rpm=3000.,
                    rudder_deg=0., glide_rudder_deg=0., glide_deploy=1.)
    with pytest.raises(StopIteration):
        controller.compute(np.zeros(12), feedback, 5., -.5, 0., .02, glide=True)
    controller.cascade_pd.compute.assert_not_called()
