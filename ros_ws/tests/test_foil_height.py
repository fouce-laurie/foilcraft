import numpy as np

from auv14.parameters import default_parameters
from control.state_processing import foil_depths, foil_height_reference


def test_full_deployment_reference_places_both_foils_at_target_immersion():
    parameters = default_parameters()
    fold_deg = float(np.rad2deg(parameters['fold']['delta_max']))
    target_down, target_pitch = foil_height_reference(
        fold_deg, fold_deg, parameters, 0.2)
    state = np.zeros(12)
    state[2] = target_down
    state[4] = target_pitch
    np.testing.assert_allclose(
        foil_depths(state, fold_deg, fold_deg, parameters), [0.2, 0.2], atol=1e-10)
