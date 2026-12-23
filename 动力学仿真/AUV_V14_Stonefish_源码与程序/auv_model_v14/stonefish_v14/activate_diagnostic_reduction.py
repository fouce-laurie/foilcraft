"""Enable complete point diagnostics inside the native batch boundary."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
reports = [ROOT / 'results' / name for name in (
    'reduce7_points_validation.json', 'reduce7_validation.json',
    'reduce7_surface_validation.json', 'reduce7_peak_validation.json')]
points = json.loads(reports[0].read_text())
assert points['passed'] and points['cases'] >= 576 and points['reductions_equal']
for path in reports[1:]:
    data = json.loads(path.read_text())
    assert data['passed'] and len(data['scenarios']) == 27
    assert all(all(s[k] for k in ('bitwise_state_equal', 'all_samples_equal', 'physical_diagnostics_equal')) for s in data['scenarios'])
paths = [ROOT / name for name in (
    'build_diagnostic_reduction.py', 'cpp/foil_point_mex.cpp', 'compat/v14_reduce_foil_points.mex',
    'matlab/v14_reduction_ready.m', 'matlab/v14_worker.m',
    'matlab/validate_diagnostic_reduction_points.m', 'matlab/validate_diagnostic_reduction.m',
    'runtime/redundancy_optimization_sources.json')]
derived = sorted(ROOT.glob('matlab/v14_reduce_*.m'))
assert len(derived) == 6
for path in derived + [ROOT / 'compat/v14_reduce_foil_points.mex']:
    assert path.stat().st_mtime_ns <= min(p.stat().st_mtime_ns for p in reports), 'Candidate changed after comparisons'
paths += derived + reports
manifest = dict(enabled=True, method='native_side_foil_geometry_and_sequential_diagnostic_reduction',
                original_kernels_replaced=False, point_rule_and_reduction_order_preserved=True,
                files=[dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT / 'runtime/diagnostic_reduction_sources.json').write_text(json.dumps(manifest, indent=2))
print('Native diagnostic geometry and reduction enabled after complete physical comparisons')
