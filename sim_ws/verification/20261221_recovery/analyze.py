"""Summarize actual web observations, retaining ROS stamps and plant time separately."""
import csv, json, gzip, math, sys
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
def report(name):
 folder=next((D/name).glob('[0-9][0-9]_*'),None)
 if name=='cg_fold02':
  src=D.parent/'20261220_v15_coast'
  stream=gzip.open(src/'cg_fold.jsonl.gz','rt');result=src/'cg_fold_result.json'
 else:
  stream=open(folder/'telemetry.jsonl');result=folder/'result.json'
 if not result.exists() and (D/name/'interruption.json').is_file():
  result=D/name/'interruption.json'
 rows=[]
 with stream:
  for r in map(json.loads,stream):
   x=r['state'];ros=r['ros'];c=r['command'];b=r['bridge'];a=b.get('last_applied') or {};tim=b.get('applied_timing') or {}
   f=ros.get('feedback') or {};g=ros.get('guidance') or {};m=ros.get('mission') or {};t=ros.get('controller_telemetry') or {};z=t.get('diagnostics') or {}
   q=dict(s=r['time'],wall_s=r.get('wall_elapsed_s'),mode=(ros.get('mode') or {}).get('state'),task=m.get('phase'),index=m.get('current_index'),count=m.get('total_waypoints'),
    north=x[0],east=x[1],depth=x[2],roll=math.degrees(x[3]),pitch=math.degrees(x[4]),yaw=math.degrees(x[5]),u=x[6],v=x[7],w=x[8],r=x[11],water_L=x[12]*1000,
    fb_stamp=f.get('stamp'),fb_valid=f.get('valid'),fresh=f.get('command_fresh'),fb_front=f.get('front_fold_deg'),fb_rear=f.get('rear_fold_deg'),fb_rpm=f.get('propeller_rpm'),fb_fixed=f.get('fixed_propeller_rpm'),fb_rudder=f.get('rudder_deg'),
    los_stamp=g.get('stamp'),valid=g.get('valid'),speed_ref=g.get('target_speed_mps'),depth_ref=g.get('target_down_m'),course_ref=g.get('course_rad'),xte=g.get('cross_track_error_m'),
    ctrl_stamp=t.get('stamp'),cycle_ms=t.get('cycle_ms'),overrun=t.get('overrun'),recovery=z.get('flow_recovery_active'),effective_speed=z.get('effective_target_speed_mps'),rudder_gain=z.get('rudder_effectiveness'),damping=z.get('coast_damping'),inverse_rpm=z.get('inverse_rpm'),trim_rad=z.get('depth_trim_rad'),turn=z.get('turn_reference_enabled'),
    cmd_age_s=tim.get('source_age_s'),cmd_stamp=tim.get('source_stamp_s'),cmd_model_s=tim.get('model_time_s'),safety=str(ros.get('safety_event') or ''),ballast=ros.get('ballast_control_status'))
   for prefix,v in [('request_',a),('plant_',c)]:
    for k in ('fold_front_deg','fold_rear_deg','folding_prop_rpm','fixed_prop_rpm','rudder_deg','glide_rudder_deg','pump_front','pump_rear','pump_front_enable','pump_rear_enable'):
     q[prefix+k]=v.get(k)
    for j in range(4):q[prefix+'flap'+str(j)]=(v.get('main_flap_deg') or [None]*4)[j]
   rows.append(q)
 def first(pred):return next((r['s'] for r in rows if pred(r)),None)
 s5=first(lambda r:r['mode']=='S5')
 if not s5:return
 s2=first(lambda r:r['s']>s5 and r['mode']=='S2')
 for q in rows:q.update(from_s5=q['s']-s5,from_s2=q['s']-s2 if s2 else None)
 with open(D/(name+'.csv'),'w') as out:
  w=csv.DictWriter(out,rows[0]);w.writeheader();w.writerows(rows)
 hold=[r for r in rows if s2 and r['s']>=s2]
 route=[r for r in rows if r['mode']=='S4' and r['task']=='T4' and r['valid']]
 def peak(seq,k):return max((abs(r[k]) for r in seq if r[k]!=None),default=None)
 def p99(k):
  a=[r[k] for r in rows if r[k]!=None];return float(np.percentile(a,99)) if a else None
 end=rows[-1];b=json.loads(result.read_text())
 def delta(seq,k):return max((abs(i[k]-j[k]) for i,j in zip(seq,seq[1:]) if None not in (i[k],j[k])),default=None)
 m=dict(outcome=b['outcome'],s4=first(lambda r:r['mode']=='S4'),s5=s5,fold=first(lambda r:r['s']>=s5 and r['fb_front']!=None and r['fb_front']<49.5),s2=s2,s6=first(lambda r:r['mode']=='S6'),end=end['s'],last=[end[k] for k in ('mode','task','index','count')],xte=peak(route,'xte'),roll=peak(rows,'roll'),pitch=peak(rows,'pitch'),p99_ms=p99('cycle_ms'),age99_s=p99('cmd_age_s'),gap=max(np.diff([q['s'] for q in rows])),rtf=(end['s']-rows[0]['s'])/(end['wall_s']-rows[0]['wall_s']))
 if hold:
  trans=[r for r in rows if -1<=r['from_s2']<=10]
  m.update(held_to_end=all((r['mode'],r['task'],r['index'],r['count'])==('S2','T6',2,2) for r in hold),window=end['s']-s2,entry={k:hold[0][k] for k in ('depth','u','v','r','water_L','fb_front','fb_rear')},distance=sum(math.hypot(i['north']-j['north'],i['east']-j['east']) for i,j in zip(rows,rows[1:]) if s5<=i['s']<s2),rpm_step=delta(trans,'plant_fixed_prop_rpm'),rudder_step=delta(trans,'plant_rudder_deg'),roll_after=peak(hold,'roll'),pitch_after=peak(hold,'pitch'),final_depth=end['depth'],final_u=end['u'],turn_samples=sum(bool(r['turn']) for r in hold),max_sway=peak(hold,'v'),max_rate=peak(hold,'r'),depth_error_last5=peak([dict(err=r['depth']-r['depth_ref']) for r in hold if r['s']>=end['s']-5 and r['valid']],'err'))
 (D/(name+'.json')).write_text(json.dumps(m,indent=2,ensure_ascii=False));print(name,m)
for name in sys.argv[1:]:report(name)
