"""Compare complete worker replies on isolated frozen state copies."""
from pathlib import Path
import copy
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import server
frozen = json.loads((ROOT / 'results' / os.environ.get('V14_REUSE_FROZEN', 'compute3_frozen_state.json')).read_text())
session = {key: frozen[key] for key in ('parameters', 'command', 'state', 'initial', 'time', 'dt')}
session['initial_transition'] = frozen['parameters']['transition']
session['disturbance'] = {key: frozen['disturbance'][key] for key in (
    'enabled', 'amplitude_N', 'period_s', 'origin_s')}


def physical(packet):
    value = copy.deepcopy(packet)
    value.pop('compute_optimization', None)
    value.pop('diagnostics_optimization', None)
    value.pop('redundancy_optimization', None)
    value.pop('diagnostic_reduction', None)
    value.pop('surface_quadrature', None)
    value['planar_water'].pop('execution', None)
    value['diagnostics'].pop('water_geometry_execution', None)
    value['diagnostics'].pop('compute_optimization', None)
    return value


def run(disabled):
    ipc = Path(tempfile.mkdtemp(prefix='compute-worker-', dir=ROOT / 'results'))
    env = dict(os.environ, V14_IPC_DIR=str(ipc),
               V14_DISABLE_COMPUTE_OPTIMIZATION='0',
               V14_DISABLE_DIAGNOSTICS_OPTIMIZATION='1' if disabled else '0',
               V14_DISABLE_REDUNDANCY_OPTIMIZATION='1' if disabled else '0',
               V14_DISABLE_DIAGNOSTIC_REDUCTION='1' if disabled else '0',
               V14_DISABLE_SURFACE_QUADRATURE='1' if disabled else '0')
    # Exercise the real coordinator's accept/history/pose output, in a sandbox
    # directory. Do not export assets, start a viewer or overwrite live files.
    server.ROOT = ipc
    (ipc / 'results').mkdir()
    model = server.Model.__new__(server.Model)
    model.lock = threading.RLock()
    model.parameters = copy.deepcopy(session['parameters'])
    model.meta = json.loads((ROOT / 'assets/geometry.json').read_text())
    model.viewer_enabled = False
    model.viewer = None
    model.history = []
    model.history_epoch = 0
    model.revision = 0
    model.running = False
    packets, timings = [], []
    with (ROOT / ('results/surface10_worker_' + ('reference' if disabled else 'candidate') + '.log')).open('w') as log:
        process = subprocess.Popen([str(ROOT / 'octave.sh'), '--eval',
                                    f"addpath('{ROOT}/matlab');v14_worker()"],
                                   cwd=ipc, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=log, text=True)

        def receive():
            for line in process.stdout:
                if line.startswith('@V14@'):
                    result = json.loads(line[5:])
                    assert not result['error'], result['error']
                    return result
            raise RuntimeError('Worker stopped; see its log')

        sequence = 0

        def rpc(action, **values):
            nonlocal sequence
            sequence += 1
            temporary = ipc / 'request.tmp'
            temporary.write_text(json.dumps(dict(id=sequence, action=action, **values)))
            temporary.replace(ipc / 'request.json')
            return receive()

        try:
            ready = receive()
            assert ready['native_rhs'] and ready['native_batch'] and ready['planar_water']['enabled']
            assert ready['compute_optimization']['enabled'] and ready['diagnostics_optimization']['enabled'] == (not disabled)
            assert ready['redundancy_optimization']['enabled'] == (not disabled)
            assert ready['diagnostic_reduction']['enabled'] == (not disabled)
            assert ready['surface_quadrature']['enabled'] == (not disabled)
            rpc('restore', **session)
            rpc('step', count=8)  # Warm the same path, then reset both copies.
            packets.append(rpc('restore', **session))
            model.accept(copy.deepcopy(packets[-1]))
            for index in range(8):
                start = time.monotonic()
                packet = rpc('step', count=8)
                model.accept(copy.deepcopy(packet))
                timings.append(time.monotonic() - start)
                packets.append(packet)
            command = copy.deepcopy(session['command'])
            command['main_flap_deg'] = [4., -2., 1., 0.]
            command['side_wing_rotation_deg'] = [2., -3.]
            packets.append(rpc('command', command=command))
            packets.append(rpc('step', count=8))
            packets.append(rpc('disturbance_off'))
            packets.append(rpc('step', count=8))
            packets.append(rpc('slosh_off'))
            packets.append(rpc('step', count=8))
        finally:
            if process.poll() is None:
                temporary = ipc / 'request.tmp'
                temporary.write_text(json.dumps(dict(id=999, action='quit')))
                temporary.replace(ipc / 'request.json')
            process.wait(timeout=15)
            assert process.returncode == 0, 'Worker did not release persistent buffers cleanly'
            shutil.rmtree(ipc)
    return packets, timings


reference, before = run(True)
candidate, after = run(False)
assert len(reference) == len(candidate)
for old, new in zip(reference, candidate):
    assert physical(old) == physical(new), 'Worker physical reply changed: ' + new['action']
    assert struct.pack(f'{len(old["state"])}d', *old['state']) == struct.pack(f'{len(new["state"])}d', *new['state'])
    for a, b in zip(old.get('samples', []), new.get('samples', [])):
        assert struct.pack(f'{len(a["state"])}d', *a['state']) == struct.pack(f'{len(b["state"])}d', *b['state'])

simulation_seconds = len(before) * 8 * session['dt']
report = dict(passed=True, full_physical_packets_identical=True,
              bitwise_states_and_samples_identical=True, replies=len(candidate),
              timed_samples=len(before) * 8, simulation_seconds=simulation_seconds,
              reference_seconds=before, candidate_seconds=after,
              reference_realtime_factor=simulation_seconds / sum(before),
              candidate_realtime_factor=simulation_seconds / sum(after),
              overall_speedup=sum(before) / sum(after),
              candidate_reuse=[p['compute_optimization'].get('execution') for p in candidate if p['action'] == 'step'],
              live_model_modified=False, coordinator_history_and_pose_output_included=True,
              stonefish_rendering_included=False,
              source_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in (
                  'matlab/v14_worker.m', 'server.py', 'runtime/surface_quadrature_sources.json')})
(ROOT / 'results' / os.environ.get('V14_REUSE_REPORT', 'surface10_worker_validation.json')).write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
