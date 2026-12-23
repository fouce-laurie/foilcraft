from pathlib import Path
import json,os,subprocess,time,tempfile
BASE=Path(__file__).resolve().parents[1];d=BASE/'native/auv_model_v14/stonefish_v14'
ipc=Path(tempfile.mkdtemp(prefix='ros-contract-',dir=d/'results'))
process=subprocess.Popen([str(d/'octave.sh'),'--eval',f"addpath('{d}/matlab');v14_worker()"],cwd=d.parent,env=dict(os.environ,V14_IPC_DIR=str(ipc)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(d/'results/ros_worker_test.log').open('w'),text=True)
def receive():
    for line in process.stdout:
        if line.startswith('@V14@'):return json.loads(line[5:])
    raise RuntimeError('worker exited')
def request(action,**kw):
    temporary=ipc/'request.tmp';temporary.write_text(json.dumps(dict(action=action,id=1,**kw)));temporary.replace(ipc/'request.json');return receive()
try:
    initial=receive();p=request('advance',count=8,command={'fold_front_deg':30,'fold_rear_deg':30,'folding_prop_rpm':1500})
    assert not p['error'],p['error']
    assert p['action']=='step' and len(p['samples'])==8 and abs(p['time']-.16)<1e-12
    assert 0<p['command']['fold_front_deg']<30
    assert p['partial_batch']['active']
    report={'passed':True,'samples':8,'time':p['time'],'requested_fold_deg':30,'actual_fold_deg':p['command']['fold_front_deg'],'native_batch':p['partial_batch']['active']}
    out=BASE/'verification/20261115_ros_link';out.mkdir(exist_ok=True);(out/'worker_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
finally:
    process.terminate();process.wait(timeout=10)
