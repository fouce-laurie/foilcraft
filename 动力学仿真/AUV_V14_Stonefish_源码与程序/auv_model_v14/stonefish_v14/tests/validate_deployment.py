"""Check the process boundary against saved MATLAB output and live Stonefish."""
from pathlib import Path
import json,time,urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parents[1];URL='http://127.0.0.1:8140'
def state():return json.load(urllib.request.urlopen(URL+'/api/state'))
def call(action,**kwargs):
    before=state()['revision'];data=json.dumps(dict(action=action,**kwargs)).encode()
    result=json.load(urllib.request.urlopen(urllib.request.Request(URL+'/api/action',data=data,headers={'Content-Type':'application/json'})))
    if action in ('pause','run','camera','viewer'):return result
    deadline=time.monotonic()+90
    while time.monotonic()<deadline:
        p=state()
        if p.get('error'):raise AssertionError(p['error'])
        if p['revision']>before:return p
        time.sleep(.1)
    raise TimeoutError(action)
if __name__=='__main__':
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        if state().get('command'):break
        time.sleep(.2)
    call('pause');fixture=json.loads((ROOT/'tests/matlab_fixture.json').read_text())
    call('command',command=fixture['command'],dt=.02);call('initial',state=fixture['state'])
    p=call('step');delta=np.abs(np.array(p['state'])-fixture['expected'])
    report={'matlab_reference':'output/open_loop_rpm_v14/final_rpm_6800.mat, XX(:,2)',
      'matlab_sample_s':.02,'state_max_abs_error':float(delta.max()),'state_component_abs_errors':delta.tolist(),
      'state_passed':bool(delta.max()<1e-8),'rk4':p['diagnostics']['integration'],'step_wall_s':p['step_wall']}
    assert report['state_passed'],report
    trajectory_errors=[float(delta.max())]
    for expected in fixture['trajectory'][2:]:
        p=call('step');trajectory_errors.append(float(np.max(np.abs(np.asarray(p['state'])-expected))))
    report['matlab_trajectory_samples']=len(trajectory_errors)
    report['matlab_trajectory_max_abs_error']=max(trajectory_errors)
    assert report['matlab_trajectory_max_abs_error']<1e-8
    report['native_rhs_enabled']=p['native_rhs']
    session=json.load(urllib.request.urlopen(URL+'/api/session'))
    saved=p['state'];call('reset');restored=call('restore',**{k:v for k,v in session.items() if k!='schema'})
    report['session_roundtrip_exact']=restored['state']==saved and restored['time']==session['time']
    report['session_history_preserved']=json.load(urllib.request.urlopen(URL+'/api/session'))['history']==session['history']
    report['native_after_restore']=restored['native_rhs']
    assert report['session_roundtrip_exact'] and report['session_history_preserved'] and report['native_after_restore']
    p=call('step');report['second_step_finite']=bool(np.isfinite(p['state']).all())
    time.sleep(.4)
    source=np.loadtxt(ROOT/'results/poses.txt',skiprows=1);applied=np.loadtxt(ROOT/'results/poses.txt.applied',skiprows=1)
    report['stonefish_part_count']=len(source);report['stonefish_max_pose_error']=float(np.max(np.abs(source-applied)))
    report['stonefish_pose_passed']=report['stonefish_max_pose_error']<1e-10
    assert report['stonefish_pose_passed']
    (ROOT/'results/deployment_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
