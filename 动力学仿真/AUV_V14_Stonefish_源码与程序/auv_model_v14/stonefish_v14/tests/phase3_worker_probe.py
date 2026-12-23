"""Capture the old worker, then require the new worker's full GUI data to match."""
from pathlib import Path
import argparse,json,os,subprocess,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['baseline','compare']);args=parser.parse_args()
session=json.loads((ROOT/'results/phase3_before_session.json').read_text());session.pop('schema',None);session.pop('history',None)
ipc=Path(tempfile.mkdtemp(prefix='phase3-',dir=ROOT/'results'))
env=dict(os.environ,V14_IPC_DIR=str(ipc),V14_VALIDATE_FAST_STEP='1')
log=(ROOT/'results'/('phase3_'+args.mode+'_worker.log')).open('w')
p=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"crash_dumps_octave_core(false);addpath('{ROOT}/matlab');v14_worker()"],stdout=subprocess.PIPE,stderr=log,text=True,env=env,stdin=subprocess.DEVNULL)
def receive():
    for line in p.stdout:
        if line.startswith('@V14@'):
            packet=json.loads(line[5:]);assert not packet['error'],packet['error'];return packet
    raise RuntimeError('Worker stopped')
def rpc(**values):
    t=ipc/'request.tmp';t.write_text(json.dumps(dict(id=1,**values)));t.replace(ipc/'request.json');return receive()
try:
    ready=receive();assert ready['native_rhs']
    rpc(action='restore',**session);packets=[];elapsed=0
    for _ in range(6):
        started=time.monotonic();packet=rpc(action='step',count=8);elapsed+=time.monotonic()-started
        packets.append({k:packet[k] for k in ['time','dt','state','initial','command','diagnostics','visual','dashboard','samples']})
finally:
    p.terminate();p.wait(timeout=10);log.close()
result=dict(wall_s=elapsed,packets=packets)
if args.mode=='baseline':
    (ROOT/'results/phase3_baseline_packets.json').write_text(json.dumps(result));print('Baseline captured:',elapsed,'s')
else:
    baseline=json.loads((ROOT/'results/phase3_baseline_packets.json').read_text())
    assert packets==baseline['packets'],'State, full diagnostics, GUI tables or curves changed'
    report=dict(passed=True,full_worker_data_identical=True,samples=48,simulated_s=.96,previous_wall_s=baseline['wall_s'],candidate_wall_s=elapsed,speedup=baseline['wall_s']/elapsed,compute_realtime_factor=.96/elapsed)
    (ROOT/'results/phase3_worker_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
