"""Require transport and shared diagnostic observations to preserve all values."""
from pathlib import Path
import hashlib,json,os,subprocess,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
session=json.loads((ROOT/'results/water_roundoff_before_session.json').read_text());session.pop('schema',None);session.pop('history',None)
baseline=json.loads((ROOT/'results/water_roundoff_packets.json').read_text())['candidate']
ipc=Path(tempfile.mkdtemp(prefix='packet-reuse-',dir=ROOT/'results'));env=dict(os.environ,V14_IPC_DIR=str(ipc),V14_VALIDATE_FAST_STEP='1')
log=(ROOT/'results/worker_packet_reuse.log').open('w')
p=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"addpath('{ROOT}/matlab');v14_worker()"],stdout=subprocess.PIPE,stderr=log,text=True,env=env,stdin=subprocess.DEVNULL)
def receive():
 for line in p.stdout:
  if line.startswith('@V14@'):
   value=json.loads(line[5:]);assert not value['error'],value['error'];return value
 raise RuntimeError('Worker stopped')
def rpc(**values):
 temporary=ipc/'request.tmp';temporary.write_text(json.dumps(dict(id=1,**values)));temporary.replace(ipc/'request.json');return receive()
try:
 assert receive()['native_rhs'];rpc(action='restore',**session);elapsed=0
 for expected in baseline:
  start=time.monotonic();packet=rpc(action='step',count=8);elapsed+=time.monotonic()-start
  actual={k:packet[k] for k in expected}
  assert actual==expected,'State, full diagnostic values, display tables or curves changed'
finally:p.terminate();p.wait(timeout=15);log.close()
report=dict(passed=True,full_worker_packets_identical=True,samples=8*len(baseline),wall_s=elapsed)
report['source_sha256']={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['matlab/v14_force_moment.m','matlab/v14_retained_diagnostics.m','matlab/v14_cabin_retained_diagnostics.m','cpp/json_bridge.cpp','cpp/json_stream.hpp','compat/jsonencode.mex']}
(ROOT/'results/worker_packet_reuse_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
