#!/usr/bin/env python3
"""Save measured trajectories, verify mixed-mode arrivals and index a live video."""
import argparse,csv,hashlib,json,math,os,subprocess
from pathlib import Path
import numpy as np
os.environ.setdefault('MPLCONFIGDIR','/tmp/foilcraft-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();out=a.directory.resolve();root=Path(__file__).resolve().parents[2]
r=[json.loads(s) for s in (out/'telemetry.jsonl').read_text().splitlines()];result=json.loads((out/'result.json').read_text());mission=json.loads((out/'mission.json').read_text());events=json.loads((out/'events.json').read_text());t=np.array([s['time'] for s in r]);x=np.array([s['state'] for s in r]);m=np.array([(s['ros'].get('mode') or {}).get('state','') for s in r]);phase=np.array([(s['ros'].get('mission') or {}).get('phase','') for s in r]);index=np.array([(s['ros'].get('mission') or {}).get('current_index',-1) for s in r]);colors={'S2':'#286fa5','S3':'#bd8a2f','S4':'#149a86','S5':'#9a628c'}
arrivals=[]
for k,wp in enumerate(mission['waypoints']):
 advanced=np.flatnonzero(index>k);approach=np.flatnonzero(index==k);end=int(advanced[0]) if len(advanced) else None
 active=[j for j in approach if m[j]==('S2' if wp['required_mode']=='AUV' else 'S4')]
 if end is not None:active.append(end)
 distances=[float(np.hypot(x[j,0]-wp['north_m'],x[j,1]-wp['east_m'])) for j in active]
 arrivals.append({'waypoint':k+1,**wp,'arrived':end is not None,'time_s':float(t[end]) if end is not None else None,'video_elapsed_s':r[end]['video_elapsed_s'] if end is not None else None,'minimum_measured_horizontal_distance_m':min(distances) if distances else None})
quality_invalid=sum(not bool((s['ros'].get('quality') or {}).get('valid')) for s in r);final=r[-1];folds=[(final['ros'].get('feedback') or {}).get(k,float('inf')) for k in ('front_fold_deg','rear_fold_deg')];states=[]
for mode in m:
 if not states or states[-1]!=mode:states.append(str(mode))
metrics={}
for label,mask in [('auv',phase=='T2'),('foil',phase=='T4')]:
 selected=[s for s,q in zip(r,mask) if q and (s['ros'].get('guidance') or {}).get('valid')]
 metrics[label+'_max_cross_track_m']=max((abs(s['ros']['guidance']['cross_track_error_m']) for s in selected),default=None)
 if label=='auv':metrics['auv_depth_rmse_m']=float(np.sqrt(np.mean([(s['state'][2]-s['ros']['guidance']['target_down_m'])**2 for s in selected]))) if selected else None
s5=x[m=='S5'];initial=json.loads((out/'initial_session.json').read_text());final_session=json.loads((out/'final_session.json').read_text()) if (out/'final_session.json').exists() else None
manifest=json.loads((out/'source_manifest.json').read_text());changed=[f for f,h in manifest.items() if hashlib.sha256((root/f).read_bytes()).hexdigest()!=h]
current=initial['parameters']['env']['current_n'];current_final=final_session['parameters']['env']['current_n'] if final_session else None
summary={'scope':'Original V14 + ROS, actual mixed AUV/FOIL mission, zero current and live two-window screen capture','outcome':result['outcome'],'all_five_waypoints_reached':all(s['arrived'] for s in arrivals),'arrivals':arrivals,'mode_sequence':states,'mission_finish_time_s':next((s['time'] for s in r if s['ros']['mission']['current_index']==5 and s['ros']['mission']['phase']=='T6' and s['ros']['mode']['state']=='S2'),None),'observed_until_s':float(t[-1]),'final_measured_folds_deg':folds,'s5_max_depth_m':float(max(s5[:,2])) if len(s5) else None,'navigation_invalid_samples':quality_invalid,'initial_current_n_mps':current,'final_current_n_mps':current_final,'current_schedule':result['current_schedule'],'source_manifest_matches_current':not changed,'changed_source_files':changed,**metrics}
summary.update(max_abs_roll_deg=float(np.max(np.abs(np.degrees(x[:,3])))),max_abs_pitch_deg=float(np.max(np.abs(np.degrees(x[:,4])))),telemetry_samples=len(r))
trace=[json.loads(line) for line in (out/'allocation_trace.jsonl').read_text().splitlines()]
foil_trace=[s for s in trace if s.get('mode')=='S4']
summary['s4_control_samples']=len(foil_trace)
summary['s4_integral_disabled']=bool(foil_trace) and all(s.get('integral_enabled') is False for s in foil_trace)
summary['s4_dvl_current_input_unused']=bool(foil_trace) and all(s.get('current_input_used') is False for s in foil_trace)
summary['s4_observer_enabled']=bool(foil_trace) and all(s.get('disturbance_observer_enabled') is True for s in foil_trace)
rates=[]
for before,after in zip(foil_trace,foil_trace[1:]):
 dt=after['navigation_stamp_s']-before['navigation_stamp_s']
 if dt>0:rates.append(float(np.max(np.abs(np.array(after['actual_surfaces'])-before['actual_surfaces']))/dt))
summary['s4_max_sampled_surface_rate_deg_s']=max(rates,default=None)
summary['passed']=bool(result['outcome']=='mission_finished' and summary['all_five_waypoints_reached'] and states==['S2','S3','S4','S5','S2'] and max(folds)<1 and summary['s5_max_depth_m']<2 and current==[0.,0.,0.] and current_final==current and not changed and summary['auv_max_cross_track_m']<=3 and summary['foil_max_cross_track_m']<=3)
(out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
with (out/'navigation_trajectory.csv').open('w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['time_s','video_elapsed_s','mode','mission_phase','waypoint_index_zero_based','north_m','east_m','down_m','true_north_m','true_east_m','true_down_m','cross_track_m'])
 for s in r:
  pos=s['ros'].get('position') or {};g=s['ros'].get('guidance') or {};task=s['ros'].get('mission') or {}
  writer.writerow([s['time'],s['video_elapsed_s'],s['ros']['mode']['state'],task.get('phase'),task.get('current_index'),pos.get('north_m'),pos.get('east_m'),pos.get('down_m'),*s['state'][:3],g.get('cross_track_error_m') if g.get('valid') else ''])
fig,ax=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
tracking=np.isin(m,['S2','S3','S4']) & (index<5)
for mode in ('S2','S3','S4'):
 q=(m==mode)&tracking;ax[0,0].plot(x[q,1],x[q,0],c=colors[mode],label=mode)
route=np.array([[0,0],*[[w['north_m'],w['east_m']] for w in mission['waypoints']]])
ax[0,0].plot(route[:,1],route[:,0],'k--',lw=1,label='Planned')
for k,w in enumerate(mission['waypoints']):
 c=colors['S2' if w['required_mode']=='AUV' else 'S4'];ax[0,0].scatter(w['east_m'],w['north_m'],c=c,s=25);ax[0,0].annotate(f'W{k+1}',(w['east_m'],w['north_m']),xytext=(6,4),textcoords='offset points')
ax[0,0].set(xlabel='East (m)',ylabel='North (m)',title='Five-waypoint mission (before recovery)');ax[0,0].set_aspect('equal',adjustable='datalim');ax[0,0].legend(fontsize=8)
q=(phase=='T2');ax[0,1].plot(x[q,1],x[q,0],c=colors['S2'],label='Measured AUV');ax[0,1].plot(route[:3,1],route[:3,0],'k--',lw=1,label='AUV route')
for k,w in enumerate(mission['waypoints'][:2]):ax[0,1].scatter(w['east_m'],w['north_m']);ax[0,1].annotate(f'W{k+1}',(w['east_m'],w['north_m']),xytext=(6,4),textcoords='offset points')
ax[0,1].set(xlabel='East (m)',ylabel='North (m)',title='Two AUV waypoints');ax[0,1].set_aspect('equal',adjustable='datalim');ax[0,1].legend(fontsize=8)
ax[1,0].plot(t,x[:,2],label='Hull down (m)',c='#285d8e');ax[1,0].axhline(2,c='#b75050',ls='--',label='S5 depth guard');ax[1,0].set(xlabel='Simulation time (s)',ylabel='Down (m)',title='Measured depth');ax[1,0].legend(fontsize=8)
fold=np.array([.5*sum(s['ros']['feedback'][key] for key in ('front_fold_deg','rear_fold_deg')) for s in r]);cap=initial['parameters']['flood']['capacity_m3'];ax[1,1].plot(t,fold*2,label='Measured wing deployment (%)');ax[1,1].plot(t,x[:,12]/cap*100,label='Flood water (%)');ax[1,1].set(xlabel='Simulation time (s)',ylabel='Percent',title='Actual deployment and recovery',ylim=(-5,105));ax[1,1].legend(fontsize=8)
for a in ax.flat:a.grid(alpha=.2)
fig.suptitle('2 AUV + 3 FOIL waypoints | all phases zero current | original V14 + ROS')
fig.savefig(out/'trajectory.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,8),constrained_layout=True)
for mode in ('S2','S3','S4','S5'):
 q=m==mode;parts=np.split(np.flatnonzero(q),np.where(np.diff(np.flatnonzero(q))>1)[0]+1)
 for j,part in enumerate(parts):
  if len(part):ax.plot(x[part,1],x[part,0],c=colors[mode],label=mode if j==0 else None)
ax.plot(route[:,1],route[:,0],'k--',lw=1,label='Mission route');ax.set(xlabel='East (m)',ylabel='North (m)',title='Full measured trajectory, including S5 recovery');ax.set_aspect('equal',adjustable='datalim');ax.legend();ax.grid(alpha=.2);fig.savefig(out/'full_trajectory.png',dpi=160);plt.close(fig)
def stamp(s):
 s=max(0.,s);h=int(s//3600);mi=int(s%3600//60);sec=int(s%60);ms=int(round((s-int(s))*1000));return f'{h:02}:{mi:02}:{sec:02},{min(ms,999):03}'
video_t=np.array([s['video_elapsed_s'] for s in r]);sub=[]
for k,sec in enumerate(range(int(video_t[0]),int(video_t[-1])+1),1):
 i=min(int(np.searchsorted(video_t,sec)),len(r)-1);s=r[i];task=s['ros']['mission'];pos=s['state'];sub.extend([str(k),f'{stamp(sec)} --> {stamp(sec+1)}',f"t_sim={s['time']:.2f}s | {s['ros']['mode']['state']} {task['phase']} | waypoint {min(task['current_index']+1,5)}/5",f"N={pos[0]:.1f} E={pos[1]:.1f} D={pos[2]:.2f}m | u={pos[6]:.2f}m/s | heading={math.degrees(pos[5]):.1f}deg | current=0",''])
(out/'stonefish_five_waypoints.srt').write_text('\n'.join(sub))
meta=[';FFMETADATA1','title=Live Stonefish and FOILCRAFT: 2 AUV + 3 FOIL, zero current'];chapter_lines=[]
for i,e in enumerate(events):
 start=int(e['video_elapsed_s']*1000);end=int((events[i+1]['video_elapsed_s'] if i+1<len(events) else video_t[-1]+.1)*1000);title=f"{e['mode']} {e['phase']} waypoint {min(e['waypoint_index']+1,5)}/5";meta.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={start}',f'END={max(start+1,end)}','title='+title]);chapter_lines.append(f"{stamp(e['video_elapsed_s']).replace(',', '.')} | sim {e['time_s']:.2f}s | {title} | {e['detail']}")
(out/'video_chapters.ffmeta').write_text('\n'.join(meta)+'\n');(out/'video_chapters.txt').write_text('\n'.join(chapter_lines)+'\n')
video=out/'stonefish_five_waypoints.mp4'
if video.exists():
 probe=subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(video)],capture_output=True,text=True,check=True);(out/'video_probe.json').write_text(probe.stdout)
print(json.dumps(summary,ensure_ascii=False,indent=2))
