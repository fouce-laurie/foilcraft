"""Verify the default V15 route with measured telemetry, excluding mode edges."""
import csv
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
name = sys.argv[1]
folder = root/name
args = json.loads((folder/'arguments.json').read_text())
default = root.parents[1]/'src/v14_native_bridge/config/native_v15.yaml'
assert Path(args['controller_profile']).resolve() == default.resolve()
with (root/(name+'.csv')).open() as f:
    rows = list(csv.DictReader(f))
s5 = [r for r in rows if r['mode']=='S5']
s2 = [r for r in rows if r['mode']=='S2' and float(r['s'])>float(s5[-1]['s'])]
assert s5 and s2
# Mode and command messages arrive asynchronously. Retain all edge samples.
def peak(rows, keys):
    return max(abs(float(r[k])) for r in rows for k in keys)
keys = ['plant_folding_prop_rpm','plant_fixed_prop_rpm','fb_fixed','fb_rpm']
steady = [r for r in s5 if float(r['s'])>=float(s5[0]['s'])+.5 and float(r['s'])<=float(s5[-1]['s'])-.5]
report = dict(s5_samples=len(s5), whole_s5_peak_rpm=peak(s5,keys),
              interior_peak_rpm=peak(steady,keys),
              damping_samples=sum(r['damping']=='True' for r in s5),
              limited_samples=sum(bool(r['inverse_rpm']) and float(r['inverse_rpm'])>float(r['plant_fixed_prop_rpm'])+100 for r in s2),
              trim_peak_rad=max(abs(float(r['trim_rad'] or 0)) for r in s2),
              fold_at_s2=[float(s2[0][k]) for k in ('fb_front','fb_rear')])
print(report)
(folder/'coast.json').write_text(json.dumps(report,indent=2))
assert report['interior_peak_rpm']==0 and report['damping_samples'] and report['limited_samples']
assert max(report['fold_at_s2'])<1
if args['terminal_observation']>=45:
    assert report['trim_peak_rad']>0
