#!/usr/bin/env python3
"""Audit selected physical ROS cases, source identity and actuator/sensor scope."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();root=Path(__file__).resolve().parents[2];out=a.directory
core=['ros_ws/src/control/control/foil_control.py','ros_ws/src/control/control/recovery_control.py','ros_ws/src/control/control/auv_control.py','ros_ws/src/control/control/takeoff_control.py','ros_ws/src/control/control/ballast_control.py','ros_ws/src/control/control/state_processing.py','ros_ws/src/control/control/motion_controller.py','ros_ws/src/control/control/control_allocation.py','sim_ws/src/v14_native_bridge/v14_native_bridge/runtime.py','sim_ws/src/v14_native_bridge/config/native_ros.yaml','sim_ws/tools/v14_ros_command.m','sim_ws/native/auv_model_v14/stonefish_v14/matlab/v14_ros_command.m']
manifest=json.load((out/'source_manifest.json').open());changed=[f for f in core if manifest.get(f)!=hashlib.sha256((root/f).read_bytes()).hexdigest()];cases=[]
for folder in sorted(out.glob('[0-9][0-9]_*')):
 if not (folder/'result.json').exists():continue
 rows=[json.loads(l) for l in (folder/'telemetry.jsonl').open()];result=json.load((folder/'result.json').open());case={'case':result['case'],'outcome':result['outcome'],'samples':len(rows)}
 peaks=np.zeros(6)
 for first,second in zip(rows,rows[1:]):
  dt=second['time']-first['time']
  if dt<=1e-9:continue
  def angles(r):return np.r_[r['command']['main_flap_deg'],r['command']['rudder_deg'],r['command']['glide_rudder_deg']]
  peaks=np.maximum(peaks,np.abs(angles(second)-angles(first))/dt)
 case['observed_surface_rate_max_deg_s']=peaks.tolist();case['surface_rate_within_90']=bool(max(peaks)<=90.00001)
 foil=[r for r in rows if (r['ros'].get('mode') or {}).get('state')=='S4']
 case['foil_velocity_sources']=sorted({(r['ros'].get('quality') or {}).get('velocity_source','missing') for r in foil})
 if foil:case['dvl_current_samples_during_foil']=foil[-1]['bridge'].get('dvl_current_samples',0)-foil[0]['bridge'].get('dvl_current_samples',0)
 trace=folder/'allocation_trace.jsonl';records=[json.loads(l) for l in trace.open()] if trace.exists() else []
 case['foil_current_input_used_records']=sum(bool(r.get('current_input_used')) for r in records if r.get('mode')=='S4')
 case['controllers']=sorted({r.get('controller','model_inverse') for r in records})
 case['dvl_valid_auv_trace_records']=sum(r.get('mode')=='S2' and r.get('dvl_current_valid',False) for r in records)
 case['dvl_valid_auv_trace_fraction']=(sum(r.get('mode')=='S2' and r.get('dvl_current_valid',False) for r in records)/max(1,sum(r.get('mode')=='S2' for r in records)))
 case['navigation_invalid_samples']=sum(not bool((r['ros'].get('quality') or {}).get('valid')) for r in rows)
 cases.append(case)
report={'core_source_matches_current':not changed,'changed_core_files':changed,'scope':'Finite simulation cases; S4 fixtures cannot establish natural transitions','cases':cases}
(out/'validation_audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
