#!/usr/bin/env python3
"""Same-input offline timing/equivalence; no real-time scheduling guarantee."""
import importlib.util,sys,tarfile,time,json,types
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14 import v14_native
from control.auv_control import FeedbackControl
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'sim_ws/verification/20261124_compute';OUT.mkdir(parents=True,exist_ok=True)
archive=ROOT/'sim_ws/verification/20261124_recovery/baseline_s4/source_snapshot.tar.gz'
def old_module(name,path):
    module=types.ModuleType(name);module.__package__=name.rpartition('.')[0];sys.modules[name]=module
    with tarfile.open(archive) as t:source=t.extractfile(path).read().decode()
    # The snapshot predates the auv8 -> auv14 package rename. Resolve its
    # controllers and allocation against the same archived implementations.
    source = source.replace('from auv8.v14_allocation import', 'from auv14._baseline_allocation import')
    source = source.replace('from auv8.', 'from auv14.')
    source = source.replace('from .disturbance_pid import', 'from ._baseline_pid import')
    source = source.replace('from .cascade_pd import', 'from ._baseline_pd import')
    exec(compile(source,path,'exec'),module.__dict__)
    return module
old_buoy=old_module('auv14._baseline_buoyancy','ros_ws/src/auv8_model/auv8/buoyancy.py')
old_alloc=old_module('auv14._baseline_allocation','ros_ws/src/auv8_model/auv8/v14_allocation.py')
old_module('control._baseline_pid','ros_ws/src/control/control/disturbance_pid.py')
old_module('control._baseline_pd','ros_ws/src/control/control/cascade_pd.py')
old_control=old_module('control._baseline_feedback','ros_ws/src/control/control/feedback_control.py')
p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));configure(p,True)
p['native_v14'].update(measured_fold_deg=[0.,0.],measured_fold_rates_rad_s=[0.,0.],measured_fold_accelerations_rad_s2=[0.,0.])
rows=[json.loads(l) for l in (ROOT/'sim_ws/verification/20261124_auv_final/02_baseline_auv_waypoints/telemetry.jsonl').open()]
rows=[r for r in rows if r['time']>.5 and (r['ros'].get('guidance') or {}).get('valid')][::8][:100]
current_lookup=v14_native.lookup_buoyancy
all_results={};times={}
for name,klass,lookup in [('baseline',old_control.FeedbackControl,old_buoy.lookup_buoyancy),
                          ('optimized',FeedbackControl,current_lookup)]:
    v14_native.lookup_buoyancy=lookup
    c=klass(p,{'yaw_kp':.8,'yaw_kd':3.});outputs=[];durations=[]
    for r in rows:
        x=np.asarray(r['state'][:12]);f=dict(r['ros']['feedback']);f['glide_rudder_deg']=r['command']['glide_rudder_deg']
        apply_feedback(c.parameters,[r['state'][12]/2]*2,[0.,0.]);c.parameters['native_v14']['air_content_m3']=r['state'][13]
        g=r['ros']['guidance'];start=time.perf_counter()
        rpm,angles,rudder,diag=c.compute(x,SimpleNamespace(**f),g['target_speed_mps'],g['target_down_m'],g['course_rad'],.02)
        durations.append(1000*(time.perf_counter()-start));outputs.append([rpm,*angles,rudder])
    all_results[name]=np.asarray(outputs);times[name]=durations
v14_native.lookup_buoyancy=current_lookup
error=np.max(abs(all_results['optimized']-all_results['baseline']),axis=0)
assert error[0]<.12 and max(error[1:])<1e-6,error
report=dict(scope=__doc__,samples=len(rows),timing_ms={k:dict(median=float(np.median(v)),p95=float(np.percentile(v,95)),maximum=float(max(v)),over_20ms=sum(t>20 for t in v)) for k,v in times.items()},max_output_difference=error.tolist())
(OUT/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
