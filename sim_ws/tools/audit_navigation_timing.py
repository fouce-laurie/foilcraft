#!/usr/bin/env python3
"""Compare recorded controller inputs to original V14 history, offline only."""
import argparse,gzip,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',type=Path)
p.add_argument('--start',type=float,default=15.);p.add_argument('--end',type=float)
p.add_argument('--max-lag',type=float,default=.12);args=p.parse_args()
tr=[json.loads(l) for l in (args.case/'allocation_trace.jsonl').read_text().splitlines()]
h=json.load(gzip.open(args.case/'history.json.gz','rt'))
t=np.array([r['time'] for r in h]); x=np.array([r['state'][:12] for r in h]); stamps=np.array([r['navigation_stamp_s']-1 for r in tr]); states=np.array([r['measured_state'] for r in tr])
# Exclude the invariant straight trim when measuring lag.
mask=(stamps>=args.start)&(stamps<=min(args.end if args.end is not None else t[-1],t[-1]-.12))
stamps=stamps[mask];states=states[mask]
def truth(query):return np.column_stack([np.interp(query,t,x[:,i]) for i in range(12)])
err=states-truth(stamps)
fields=['north_m','east_m','down_m','roll_rad','pitch_rad','yaw_rad','u_mps','v_mps','w_mps','p_rps','q_rps','r_rps']
records=[]
for i,field in enumerate(fields):
 lags=np.arange(-args.max_lag,args.max_lag+.001,.002);errors=[float(np.sqrt(np.mean((states[:,i]-truth(stamps-lag)[:,i])**2))) for lag in lags];idx=int(np.argmin(errors))
 records.append({'field':field,'rmse_at_header':float(np.sqrt(np.mean(err[:,i]**2))),'max_error_at_header':float(max(abs(err[:,i]))),'best_lag_s':float(lags[idx]),'rmse_with_best_lag':errors[idx]})
out={'scope':'Offline alignment against original V14 recorded truth; positive lag means measurement older than odometry header','window_s':[float(stamps[0]),float(stamps[-1])],'records':records,'controller_navigation_age_s':sorted(set(round(r['ros_time_s']-r['navigation_stamp_s'],5) for r in tr)),'navigation_feedback_skew_s':sorted(set(round(r['navigation_stamp_s']-r['feedback_stamp_s'],5) for r in tr))}
(args.case/'navigation_timing_audit.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
