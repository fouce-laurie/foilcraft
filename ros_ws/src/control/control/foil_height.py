"""Water-relative foil references derived from the V8 linkage geometry."""
import math
import numpy as np
from auv14.geometry import geometry_state
from auv14.rigid_body import rotation_321


def foil_depths(state, front_fold_deg, rear_fold_deg, parameters):
    geom = geometry_state(math.radians(front_fold_deg), math.radians(rear_fold_deg), parameters)
    rotation = rotation_321(*state[3:6])
    waterline = parameters['surface']['waterline_depth']
    return np.array([state[2] + (rotation @ geom[key])[2] - waterline
                     for key in ('r_fw', 'r_rw')])


def foil_height_reference(front_fold_deg, rear_fold_deg, parameters, immersion):
    """Return body down/pitch targets that place both wing centres at immersion."""
    geom = geometry_state(math.radians(front_fold_deg), math.radians(rear_fold_deg), parameters)
    front, rear = geom['r_fw'], geom['r_rw']
    delta = front - rear
    if abs(delta[0]) < 1e-6:
        raise ValueError('Front and rear foil references have no longitudinal separation')
    pitch = math.atan2(delta[2], delta[0])
    midpoint = (front + rear) / 2.
    body_down = parameters['surface']['waterline_depth'] + immersion - (rotation_321(0., pitch, 0.) @ midpoint)[2]
    return float(body_down), float(pitch)
