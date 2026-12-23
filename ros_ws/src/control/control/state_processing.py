"""公共状态计算与只读遥测。海流有效性、水翼浸深和诊断快照。"""
import math
import numpy as np
from auv14.geometry import geometry_state
from auv14.rigid_body import rotation_321


class CurrentFeedback:
    def __init__(self, timeout=.5):
        self.timeout = float(timeout)
        self.sample = None

    def update(self, stamp, frame, vector, now):
        self.sample = None
        a = np.asarray(vector, float)
        if (frame != 'map_ned' or a.shape != (3,) or not np.isfinite(a).all()
                or not math.isfinite(stamp) or stamp <= 0.
                or not -.05 <= now-stamp <= self.timeout or np.linalg.norm(a)>3.):
            return False
        self.sample = (float(stamp), a.copy())
        return True

    def value(self, now, underwater, enabled_mode):
        if not underwater or not enabled_mode:
            return np.zeros(3), False
        if self.sample is None or not -.05 <= now-self.sample[0] <= self.timeout:
            self.sample = None
            return np.zeros(3), False
        return self.sample[1].copy(), True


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


def finite_json(value):
    if isinstance(value,dict):return {k:finite_json(v) for k,v in value.items()}
    if isinstance(value,(list,tuple,np.ndarray)):return [finite_json(v) for v in value]
    if isinstance(value,np.generic):value=value.item()
    if isinstance(value,float) and not math.isfinite(value):return None
    return value


def controller_snapshot(controller,stamp,mode,duration,rate):
    diag=getattr(controller,'last_diagnostics',None)
    cfg=controller.parameters.get('native_v14',{})
    report=dict(stamp=stamp,mode=mode,active=diag is not None,
                cycle_ms=1000*duration,budget_ms=1000/rate,
                overrun=duration>1/rate,diagnostics=diag,
                current_n_mps=controller.parameters['env']['current_n'],
                current_valid=diag is not None and bool(cfg.get('dvl_current_valid',False)) and mode in ('S2','S3','S5'),
                current_source='DVL / map_ned',
                acceleration_channels=['heave_mps2','roll_radps2','pitch_radps2','yaw_radps2'])
    if diag is not None:
        angles=np.asarray(diag['target_surfaces_deg'])
        # Total wing incidence includes the 4 deg installation offset.
        report['surface_limit_count']=int(np.sum(np.abs(angles-4.)>=19.9))
        report['rudder_limit_count']=sum(abs(diag.get(k,0.))>=19.9 for k in ('main_rudder_deg','glide_rudder_deg'))
    return finite_json(report)
