"""Check the complete FOIL mission and real S1 feedback without accepting a loiter."""
import csv
import gzip
import json
import math
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
folder = root / sys.argv[1]
case = next(folder.glob('[0-9][0-9]_*'))
result = json.loads((case/'result.json').read_text())
args = json.loads((folder/'arguments.json').read_text())
mission = json.loads((case/'mission.json').read_text())
assert mission['waypoints'] == json.loads((root/'route_input.json').read_text())
assert not result['warm_start_fixture']
rows = []
with (case/'telemetry.jsonl').open() as stream:
    for sample in map(json.loads, stream):
        ros = sample['ros']
        mode, task, fb = (ros.get(k) or {} for k in ('mode','mission','feedback'))
        x = sample['state']
        cmd = sample['command']
        rows.append(dict(s=sample['time'],mode=mode.get('state'),nav=mode.get('navigation_enabled'),
            phase=task.get('phase'),mission=task.get('mission_id'),index=task.get('current_index'),
            count=task.get('total_waypoints'),north=x[0],east=x[1],depth=x[2],
            roll_deg=math.degrees(x[3]),pitch_deg=math.degrees(x[4]),water_L=x[12]*1000,
            speed=math.hypot(*x[6:9]),front=fb.get('front_fold_deg'),rear=fb.get('rear_fold_deg'),
            valid=fb.get('valid'),pod=fb.get('prop_pair_lowered'),rpm=fb.get('propeller_rpm'),
            fixed=fb.get('fixed_propeller_rpm'),plant=cmd['folding_prop_rpm'],plant_fixed=cmd['fixed_prop_rpm']))
with (folder/'standby.csv').open('w') as out:
    writer=csv.DictWriter(out,fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
sequence = [r['mode'] for i,r in enumerate(rows) if not i or r['mode']!=rows[i-1]['mode']]
print(result['outcome'], sequence)
assert result['outcome']=='mission_finished' and 'S6' not in sequence
assert sequence[-4:]==['S3','S4','S5','S1']
start=next(i for i,r in enumerate(rows) if r['mode']=='S5')
stop=next(i for i,r in enumerate(rows) if i>start and r['mode']=='S1')
hold=rows[stop:]
first,last=hold[0],hold[-1]
assert last['s']-first['s']>=args['terminal_observation']>=10
assert all(r['phase']=='T6' and r['mission']==result['name'] and r['count']==r['index']==2
           and r['valid'] and not r['nav'] and not r['pod'] and max(r['front'],r['rear'])<1 for r in hold)
rpm=max(abs(r[k]) for r in hold for k in ('rpm','fixed','plant','plant_fixed'))
assert rpm==0
with gzip.open(case/'history.json.gz') as f:
    history=json.load(f)
assert history[0]['time']==0 and all(0<b['time']-a['time']<.020001 for a,b in zip(history,history[1:]))
assert all(max(abs(x['state'][3]),abs(x['state'][4]))<=math.radians(25) for x in history)
report=dict(sequence=sequence,s5=rows[start]['s'],s1=first['s'],end=last['s'],held_s=last['s']-first['s'],
    peak_rpm=rpm,entry_speed=first['speed'],end_speed=last['speed'],end_depth=last['depth'],
    drift_m=math.hypot(last['north']-first['north'],last['east']-first['east']),
    samples=len(hold),history_samples=len(history),launch_returncode=result.get('launch_returncode'),
    process_deaths=result.get('process_deaths'))
print(report)
(folder/'standby.json').write_text(json.dumps(report,indent=2))
assert not report['process_deaths'] and report['launch_returncode']==0
