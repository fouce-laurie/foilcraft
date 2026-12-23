"""Compare the previous sampler and the native batch from the same session."""
from pathlib import Path
import json,os,subprocess,tempfile,time
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
session=json.loads((ROOT/'results/phase2_before_session.json').read_text())
session.pop('schema',None);session.pop('history',None)
def run(previous):
    ipc=Path(tempfile.mkdtemp(prefix='phase2-compare-',dir=ROOT/'results'))
    env=dict(os.environ,V14_IPC_DIR=str(ipc))
    if previous:env['V14_DISABLE_BATCH']='1'
    log=(ROOT/'results'/('phase2_previous_worker.log' if previous else 'phase2_new_worker.log')).open('w')
    p=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"crash_dumps_octave_core(false);addpath('{ROOT}/matlab');v14_worker()"],stdout=subprocess.PIPE,stderr=log,text=True,env=env,stdin=subprocess.DEVNULL)
    def receive():
        for line in p.stdout:
            if line.startswith('@V14@'):
                result=json.loads(line[5:]);assert not result['error'],result['error'];return result
        raise RuntimeError('Worker stopped')
    def rpc(**values):
        t=ipc/'request.tmp';t.write_text(json.dumps(dict(id=1,**values)));t.replace(ipc/'request.json');return receive()
    try:
        ready=receive();assert ready['native_step'] and ready['native_rhs']
        rpc(action='restore',**session);samples=[];elapsed=0
        for _ in range(6):
            started=time.monotonic();r=rpc(action='step',count=8);elapsed+=time.monotonic()-started;samples.extend(r['samples'])
        return elapsed,samples
    finally:
        p.terminate();p.wait(timeout=10);log.close()
before,previous=run(True);after,current=run(False)
fields=['state','wrench','model_wrench','acceleration','water_mass_kg','pump_flows_m3_s','fold_front_deg']
errors={f:float(np.max(np.abs(np.asarray([r[f] for r in previous])-np.asarray([r[f] for r in current])))) for f in fields}
assert errors['state']<1e-12 and max(errors.values())<1e-6,errors
report=dict(passed=True,previous_wall_s=before,current_wall_s=after,speedup=before/after,samples=48,simulated_s=.96,compute_realtime_factor=.96/after,max_errors=errors)
(ROOT/'results/phase2_speed_comparison.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
