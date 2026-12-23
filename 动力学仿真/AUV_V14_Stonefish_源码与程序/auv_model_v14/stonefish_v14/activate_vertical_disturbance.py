"""Register built forcing modules, explicitly without claiming numerical tests."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def fingerprint(paths):
    return [dict(path=str(path.relative_to(ROOT)),
                 sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            for path in sorted(set(paths))]


helpers = [*ROOT.glob('matlab/v14_disturbance_*.m'),
           ROOT/'matlab/v14_apply_vertical_disturbance.m',
           ROOT/'matlab/v14_vertical_disturbance_ready.m',
           ROOT/'matlab/v14_forced_fast_batch.m']
paths = [ROOT/'cpp/vertical_disturbance.hpp', ROOT/'cpp/slosh_demo.hpp',
         ROOT/'cpp/native_step_mex.cpp', ROOT/'build_vertical_disturbance.py',
         ROOT/'compat/v14_forced_step.mex', *helpers]
metadata = dict(validation_status='not_run_user_requested',
                numerical_tests_run=False, amplitude_N=600, period_s=1,
                frame='NED_down', waveform='sine', files=fingerprint(paths))
(ROOT/'runtime/vertical_disturbance_sources.json').write_text(
    json.dumps(metadata, indent=2))

# The coupled integrator was rebuilt to accept the same stage-wise force.
# Keep earlier reports as historical artifacts, never relabel them as tests of
# this build. This checksum manifest authorizes only the actual installed files.
slosh_path = ROOT/'runtime/slosh_sources.json'
if slosh_path.exists():
    slosh = json.loads(slosh_path.read_text())
    current = [ROOT/entry['path'] for entry in slosh['files']]
    slosh['files'] = fingerprint([*current, ROOT/'cpp/vertical_disturbance.hpp',
                                  *helpers])
    slosh['validation_status'] = 'vertical_force_extension_not_tested_user_requested'
    slosh['vertical_force_numerical_tests_run'] = False
    slosh_path.write_text(json.dumps(slosh, indent=2))
print('Built vertical sine force installed; numerical tests skipped as requested')
