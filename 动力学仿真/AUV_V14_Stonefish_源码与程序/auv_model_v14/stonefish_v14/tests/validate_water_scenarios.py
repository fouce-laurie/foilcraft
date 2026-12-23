"""Measure continuous operation across water/command cases; restore the user."""
from pathlib import Path
import argparse, copy, json, math, statistics, time, urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8140/api/'
parser = argparse.ArgumentParser()
parser.add_argument('--seconds', type=float, default=8)
parser.add_argument('--output', default='water_scenarios_validation.json')
parser.add_argument('--only', default='')
args = parser.parse_args()

def get(name):
    return json.load(urllib.request.urlopen(BASE+name, timeout=30))

def action(**values):
    request = urllib.request.Request(BASE+'action', data=json.dumps(values).encode(), headers={'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(request, timeout=30))

def wait(check, timeout=40):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        if check(): return
        time.sleep(.05)
    raise TimeoutError('Model operation timed out')

before = get('session'); original = get('ui/state')
assert not original['running'] and not original['error'] and original['viewer_active']
(ROOT/'results/water_scenarios_before_session.json').write_text(json.dumps(before))
cases = []

def case(name, depth, fraction=1, angles=(0,0,0), velocity=(0,0,0,0,0,0), commands=None, folding=False, wave=False):
    s = copy.deepcopy(before); s.pop('schema',None); s['history']=[]; s['time']=0
    capacity=s['parameters']['flood']['capacity_m3']
    s['state']=[0,0,depth,*angles,*velocity,capacity*fraction,capacity*(1-fraction)]
    s['initial']=list(s['state'])
    if commands: s['command'].update(commands)
    if folding:
        s['parameters']['transition']['fold_rate_f']=.03
        s['parameters']['transition']['fold_rate_r']=.03
    if wave:
        s['parameters']['wave'].update(height_m=.02,period_s=2,wavelength_m=6)
    s['initial_transition']=copy.deepcopy(s['parameters']['transition'])
    cases.append((name,s))

current=copy.deepcopy(before);current.pop('schema',None);current['history']=[]
cases.append(('当前近满舱水下',current))
case('深水满舱推进与双泵',5,angles=(.1,-.05,0),velocity=(.8,0,0,0,0,0),commands=dict(folding_prop_rpm=2000,fixed_prop_rpm=1500,pump_front=1,pump_rear=.5))
case('深水半舱与双泵',4,.5,angles=(.12,-.1,0),velocity=(.6,.02,0,0,.02,.03),commands=dict(pump_front=1,pump_rear=.5))
case('水下折叠运动',3,.8,commands=dict(fold_front_deg=30,fold_rear_deg=30),folding=True)
case('水下非对称操纵转向',3,angles=(.1,.03,.2),velocity=(.8,0,0,0,0,.04),commands=dict(folding_prop_rpm=2000,fixed_prop_rpm=1500,main_flap_deg=[2,-1,-3,1],side_wing_rotation_deg=[2,-3],rudder_deg=4,glide_rudder_deg=-3))
case('近水面半舱与波浪',.15,.5,angles=(.08,-.05,0),velocity=(.4,0,0,0,0,0),wave=True)
case('从水面上方入水',-.15,.9,angles=(0,.02,0),velocity=(.2,0,.3,0,0,0))
case('近空舱入水',.2,1e-6,angles=(.1,-.05,0))
case('满舱向上出水',.15,velocity=(.3,0,-.8,0,0,0))
# A rejected wave calibration must not make the following case observe its
# still-pending error. Run that independent validation last.
cases.sort(key=lambda item:'波浪' in item[0])

report = dict(passed=True, minimum_target_realtime_factor=.95, duration_per_case_s=args.seconds, scenarios=[])
metrics=ROOT/'results/ui_metrics.json'
try:
    for name,session in cases:
        if args.only and not any(token in name for token in args.only.split(',')):continue
        action(action='pause')
        revision=get('ui/state')['revision']
        result=dict(name=name,initial_depth_m=session['state'][2],initial_water_fraction=session['state'][12]/session['parameters']['flood']['capacity_m3'])
        try:
            action(action='restore',**session)
            wait(lambda:get('ui/state')['revision']>revision or bool(get('ui/state')['error']))
            start_state=get('ui/state')
            assert not start_state['error'],start_state['error']
            assert start_state['native_batch'] and start_state['viewer_active']
            action(action='run');time.sleep(.5)
            start_state=get('ui/state'); started=time.monotonic()
            frames=[];last=metrics.stat().st_mtime_ns
            while time.monotonic()-started<args.seconds:
                current=get('ui/state')
                if current['error']:raise RuntimeError(current['error'])
                stamp=metrics.stat().st_mtime_ns
                if stamp!=last:
                    last=stamp;frames.append(json.loads(metrics.read_text()))
                time.sleep(.1)
            current=get('ui/state');elapsed=time.monotonic()-started
            assert current['running'] and current['viewer_active'] and current['native_batch']
            simulated=current['time']-start_state['time'];samples=current['history_count']-start_state['history_count']
            assert abs(simulated-samples*current['dt'])<1e-8
            result.update(simulated_s=simulated,wall_s=elapsed,realtime_factor=simulated/elapsed,complete_new_samples=samples,fps_median=statistics.median(r['fps'] for r in frames),frame_p95_ms=max(r['frame_p95_ms'] for r in frames),depth_start_m=start_state['state'][2],depth_end_m=current['state'][2],native_batch=True,viewer_active=True)
            result['meets_target']=result['realtime_factor']>=report['minimum_target_realtime_factor']
            result['passed']=True
        except Exception as error:
            result.update(passed=False,meets_target=False,error=str(error));report['passed']=False
        finally:
            action(action='pause');time.sleep(.6)
        saved=get('session');rows=saved['history']
        complete=all(abs(right['time']-left['time']-saved['dt'])<1e-9 for left,right in zip(rows,rows[1:]))
        complete=complete and (not rows or rows[-1]['state']==saved['state'])
        result['all_history_samples_preserved']=complete
        if not complete:result['passed']=False;report['passed']=False
        report['scenarios'].append(result)
        (ROOT/'results'/args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False))
        print(json.dumps(result,ensure_ascii=False),flush=True)
finally:
    action(action='pause');time.sleep(.6)
    restore=copy.deepcopy(before);restore.pop('schema',None);action(action='restore',**restore)
    wait(lambda:get('session')==before)
    report['full_user_session_restored']=True
report['all_scenarios_meet_target']=all(s['meets_target'] for s in report['scenarios'])
(ROOT/'results'/args.output).write_text(json.dumps(report,indent=2,ensure_ascii=False))
print('All scenarios meet target:',report['all_scenarios_meet_target'],flush=True)
