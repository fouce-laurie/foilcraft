"""Quantify near-steady circular motion, without shifting the planner's center."""
import sys,json,csv,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def assess(name):
    p=D/name
    x=np.genfromtxt(p/'tracking.csv',names=True,delimiter=',')
    x=x[x['s']>=x['s'][-1]-60]
    assert np.ptp(x['center_e'])<1e-4 and np.ptp(x['center_n'])<1e-4
    rs=[]
    with next(p.glob('01_*/telemetry.jsonl')).open() as f:
        for r in map(json.loads,f):
            if r['time']<x['s'][0]:continue
            c=r['ros']['controller_telemetry']
            z=c['diagnostics']
            if c['mode']!='S2' or not z.get('turn_reference_enabled'):continue
            rs.append([r['time'],z['heading_error_rad'],z['turn_rate_reference_rad_s'],z['turn_rate_limit_rad_s'],r['state'][11]])
    t,e,reference,limit,actual=np.asarray(rs).T
    def avg(a):return float(np.mean(a))
    out=dict(start=x['s'][0],end=x['s'][-1],samples=len(x),web_samples=len(t),
        radial_mean_m=avg(x['error']),radial_rms_m=np.sqrt(avg(x['error']**2)),
        radial_range_m=[min(x['error']),max(x['error'])],
        radial_speed_mps=(x['distance'][-1]-x['distance'][0])/np.ptp(x['s']),
        depth_rms_m=np.sqrt(avg((x['depth']-.8)**2)),
        geometric_inward_deg=avg(np.degrees(np.arctan2(x['error'],x['radius']))),
        heading_error_deg=avg(np.degrees(e)),turn_reference_deg_s=avg(np.degrees(reference)),
        yaw_rate_deg_s=avg(np.degrees(actual)),turn_limit_deg_s=avg(np.degrees(limit)),
        limited_fraction=avg(abs(reference)>=limit-1e-6),
        max_unclipped_law_difference_rad_s=max(abs(reference-.3*e)))
    print(name,out)
    (p/'last60.json').write_text(json.dumps(out,indent=2))
for case in sys.argv[1:]:assess(case)
