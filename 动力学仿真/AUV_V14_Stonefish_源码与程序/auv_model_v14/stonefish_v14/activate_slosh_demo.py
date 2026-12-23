"""Enable only the tested uncalibrated demo, independently of base kernels."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
energy=json.loads((ROOT/'results/slosh_energy_validation.json').read_text());trajectory=json.loads((ROOT/'results/slosh_demo_validation.json').read_text())
assert energy['passed'] and trajectory['passed'] and trajectory['uncalibrated_demo']
for path,expected in energy['source_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected
for name,expected in trajectory['binary_sha256'].items():assert hashlib.sha256((ROOT/'compat'/(name+'.mex')).read_bytes()).hexdigest()==expected
paths=[ROOT/'cpp/vertical_disturbance.hpp',ROOT/'cpp/slosh_demo.hpp',ROOT/'cpp/slosh_couple_mex.cpp',ROOT/'cpp/native_step_mex.cpp',ROOT/'build_slosh_demo.py',ROOT/'compat/v14_slosh_step.mex',ROOT/'compat/v14_slosh_couple.mex',ROOT/'results/slosh_energy_validation.json',ROOT/'results/slosh_demo_validation.json',*sorted((ROOT/'matlab').glob('v14_slosh_*.m'))]
files=[dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths]
(ROOT/'runtime/slosh_sources.json').write_text(json.dumps(dict(uncalibrated_demo=True,files=files),indent=2))
print('Validated uncalibrated slosh demo enabled; original dynamics binaries unchanged')
