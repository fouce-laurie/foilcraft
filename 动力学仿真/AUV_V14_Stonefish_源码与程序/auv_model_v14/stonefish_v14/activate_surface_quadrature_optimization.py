"""Enable complete side-foil geometry/force reuse after exact comparisons."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
reports = [ROOT / 'results' / name for name in (
    'surface10_points_validation.json', 'surface10_validation.json',
    'surface10_surface_validation.json', 'surface10_peak_validation.json')]
points = json.loads(reports[0].read_text())
assert points['passed'] and points['cases'] >= 600 and points['all_points_weights_and_wet_bits_equal']
assert points['full_grid_cases'] >= 400 and points['cache_hits'] >= 400
for path in reports[1:]:
    data = json.loads(path.read_text())
    assert data['passed'] and len(data['scenarios']) == 27
    assert all(all(s[k] for k in ('bitwise_state_equal', 'all_samples_equal', 'physical_diagnostics_equal')) for s in data['scenarios'])
paths = [ROOT / name for name in (
    'build_surface_quadrature_optimization.py', 'build_foil_result_cache.py',
    'matlab/v14_surface_ready.m', 'matlab/v14_worker.m',
    'matlab/validate_surface_rule_points.m', 'matlab/validate_surface_quadrature_optimization.m',
    'tests/build_surface_rule_check.py', 'runtime/diagnostic_reduction_sources.json')]
for suffix in ('', 'forced_', 'slosh_'):
    for path in (ROOT / 'compat' / ('v14_surface_' + suffix + 'step.mex'),
                 ROOT / 'matlab' / ('v14_surface_' + suffix + 'fast_batch.m')):
        assert path.stat().st_mtime_ns <= min(p.stat().st_mtime_ns for p in reports), 'Candidate changed after comparisons'
        paths.append(path)
paths += reports
manifest = dict(enabled=True, method='exact_complete_side_surface_and_force_input_reuse',
                original_kernels_replaced=False, point_rule_and_float_values_preserved=True,
                surface_cache_entries=16, force_cache_entries=8,
                files=[dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT / 'runtime/surface_quadrature_sources.json').write_text(json.dumps(manifest, indent=2))
print('Complete side-foil geometry/force reuse enabled after exact comparisons')
