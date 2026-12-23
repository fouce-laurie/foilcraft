#!/usr/bin/env python3
"""Isolated original-V14 input verification; no controller robustness claim."""
import json,os,signal,subprocess,time,urllib.request
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'sim_ws/verification/20261124_environment';OUT.mkdir(parents=True,exist_ok=True)
port=8197
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def req(path,payload=None):
    request=urllib.request.Request(f'http://127.0.0.1:{port}'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with opener.open(request,timeout=8) as f:return json.load(f)
def action(name,**values):
    revision=req('/api/state')['revision']
    req('/api/action',dict(action=name,**values))
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        p=req('/api/state')
        if p['revision']>revision:
            if p.get('error'):raise RuntimeError(p['error'])
            return p
        time.sleep(.02)
    raise RuntimeError('environment update timeout')
log=(OUT/'backend.log').open('w')
process=subprocess.Popen(['bash','sim_ws/tools/run_native.sh','--no-viewer','--no-browser','--port',str(port)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
try:
    for _ in range(300):
        try:
            p=req('/api/state')
            if p.get('state'):break
        except OSError:pass
        time.sleep(.1)
    else:raise RuntimeError('startup timeout')
    base=action('environment',current_n_mps=[0,0,0],wrench_b=[0]*6)
    results=[]
    for axis in range(6):
        wrench=np.zeros(6);wrench[axis]=10.
        p=action('environment',current_n_mps=[0,0,0],wrench_b=wrench.tolist())
        b=base['diagnostics'];d=p['diagnostics']
        delta=np.asarray(d['total_wrench_b']).ravel()-np.asarray(b['total_wrench_b']).ravel()
        np.testing.assert_allclose(delta,wrench,atol=1e-9)
        mass=np.asarray(d['matrices']['M'])
        accel=np.asarray(d['body_acceleration']).ravel()-np.asarray(b['body_acceleration']).ravel()
        np.testing.assert_allclose(accel,np.linalg.solve(mass,wrench),atol=1e-10)
        assert p['time']==base['time'] and p['state']==base['state'] and p['history_epoch']==base['history_epoch']
        results.append(dict(axis=axis,wrench=wrench.tolist(),acceleration_delta=accel.tolist()))
    p=action('environment',current_n_mps=[.1,-.2,.03],wrench_b=[0]*6)
    assert p['environment']['current_n_mps']==[.1,-.2,.03]
    p=action('step',count=1)
    assert p['time']>base['time']
    after=action('environment',current_n_mps=[0]*3,wrench_b=[0]*6)
    assert after['time']==p['time'] and after['state']==p['state'] and after['history_count']==p['history_count']
    rejected=0
    for values in ([float('inf')]*6,[501,0,0,0,0,0],[0,0,0,101,0,0],[0]*5):
        try:req('/api/action',dict(action='environment',current_n_mps=[0]*3,wrench_b=values))
        except urllib.error.HTTPError:rejected+=1
    assert rejected==4
    report=dict(passed=True,axis_checks=results,invalid_rejected=rejected,environment=after['environment'],scope=__doc__)
    (OUT/'result.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report),flush=True)
finally:
    os.killpg(process.pid,signal.SIGINT)
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGTERM)
    log.close()
