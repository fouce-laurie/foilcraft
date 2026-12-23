"""Lateral-state feedback for the stowed original V14 configuration.

At 1.5 m/s the original model's [sway, yaw-rate] linearization is
A=[[-.4986,-.6574],[-.7680,.04177]], B=[.000234,-.005410] per rudder degree.
A yaw-acceleration inverse alone loses its feedback derivative on the rudder's
CY plateau. Feed back both measured sway and yaw rate directly, while the main
planes retain roll/pitch allocation. Gains are in degrees/(m/s) and degrees/(rad/s),
scaled inversely with forward water speed. They do not increase actuator limits.
"""
import math
import numpy as np
from auv14.rigid_body import rotation_321, euler_rate_matrix


def lateral_reference(state, course, current_n, rudder_effectiveness=1.):
    x = np.asarray(state, float)
    relative = x[6:9]-rotation_321(*x[3:6]).T@np.asarray(current_n, float)
    rate = float((euler_rate_matrix(*x[3:5])@x[9:12])[2])
    # Course is over ground; the stabilizing sway feedback is through water.
    heading = course-math.atan2(x[7], max(abs(x[6]), .1))
    error = math.remainder(heading-x[5], 2.*math.pi)
    effectiveness=float(np.clip(rudder_effectiveness,.05,1.))
    # Authority depends on water-relative flow. During initial immersion keep
    # the established pitch/heave envelope: a partially wet tail's local
    # derivative alone does not certify a stable sustained turn.
    blockers=[]
    if relative[0] <= .8: blockers.append('等待相对水速超过 0.8 m/s')
    if x[2] <= .65: blockers.append('等待进入 0.65 m 以下的转弯浸深')
    if rudder_effectiveness < .15: blockers.append('等待方向舵有效浸水')
    if abs(x[4]) >= math.radians(5.): blockers.append('等待俯仰恢复至 5° 内')
    if abs(relative[2]) >= .1: blockers.append('等待垂向相对水速恢复至 0.1 m/s 内')
    ready = not blockers
    maximum = effectiveness*math.radians(2.5)*min(1., max(relative[0], 0.)/1.5)
    # A sustained turn builds sway; the slender hull's Munk moment can then
    # exceed the tail's bounded lift. Reduce the reference before that state,
    # instead of waiting for a saturated yaw-acceleration allocation to fail.
    normalized_sway=abs(relative[1])*1.5/max(abs(relative[0]),.3)
    maximum*=float(np.clip((.065-normalized_sway)/.035,.25,1.))
    turn = float(np.clip(.3*error, -maximum, maximum)) if ready else 0.
    scale = 1.5/max(abs(relative[0]), .3)/effectiveness
    rudder = float(np.clip(scale*(243.*(rate-turn)-143.*relative[1]), -20., 20.))
    return rudder, dict(turn_rate_reference_rad_s=turn,
                       turn_rate_limit_rad_s=maximum,
                       rudder_effectiveness=effectiveness,
                       heading_reference_rad=heading,
                       heading_error_rad=error,
                       relative_sway_mps=float(relative[1]),
                       relative_forward_mps=float(relative[0]),
                       turn_status='；'.join(blockers) if blockers else '有舵效，跟踪航迹',
                       turn_reference_enabled=bool(ready))
