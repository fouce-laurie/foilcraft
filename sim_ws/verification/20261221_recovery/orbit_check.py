"""Compare measured N/E to actual planning/path. Never use straight-leg XTE as radial error."""
from pathlib import Path
import json,math,csv,sys,gzip
import numpy as np
d=Path(__file__).resolve().parent
folder=d/(sys.argv[1] if len(sys.argv)>1 else 'orbit')
log=folder/'observed.jsonl'
opener=open
if not log.exists():log=log.with_suffix('.jsonl.gz');opener=gzip.open
paths=[];nav=[];commands=[];feedback=[];water=[];trans=[];events=[]
def stamp(m):
 s=m['header']['stamp'];return s['sec']+1e-9*s['nanosec']-1.
with opener(log,'rt') as f:
 for line in f:
  if not line.endswith('\n'):break
  elapsed,key,m=json.loads(line)
  if key=='/planning/path':
   pts=np.array([[v['pose']['position'][a] for a in 'xy'] for v in m['poses'][:-1]])
   center=pts.mean(axis=0);dist=np.linalg.norm(pts-center,axis=1)
   if np.ptp(dist)<1e-5:paths.append([stamp(m),*center,dist.mean()])
  if key=='/navigation/odometry':
   p=m['pose']['pose']['position'];nav.append([stamp(m),p['x'],p['y'],p['z']])
  if key in ['/actuators/mcu_a/command','/actuators/feedback']:
   (commands if key.endswith('command') else feedback).append([stamp(m),m['propeller_rpm'],m['fixed_propeller_rpm'],m['rudder_deg'],m['front_fold_deg'],m['rear_fold_deg'],*m['foil_deg']])
  if key=='/ballast/state':water.append([stamp(m),sum(m['water_volume_m3'])*1000,*m['pump_flow_m3_s']])
  if key.startswith('/mode/'):trans.append([elapsed,key,m])
  if key=='/safety/event':events.append([elapsed,m])
assert paths
p=np.array(paths);nav=np.array(nav)
def previous(a,t):
 a=np.array(a);a=a[np.argsort(a[:,0],kind='stable')]
 return a[np.maximum(0,np.searchsorted(a[:,0],t,side='right')-1)]
n=nav[nav[:,0]>=p[0,0]];t=n[:,0];ref=previous(p,t);delta=n[:,1:3]-ref[:,1:3]
angle=np.unwrap(np.arctan2(delta[:,1],delta[:,0]));angle=np.degrees(angle-angle[0])
rad=np.linalg.norm(delta,axis=1);err=rad-ref[:,3]
c=previous(commands,t);f=previous(feedback,t);b=previous(water,t)
table=np.column_stack((n,ref,angle,rad,err,c,f,b))
act='stamp,rpm,fixed,rudder,front,rear,fl,fr,rl,rr'.split(',')
header='s,north,east,depth,path_s,center_n,center_e,radius,angle_deg,distance,error,'+','.join(k+j for k in ('cmd_','fb_') for j in act)+',ballast_s,water_L,pump1,pump2'
np.savetxt(folder/'tracking.csv',table,delimiter=',',header=header,comments='',fmt='%.9g')
a=dict(first=t[0],last=t[-1],samples=len(t),center=p[0,1:3].tolist(),ref_radius=p[0,3],center_span=np.ptp(p[:,1:3],axis=0).tolist(),swept_deg=angle[-1],first_lap_s=next((s-t[0] for s,x in zip(t,angle) if x>=360),None),peak_error=max(abs(err)),last_error=err[-1],max_fb_age=max(t-f[:,0]),max_cmd_age=max(t-c[:,0]),last_depth=n[-1,3],safety_events=len(events))
for elapsed in [10,60,120,240]:
 sub=err[t>=t[0]+elapsed]
 if len(sub):a['after_'+str(elapsed)]=dict(rms=np.sqrt(np.mean(sub**2)),peak=max(abs(sub)))
print(a)
(folder/'orbit_metrics.json').write_text(json.dumps(a,indent=2))
(folder/'events.json').write_text(json.dumps(dict(transitions=trans,safety=events),ensure_ascii=False,indent=2))
