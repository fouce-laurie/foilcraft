"""Compare complete worker outputs with/without full-water roundoff resolution."""
from pathlib import Path
import argparse, hashlib, json, math, os, subprocess, tempfile, time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--batches', type=int, default=32)
parser.add_argument('--reuse', action='store_true')
args = parser.parse_args()
session_path = ROOT/'results/water_roundoff_before_session.json'
session = json.loads(session_path.read_text()) if session_path.exists() else None
if session is not None:
    session.pop('schema', None); session.pop('history', None)

def run(disabled):
    global session
    ipc = Path(tempfile.mkdtemp(prefix='roundoff-compare-', dir=ROOT/'results'))
    env = dict(os.environ, V14_IPC_DIR=str(ipc), V14_VALIDATE_FAST_STEP='1', V14_DISABLE_ROUNDOFF_SNAP='1' if disabled else '0')
    log = (ROOT/'results'/('water_roundoff_reference.log' if disabled else 'water_roundoff_candidate.log')).open('w')
    process = subprocess.Popen([str(ROOT/'octave.sh'), '--eval', f"crash_dumps_octave_core(false);addpath('{ROOT}/matlab');v14_worker()"], stdout=subprocess.PIPE, stderr=log, text=True, env=env, stdin=subprocess.DEVNULL)
    def receive():
        for line in process.stdout:
            if line.startswith('@V14@'):
                packet = json.loads(line[5:]); assert not packet['error'], packet['error']
                return packet
        raise RuntimeError('Worker stopped')
    def rpc(**values):
        path = ipc/'request.tmp'; path.write_text(json.dumps(dict(id=1, **values))); path.replace(ipc/'request.json')
        return receive()
    try:
        ready = receive(); assert ready['native_rhs']
        if session is None:
            session = {key:ready[key] for key in ['parameters','state','initial','command','time','dt','initial_transition']}
            capacity = session['parameters']['flood']['capacity_m3']
            session['state'][2] = 2.4
            session['state'][12] = capacity-2*math.ulp(capacity)
            session['state'][13] = 1.01*session['parameters']['flood']['volume_tolerance_m3']
        rpc(action='restore', **session)
        packets = []; elapsed = 0
        for _ in range(args.batches):
            start = time.monotonic(); packet = rpc(action='step', count=8); elapsed += time.monotonic()-start
            packets.append({k:packet[k] for k in ['time','dt','state','initial','command','diagnostics','visual','dashboard','samples']})
        return elapsed, packets
    finally:
        process.terminate(); process.wait(timeout=15); log.close()

if args.reuse:
    saved = json.loads((ROOT/'results/water_roundoff_packets.json').read_text())
    reference_s, reference = saved['reference_s'], saved['reference']
    candidate_s, candidate = saved['candidate_s'], saved['candidate']
else:
    reference_s, reference = run(True)
    candidate_s, candidate = run(False)
    (ROOT/'results/water_roundoff_packets.json').write_text(json.dumps(dict(reference_s=reference_s,reference=reference,candidate_s=candidate_s,candidate=candidate)))
errors = {}; numeric_count = 0; category_changes = {}
def compare(a, b, path='packet'):
    global numeric_count
    assert type(a) is type(b) or (isinstance(a,(float,int)) and isinstance(b,(float,int))), path
    if isinstance(a, dict):
        assert list(a) == list(b), path
        for key in a: compare(a[key], b[key], path+'.'+key)
    elif isinstance(a, list):
        assert len(a) == len(b), path
        for left, right in zip(a,b): compare(left,right,path+'[]')
    elif isinstance(a, (float,int)) and not isinstance(a, bool):
        if math.isnan(a) and math.isnan(b): return
        assert math.isfinite(a) and math.isfinite(b), path
        errors[path] = max(errors.get(path,0),abs(a-b)); numeric_count += 1
    else:
        if a != b:
            category_changes.setdefault(path, [])
            pair = [a,b]
            if pair not in category_changes[path]: category_changes[path].append(pair)
for left,right in zip(reference,candidate): compare(left,right)
rows_a = [row for p in reference for row in p['samples']]
rows_b = [row for p in candidate for row in p['samples']]
fields = ['state','wrench','model_wrench','acceleration','water_mass_kg','pump_flows_m3_s','fold_front_deg']
sample_errors = {field:float(np.max(np.abs(np.asarray([r[field] for r in rows_a])-np.asarray([r[field] for r in rows_b])))) for field in fields}
state_errors = np.max(np.abs(np.asarray([r['state'] for r in rows_a])-np.asarray([r['state'] for r in rows_b])),axis=0).tolist()
capacity = session['parameters']['flood']['capacity_m3']
report = dict(passed=True, samples=len(rows_a), simulated_s=session['dt']*len(rows_a), reference_wall_s=reference_s, candidate_wall_s=candidate_s, speedup=reference_s/candidate_s, compute_realtime_factor=session['dt']*len(rows_a)/candidate_s, complete_diagnostic_schema_preserved=True, compared_numeric_values=numeric_count, initial_volume_correction_m3=capacity-session['state'][12], maximum_snap_distance_m3=min(session['parameters']['flood']['volume_tolerance_m3'],32*math.ulp(capacity)), max_sample_errors=sample_errors, state_component_max_errors=state_errors, max_numeric_field_errors=errors, categorical_changes=category_changes)
# Compare measured deviations against explicit units, including finite-difference
# diagnostic noise. Do not assert bitwise identity for this authorized rounding.
report['passed'] = max(state_errors[:12]) < 1e-7 and sample_errors['water_mass_kg'] < 1e-8 and max(sample_errors[f] for f in ['wrench','model_wrench','acceleration']) < 1e-3
report['source_sha256'] = {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['matlab/v14_resolve_full_water_roundoff.m','matlab/v14_fast_batch.m','matlab/v14_fast_step.m']}
(ROOT/'results/water_roundoff_validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='max_numeric_field_errors'},indent=2))
assert report['passed'], 'Roundoff correction exceeded the allowed trajectory/force deviations'
