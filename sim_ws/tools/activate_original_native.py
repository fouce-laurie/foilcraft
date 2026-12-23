"""Activate only this machine's validated original Coder RHS; no fast integrator."""
from pathlib import Path
import hashlib, json, shutil
BASE=Path(__file__).resolve().parents[1]
project=BASE/'native/auv_model_v14';d=project/'stonefish_v14'
report=json.loads((d/'results/original_native_validation.json').read_text())
assert report['binary_sha256']==hashlib.sha256((d/'compat/v14_native_rhs.mex').read_bytes()).hexdigest()
assert report['reference_sha256']==hashlib.sha256((d/'compat/v14_phase2_reference_rhs.mex').read_bytes()).hexdigest()
assert report['passed'] and all(c['strict_bitwise_equal'] for c in report['cases'])
target=d/'compat/auv_rhs_numeric_v14_mex.mex'
temporary=target.with_suffix('.new.mex');shutil.copy2(d/'compat/v14_native_rhs.mex',temporary);temporary.replace(target)
paths=[]
for folder in ('model','accelerators','stonefish_v14/cpp','stonefish_v14/compat'):
    paths.extend(p for p in (project/folder).rglob('*') if p.is_file())
paths += [d/'results/original_native_validation.json',Path(__file__).resolve()]
files=[{'path':str(p.relative_to(project)) if p.is_relative_to(project) else str(p), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths]
# Octave fullfile does not treat absolute later components as a root. Keep
# activation records entirely relative to the deployment.
files=[f for f in files if not f['path'].startswith('/')]
(d/'runtime/native_sources.json').write_text(json.dumps({'files':files},indent=2))
print('Activated validated original RHS; batch integration requires its own validation record')
