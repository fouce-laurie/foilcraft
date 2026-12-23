"""Measure continuous native-window operation and restore the paused session."""
from pathlib import Path
import argparse,json,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--seconds',type=float,default=4);parser.add_argument('--output',default='phase2_continuous_validation.json');args=parser.parse_args()
BASE='http://127.0.0.1:8140/api/'
def get(api):return json.load(urllib.request.urlopen(BASE+api,timeout=30))
def action(**values):
    request=urllib.request.Request(BASE+'action',data=json.dumps(values).encode(),headers={'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(request,timeout=30))
before=get('state');session=get('session')
assert not before['running'] and not before['error'] and before['viewer_active'] and before['native_batch']
restore=dict(session);restore.pop('schema',None)
try:
    start=time.monotonic();action(action='run')
    while time.monotonic()-start<args.seconds:time.sleep(.1)
    current=get('state');elapsed=time.monotonic()-start
    assert current['running'] and not current['error'] and current['viewer_active'] and current['native_batch']
    simulated=current['time']-before['time'];samples=current['history_count']-before['history_count']
    assert simulated>0 and abs(simulated-before['dt']*samples)<1e-9
    report=dict(passed=True,simulated_s=simulated,wall_s=elapsed,continuous_realtime_factor=simulated/elapsed,complete_new_samples=samples,native_batch=True,viewer_active=True)
finally:
    action(action='pause');time.sleep(.6);action(action='restore',**restore)
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        current=get('state');assert not current['error'],current['error']
        if current['time']==session['time'] and current['history_count']==len(session['history']):break
        time.sleep(.05)
    assert get('session')==session and not current['running'] and current['viewer_active']
report['full_session_restored']=True
(ROOT/'results'/args.output).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
