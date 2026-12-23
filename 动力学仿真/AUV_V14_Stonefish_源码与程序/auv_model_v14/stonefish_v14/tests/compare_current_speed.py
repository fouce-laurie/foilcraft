from pathlib import Path
import json,os,subprocess,tempfile,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
session=json.loads((ROOT/'results/performance_before_session.json').read_text());session.pop('schema',None);session.pop('history',None)
def run(reference):
 ipc=Path(tempfile.mkdtemp(prefix='compare-',dir=ROOT/'results'));env=dict(os.environ,V14_IPC_DIR=str(ipc));
 if reference:env['V14_DISABLE_FAST_STEP']='1'
 log=(ROOT/'results'/('compare_reference.log' if reference else 'compare_fast.log')).open('w')
 p=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"addpath('{ROOT}/matlab');v14_worker()"],stdout=subprocess.PIPE,stderr=log,text=True,env=env,stdin=subprocess.DEVNULL)
 def receive():
  for line in p.stdout:
   if line.startswith('@V14@'):
    result=json.loads(line[5:]);assert not result['error'],result['error'];return result
  raise RuntimeError('worker stopped')
 def rpc(**values):
  t=ipc/'request.tmp';t.write_text(json.dumps(dict(id=1,**values)));t.replace(ipc/'request.json');return receive()
 try:
  receive();rpc(action='restore',**session);results=[];elapsed=0
  for _ in range(3):
   start=time.monotonic();r=rpc(action='step',count=8);elapsed+=time.monotonic()-start;results.extend(r['samples'])
  return elapsed,results
 finally:p.terminate();p.wait(timeout=10);log.close()
before,reference=run(True);after,fast=run(False)
fields=['state','wrench','model_wrench','acceleration','water_mass_kg','pump_flows_m3_s']
errors={f:float(np.max(np.abs(np.asarray([r[f] for r in reference])-np.asarray([r[f] for r in fast])))) for f in fields}
assert max(errors.values())<1e-6,errors
report=dict(passed=True,reference_wall_s=before,fast_wall_s=after,speedup=before/after,samples=24,simulated_s=.48,compute_realtime_factor=.48/after,max_errors=errors)
(ROOT/'results/current_speed_comparison.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
