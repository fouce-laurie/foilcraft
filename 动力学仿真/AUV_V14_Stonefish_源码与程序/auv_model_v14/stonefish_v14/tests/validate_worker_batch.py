"""Verify worker batching, per-sample curves and command latency in one process."""
from pathlib import Path
import json,os,subprocess,tempfile,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
ipc=Path(tempfile.mkdtemp(prefix='batch-test-',dir=ROOT/'results'))
log=(ROOT/'results/worker_batch_test.log').open('w')
env=dict(os.environ,V14_IPC_DIR=str(ipc))
p=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"addpath('{ROOT}/matlab');v14_worker()"],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,text=True,env=env)
def receive():
 for line in p.stdout:
  if line.startswith('@V14@'):
   packet=json.loads(line[5:]);assert not packet['error'],packet['error'];return packet
 raise RuntimeError('Worker exited')
serial=0
def rpc(action,**values):
 global serial
 serial+=1;t=ipc/'request.tmp';t.write_text(json.dumps(dict(id=serial,action=action,**values)));t.replace(ipc/'request.json');return receive()
try:
 ready=receive();assert ready['native_step']
 fixture=json.loads((ROOT/'tests/matlab_fixture.json').read_text());rpc('command',command=fixture['command'],dt=.02);rpc('initial',state=fixture['state'])
 started=time.monotonic();packet=rpc('step',count=8);wall=time.monotonic()-started
 samples=packet['samples'];assert len(samples)==8 and packet['time']==.16
 error=float(np.max(np.abs(np.array([s['state'] for s in samples])-np.array(fixture['trajectory'][1:9]))));assert error<1e-8
 assert [s['time'] for s in samples]==[.02,.04,.06,.08,.1,.12000000000000001,.14,.16]
 # Second batch preserves the same 20 ms cadence with all eight new rows.
 second=rpc('step',count=8);assert len(second['samples'])==8 and abs(second['time']-.32)<1e-12
 c=packet['command'];c['folding_prop_rpm']=1000;t=time.monotonic();updated=rpc('command',command=c,dt=.02);latency=time.monotonic()-t;assert updated['command']['folding_prop_rpm']==1000
 report=dict(passed=True,samples_per_batch=8,matlab_state_max_error=error,batch_wall_s=wall,simulated_s=.16,compute_realtime_factor=.16/wall,command_wall_s=latency)
 (ROOT/'results/worker_batch_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
finally:
 p.terminate();p.wait(timeout=10);log.close()
