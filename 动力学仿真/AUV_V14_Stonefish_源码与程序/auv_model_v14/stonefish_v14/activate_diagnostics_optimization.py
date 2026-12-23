"""Bind the separately compared diagnostic optimization to the running entry."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
batch = ROOT / 'results/diag4_validation.json'
points = ROOT / 'results/diag4_points_validation.json'
b = json.loads(batch.read_text())
p = json.loads(points.read_text())
assert b['passed'] and len(b['scenarios']) == 21
assert all(all(s[k] for k in ('bitwise_state_equal', 'all_samples_equal', 'physical_diagnostics_equal')) for s in b['scenarios'])
assert p['passed'] and p['cases'] >= 576 and p['table_configurations'] >= 8
paths = [ROOT / name for name in (
    'build_diagnostics_optimization.py', 'cpp/foil_point_mex.cpp', 'compat/v14_diag_foil_points.mex',
    'matlab/v14_diagnostics_ready.m', 'matlab/v14_worker.m',
    'matlab/validate_diagnostic_points.m', 'matlab/validate_diagnostics_optimization.m',
    'runtime/compute_optimization_sources.json')]
assert (ROOT / 'compat/v14_diag_foil_points.mex').stat().st_mtime_ns <= min(batch.stat().st_mtime_ns, points.stat().st_mtime_ns)
derived = sorted(ROOT.glob('matlab/v14_diag_*.m'))
assert len(derived) == 6
for path in derived:
    assert path.stat().st_mtime_ns <= batch.stat().st_mtime_ns
paths += derived + [batch, points]
manifest = dict(enabled=True, method='batched_original_side_foil_points_with_exact_table_cache',
                original_kernels_replaced=False,
                files=[dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT / 'runtime/diagnostics_optimization_sources.json').write_text(json.dumps(manifest, indent=2))
print('Diagnostic point batching enabled with separate comparison records')
