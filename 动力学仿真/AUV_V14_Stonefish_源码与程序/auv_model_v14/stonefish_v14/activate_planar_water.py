"""Activate separate planar geometry builds after their own comparisons."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parent
geometry=ROOT/'results/planar_water_geometry_validation.json'
batch=ROOT/'results/planar_water_batch_validation.json'
g=json.loads(geometry.read_text());b=json.loads(batch.read_text())
assert g['passed'] and g['planar_cases']>=400 and g['fallback_cases']>=8
assert b['passed'] and len(b['scenarios'])==12
paths=[ROOT/'cpp/planar_water.hpp',ROOT/'build_planar_water.py',
       ROOT/'matlab/v14_planar_water_ready.m',ROOT/'matlab/v14_worker.m',
       ROOT/'runtime/native_sources.json',ROOT/'runtime/performance_sources.json',
       geometry,batch]
for name in ('v14_planar_step','v14_planar_forced_step','v14_planar_slosh_step'):
    path=ROOT/'compat'/(name+'.mex')
    assert path.stat().st_mtime_ns<=batch.stat().st_mtime_ns, 'Candidate changed after batch comparisons'
    paths.append(path)
paths+=list(ROOT.glob('matlab/v14_planar*fast_batch.m'))
assert len(list(ROOT.glob('matlab/v14_planar*fast_batch.m')))==3
manifest=dict(enabled=True,method='analytic_xz_cross_section_with_exact_3d_fallback',
              reference_binaries_replaced=False,
              files=[dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT/'runtime/planar_water_sources.json').write_text(json.dumps(manifest,indent=2))
print('Planar water enabled with separate comparison records; reference validation manifests preserved')
