"""Read-only controller telemetry; estimates are never labelled as measured loads."""
import math
import numpy as np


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
