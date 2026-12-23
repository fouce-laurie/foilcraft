"""Audit passive observations. Keep receipt order and message time distinct."""
from pathlib import Path
import csv,json,sys
import numpy as np

root=Path(__file__).resolve().parent
def audit(case):
    folder=root/case
    epoch=json.loads((root/(case+'.json')).read_text())['s2']
    messages=[]
    for line in (folder/'observed.jsonl').open():
        wall,key,msg=json.loads(line)
        stamp=msg.get('header',{}).get('stamp')
        t=round(stamp['sec']+stamp['nanosec']*1e-9-1,6) if stamp else None
        if key not in ['/actuators/mcu_a/command','/actuators/feedback','/control/status','/planning/los_guidance','/mode/current','/mode/transition_result']:
            continue
        if t is not None and not -2<=t-epoch<=11:continue
        messages.append((wall,key,t,msg))
    cmds=[v for v in messages if v[1].endswith('/command') and -1<=v[2]-epoch<=10]
    begin,end=cmds[0][0],cmds[-1][0]
    with (folder/'handoff_messages.csv').open('w') as out:
        writer=csv.writer(out)
        fields=['enabled','valid','command_fresh','propeller_rpm','fixed_propeller_rpm','rudder_deg','front_fold_deg','rear_fold_deg','foil_deg','state','navigation_enabled','detail','data']
        writer.writerow(['observer_s','topic','model_stamp_s',*fields])
        for wall,key,t,m in messages:
            if begin<=wall<=end:writer.writerow([wall,key,t,*[m.get(k) for k in fields]])
    def differences(rows):
        samples=np.array([[t,m['fixed_propeller_rpm'],m['propeller_rpm'],m['rudder_deg'],*m['foil_deg']] for _,_,t,m in rows])
        jumps=np.diff(samples,axis=0)
        return dict(samples=len(samples),max_gap_s=max(jumps[:,0]),nonincreasing=int(sum(jumps[:,0]<=0)),
                    fixed_up_rpm=max(jumps[:,1]),fixed_down_rpm=min(jumps[:,1]),other_up_rpm=max(jumps[:,2]),
                    rudder_step_deg=max(abs(jumps[:,3])),wing_step_deg=np.max(abs(jumps[:,4:])))
    fb=[v for v in messages if v[1].endswith('/feedback') and -1<=v[2]-epoch<=10]
    result=dict(epoch=epoch,commands=differences(cmds),feedback=differences(fb),
                disabled_stamps=[t for _,_,t,m in cmds if not m['enabled']],
                invalid_feedback=[t for _,_,t,m in fb if not m['valid'] or not m['command_fresh']])
    print(case,result)
    (folder/'handoff_metrics.json').write_text(json.dumps(result,indent=2))
for case in sys.argv[1:]:audit(case)
