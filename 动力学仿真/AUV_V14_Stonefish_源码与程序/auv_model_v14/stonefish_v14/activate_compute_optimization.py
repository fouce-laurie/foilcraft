"""Activate exact wing quadrature reuse after comparisons with the planar path."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
report = ROOT / 'results/compute2_validation.json'
validation = json.loads(report.read_text())
quadrature_report = ROOT / 'results/compute2_quadrature_validation.json'
quadrature = json.loads(quadrature_report.read_text())
assert quadrature['passed'] and quadrature['all_output_bits_equal'] and quadrature['cases'] >= 1200
assert validation['passed'] and len(validation['scenarios']) == 18
for case in validation['scenarios']:
    assert all(case[key] for key in (
        'bitwise_state_equal', 'all_samples_equal', 'physical_diagnostics_equal'))
paths = [ROOT / name for name in (
    'build_compute_optimization.py', 'matlab/v14_compute_ready.m',
    'matlab/validate_compute_optimization.m', 'matlab/validate_compute_quadrature.m',
    'tests/build_compute_quadrature_check.py', 'matlab/v14_worker.m',
    'runtime/planar_water_sources.json', 'runtime/native_sources.json',
    'runtime/performance_sources.json')]
paths.append(report)
paths.append(quadrature_report)
for suffix in ('', 'forced_', 'slosh_'):
    binary = ROOT / 'compat' / ('v14_compute_' + suffix + 'step.mex')
    adapter = ROOT / 'matlab' / ('v14_compute_' + suffix + 'fast_batch.m')
    for path in (binary, adapter):
        assert path.stat().st_mtime_ns <= report.stat().st_mtime_ns, 'Candidate changed after comparisons'
        assert path.stat().st_mtime_ns <= quadrature_report.stat().st_mtime_ns, 'Candidate changed after quadrature comparisons'
        paths.append(path)
manifest = dict(enabled=True, method='bitwise_keyed_wing_quadrature_and_edge_power_reuse',
                cache_entries=16, reference_binaries_replaced=False,
                files=[dict(path=str(path.relative_to(ROOT)),
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT / 'runtime/compute_optimization_sources.json').write_text(json.dumps(manifest, indent=2))
print('Exact wing quadrature reuse enabled; reference integrators retained')
