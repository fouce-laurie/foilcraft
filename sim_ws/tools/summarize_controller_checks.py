#!/usr/bin/env python3
"""Summarize measured controller checks; explicit criteria and excluded probes."""
from pathlib import Path
import json,math,re,os,sys
import numpy as np
os.environ.setdefault('MPLCONFIGDIR','/tmp/foilcraft-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']=['Noto Sans CJK JP','DejaVu Sans'];plt.rcParams['axes.unicode_minus']=False
ROOT=Path(__file__).resolve().parents[2];OUT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'sim_ws/verification/20261115_controller_checks'
NAMES=['baseline_takeoff','baseline_auv_waypoints','disturbed_takeoff','disturbed_foil_straight','foil_los_waypoints','disturbed_foil_waypoints']
TITLES=['基准起滑','AUV 基准航点','有扰动起滑','水翼有扰动直线（S4 初态）','水翼 LOS 航点（S4 初态）','水翼有扰动航点（S4 初态）']
def wrap(x):return math.atan2(math.sin(x),math.cos(x))
def foil_ok(r):
 d=r['ros'].get('foil_depth');g=r['ros'].get('guidance');x=r['state']
 return bool((r['ros'].get('mode') or {}).get('state')=='S4' and d and g and g['valid'] and abs(x[6]-10)<=1 and abs(x[3])<=math.radians(5) and abs(x[4]-.0100561)<=math.radians(5)
  and max(abs(d['front_m']-.2),abs(d['rear_m']-.2))<=.1 and abs(g['cross_track_error_m'])<=3
  and abs(wrap(x[5]+math.atan2(x[7],max(abs(x[6]),.1))-g['course_rad']))<=math.radians(5)
  and max(map(abs,x[9:12]))<=.1)
def held(rows,predicate,start,seconds=5):
 since=None;previous=None
 for r in rows:
  if r['time']<start:continue
  if previous is not None and r['time']-previous>.65:since=None
  previous=r['time']
  if predicate(r):
   if since is None:since=r['time']
   if r['time']-since>=seconds:return since-start
  else:since=None
 return None
summaries=[];datasets=[];missing=[]
for case,name in enumerate(NAMES,1):
 folder=OUT/f'{case:02}_{name}'
 if not (folder/'result.json').exists():
  missing.append(case);datasets.append((folder,[],None));continue
 result=json.loads((folder/'result.json').read_text());rows=[json.loads(l) for l in (folder/'telemetry.jsonl').read_text().splitlines()] if (folder/'telemetry.jsonl').exists() else [];datasets.append((folder,rows,result))
 if not rows:
  summaries.append({'case':case,'title':TITLES[case-1],'passed':False,'outcome':result['outcome'],'error':result.get('error'),'samples':0});continue
 event=result['events'][0] if result['events'] else None;last=rows[-1];x=last['state'];r=last['ros'];g=r.get('guidance') or {};d=r.get('foil_depth') or {}
 stages=[int(m.group(1)) for row in rows for m in [re.search(r'takeoff stage (\d)',row['ros'].get('control_status') or '')] if m]
 guard=None
 if result['outcome']=='test_guard':guard='roll' if abs(x[3])>math.radians(25) else 'pitch' if abs(x[4])>math.radians(25) else 'depth'
 timedout=[row for row in rows if '转换超时' in (row['ros'].get('mode') or {}).get('detail','')]
 continuation=[row for row in timedout if (row['ros'].get('control_status') or '').startswith('takeoff stage') and abs(row['command']['folding_prop_rpm'])>0]
 before=[row for row in rows if event and event['time']-5<=row['time']<event['time']]
 summary={'case':case,'title':TITLES[case-1],'scope':'isolated_S4_initial_condition' if case>=4 else 'full_mission_chain','passed':False,
  'outcome':result['outcome'],'time_s':last['time'],'test_guard_channel':guard,'max_roll_deg':result['max_abs_roll_deg'],'max_pitch_deg':result['max_abs_pitch_deg'],
  'max_cross_track_m':max(abs((row['ros'].get('guidance') or {}).get('cross_track_error_m',0)) for row in rows),'final_cross_track_m':g.get('cross_track_error_m'),
  'final_depth_m':x[2],'final_speed_mps':x[6],'final_foil_depths_m':[d.get('front_m'),d.get('rear_m')],'max_takeoff_stage':max(stages,default=None),
  'visited_modes':list(dict.fromkeys((row['ros'].get('mode') or {}).get('state') for row in rows)),
  'mission':r.get('mission'),'impulse_time_s':event['time'] if event else None,
  'pre_impulse_foil_band_satisfied':bool(before and event['time']-before[0]['time']>=4.5 and all(foil_ok(row) for row in before)) if event and case>=4 else None,
  'foil_band_5s_recovery_s':held(rows,foil_ok,event['time']) if event and case>=4 else None,
  'sway_under_0_1_for_3s_recovery_s':held(rows,lambda row:abs(row['state'][7])<.1,event['time'],3) if event else None,
  'navigation_invalid_samples':sum(not bool((row['ros'].get('quality') or {}).get('valid')) for row in rows),
  'command_rejections':last['bridge']['commands_rejected'],'model_error':last['error'],'timeout_first_s':timedout[0]['time'] if timedout else None,'continued_takeoff_after_timeout':bool(continuation)}
 settled=held(rows,foil_ok,rows[0]['time']) is not None
 mission=r.get('mission') or {};done=mission.get('phase')=='T6'
 summary['waypoints_reported_complete']=done
 summary['final_mode']=(r.get('mode') or {}).get('state')
 summary['auv_finish_confirmed']=bool(done and summary['final_mode']=='S2')
 summary['fixture_can_validate_natural_transitions']=case<4
 s5_rows=[row for row in rows if (row['ros'].get('mode') or {}).get('state')=='S5']
 summary['s5_max_depth_m']=max((row['state'][2] for row in s5_rows),default=None)
 summary['s5_depth_guard_satisfied']=not s5_rows or summary['s5_max_depth_m']<=2.
 summary['full_foil_band_first_hold_delay_s']=held(rows,foil_ok,rows[0]['time'])
 summary['main_flap_limit_sample_fraction']=sum(any(abs(v)>=19.99 for v in row['command']['main_flap_deg']) for row in rows)/len(rows)
 summary['telemetry_max_gap_s']=max((b['time']-a['time'] for a,b in zip(rows,rows[1:])),default=0.)
 summary['foil_band_samples']=sum(foil_ok(row) for row in rows)
 summary['mission_finished_but_still_S4']=bool(done and summary['final_mode']=='S4')
 if event:
  summary['impulse_clock_preserved']=event.get('clock_preserved',False)
  summary['recovery_hold_confirmation_delay_s']=(summary['foil_band_5s_recovery_s']+5 if summary['foil_band_5s_recovery_s'] is not None else None)
  summary['post_impulse_observation_s']=last['time']-event['time']
  post=[row for row in rows if row['time']>=event['time']]
  summary['post_impulse_peaks']={'roll_deg':max(abs(math.degrees(row['state'][3])) for row in post),'pitch_deg':max(abs(math.degrees(row['state'][4])) for row in post),'sway_mps':max(abs(row['state'][7]) for row in post)}
  if before:
   pre=before[-1];pd=pre['ros'].get('foil_depth') or {};pg=pre['ros'].get('guidance') or {}
   summary['pre_impulse_last']={'time_s':pre['time'],'speed_mps':pre['state'][6], 'roll_deg':math.degrees(pre['state'][3]),'pitch_deg':math.degrees(pre['state'][4]),'foil_depths_m':[pd.get('front_m'),pd.get('rear_m')],'cross_track_m':pg.get('cross_track_error_m')}
 if case in (1,3):summary['passed']=(summary['auv_finish_confirmed'] and summary['s5_depth_guard_satisfied'] and 'S4' in summary['visited_modes'] and settled and (case==1 or (event is not None and held(rows,foil_ok,event['time']) is not None)) and result['outcome'] not in ('test_guard','model_error','ros_emergency','harness_error','controller_crash','wall_timeout','reentry_depth_guard'))
 elif case==2:
  active=[row for row in rows if row['time']>=5]
  rmse=math.sqrt(sum((row['state'][2]-1.)**2 for row in active)/max(len(active),1));summary['depth_rmse_after_5s_m']=rmse
  summary['passed']=bool(done and rmse<=.2 and summary['max_cross_track_m']<=3 and not guard)
 elif case==4:summary['passed']=bool(summary['pre_impulse_foil_band_satisfied'] and summary['foil_band_5s_recovery_s'] is not None and not guard)
 elif case==5:summary['passed']=bool(done and settled and summary['max_cross_track_m']<=3 and not guard)
 elif case==6:summary['passed']=bool(done and summary['pre_impulse_foil_band_satisfied'] and summary['foil_band_5s_recovery_s'] is not None and summary['max_cross_track_m']<=3 and not guard)
 if case>=4:
  summary['terminal_foil_geometry_satisfied']=bool(d and max(abs(d['front_m']-.2),abs(d['rear_m']-.2))<=.1 and abs(x[6]-10.)<=1.)
  summary['passed']=bool(summary['passed'] and summary['terminal_foil_geometry_satisfied'])
 if result['outcome'] in ('controller_crash','harness_error','model_error','ros_emergency','wall_timeout'):summary['passed']=False
 summaries.append(summary)
(OUT/'summary.json').write_text(json.dumps({'criteria':{'foil_speed_error_mps':1,'foil_immersion_error_m':.1,'roll_pitch_error_deg':5,'cross_track_m':3,'course_error_deg':5,'angular_rate_rad_s':.1,'continuous_hold_s':5,'terminal_foil_immersion_and_speed_required':True,'auv_depth_error_m':.2,'test_guard_roll_pitch_deg':25,'test_guard_depth_m':[-2.5,8],'s5_maximum_depth_m':2.},'results':summaries,'missing_cases':missing},ensure_ascii=False,indent=2))
fig,axes=plt.subplots(3,2,figsize=(15,12),constrained_layout=True)
for ax,(folder,rows,result),title in zip(axes.flat,datasets,TITLES):
 if not rows:ax.set_title(title+'：无有效观测');ax.axis('off');continue
 t=[r['time'] for r in rows];ax.plot(t,[math.degrees(r['state'][3]) for r in rows],label='横滚 φ',color='#bd4d54');ax.plot(t,[math.degrees(r['state'][4]) for r in rows],label='俯仰 θ',color='#d4a347');ax.set_title(title);ax.set_xlabel('仿真时间 / s');ax.set_ylabel('角度 / °');ax.grid(alpha=.2);ax.axhline(25,color='gray',linestyle=':',linewidth=.8);ax.axhline(-25,color='gray',linestyle=':',linewidth=.8)
 for event in result['events']:ax.axvline(event['time'],color='#6d63b7',linestyle='--',label='瞬时扰动')
 ax2=ax.twinx();ax2.plot(t,[r['state'][2] for r in rows],color='#258c97',label='深度 Down');ax2.set_ylabel('深度 / m');ax.legend(loc='upper left',fontsize=8);ax2.legend(loc='upper right',fontsize=8)
fig.savefig(OUT/'attitude_depth.png',dpi=150);plt.close(fig)
fig,axes=plt.subplots(3,2,figsize=(14,12),constrained_layout=True)
for ax,(folder,rows,result),title in zip(axes.flat,datasets,TITLES):
 if not rows:ax.set_title(title+'：无有效观测');ax.axis('off');continue
 ax.plot([r['state'][1] for r in rows],[r['state'][0] for r in rows],color='#258c97',label='实际航迹')
 mission=json.loads((folder/'mission.json').read_text());wp=mission['waypoints'];ax.plot([0]+[p['east_m'] for p in wp],[0]+[p['north_m'] for p in wp],'o--',color='#cda44f',label='任务航点')
 for e in result['events']:ax.scatter(e['before'][1],e['before'][0],color='#6d63b7',s=45,marker='x',label='扰动位置')
 ax.set_title(title);ax.set_xlabel('East / m');ax.set_ylabel('North / m');ax.grid(alpha=.2);ax.axis('equal');ax.legend(fontsize=8)
fig.savefig(OUT/'tracks.png',dpi=150);plt.close(fig)
fig,axes=plt.subplots(3,1,figsize=(12,10),sharex=True,constrained_layout=True)
for case in (1,3):
 _,rows,result=datasets[case-1]
 if not rows:continue
 t=[r['time'] for r in rows];label=TITLES[case-1]
 axes[0].plot(t,[r['state'][6] for r in rows],label=label);axes[1].plot(t,[r['command']['fold_front_deg'] for r in rows],label=label)
 depths=[r['ros'].get('foil_depth') or {} for r in rows];axes[2].plot(t,[d.get('front_m',float('nan')) for d in depths],label=label+' 前翼');axes[2].plot(t,[d.get('rear_m',float('nan')) for d in depths],linestyle='--',label=label+' 后翼')
axes[0].axhline(10,color='gray',ls=':');axes[2].axhline(.2,color='gray',ls=':',label='目标翼深 0.2 m')
for ax,y in zip(axes,['纵向速度 / (m/s)','前翼展开角 / °','翼中心浸深 / m']):ax.set_ylabel(y);ax.grid(alpha=.2);ax.legend()
axes[-1].set_xlabel('仿真时间 / s');fig.savefig(OUT/'takeoff_detail.png',dpi=150);plt.close(fig)
print(json.dumps(summaries,ensure_ascii=False,indent=2))
