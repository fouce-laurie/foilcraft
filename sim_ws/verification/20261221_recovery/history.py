import json,gzip,sys,math,csv
from pathlib import Path
import numpy as np
d=Path(__file__).parent
for name in sys.argv[1:]:
 case=next((d/name).glob('[0-9][0-9]_*'))
 with gzip.open(case/'history.json.gz') as f:h=json.load(f)
 a=json.loads((d/(name+'.json')).read_text())
 t=np.array([r['time'] for r in h]);s=np.array([r['state'] for r in h]);assert np.isfinite(s).all() and np.all(np.diff(t)>0)
 with gzip.open(d/(name+'_20ms.csv.gz'),'wt') as f:
  w=csv.writer(f);w.writerow(['s','from_s2','roll_deg','pitch_deg','yaw_deg','depth_m','u','v','w','p','q','r','water_L','front_deg','front_flow_m3s','rear_flow_m3s'])
  for r in h:
   x=r['state'];w.writerow([r['time'],r['time']-a['s2'],*map(math.degrees,x[3:6]),x[2],*x[6:12],1000*x[12],r['fold_front_deg'],*r['pump_flows_m3_s']])
 b=dict(samples=len(t),start=t[0],end=t[-1],max_step=max(np.diff(t)),roll_deg=float(np.max(abs(np.degrees(s[:,3])))),pitch_deg=float(np.max(abs(np.degrees(s[:,4])))),after_roll_deg=float(max(abs(np.degrees(s[t>=a['s2'],3])))),end_depth=s[-1,2],end_yaw_deg=math.degrees(s[-1,5]))
 print(name,b);(d/(name+'_history.json')).write_text(json.dumps(b,indent=2))
