"""Activate independently compared mass arithmetic and persistent workspaces."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
reports = [ROOT / 'results' / name for name in (
    'mass5_validation.json', 'mass5_surface_validation.json',
    'workspace6_validation.json', 'workspace6_surface_validation.json',
    'workspace6_lifetime_validation.json')]
for path in reports[:4]:
    report = json.loads(path.read_text())
    assert report['passed'] and len(report['scenarios']) == 27
    assert all(all(s[k] for k in ('bitwise_state_equal', 'all_samples_equal', 'physical_diagnostics_equal')) for s in report['scenarios'])
lifetime = json.loads(reports[4].read_text())
assert lifetime['passed'] and lifetime['calls'] >= 60 and lifetime['unload_reload_comparisons'] >= 3
paths = [ROOT / name for name in (
    'build_added_mass_optimization.py', 'build_workspace_optimization.py',
    'matlab/v14_redundancy_ready.m', 'matlab/v14_worker.m',
    'matlab/validate_added_mass_optimization.m', 'matlab/validate_workspace_optimization.m',
    'matlab/validate_workspace_lifetime.m', 'runtime/diagnostics_optimization_sources.json')]
for suffix in ('', 'forced_', 'slosh_'):
    source = ROOT / 'matlab' / ('v14_workspace_' + suffix + 'fast_batch.m')
    binary = ROOT / 'compat' / ('v14_workspace_' + suffix + 'step.mex')
    assert max(source.stat().st_mtime_ns, binary.stat().st_mtime_ns) <= min(p.stat().st_mtime_ns for p in reports[2:])
    destination = ROOT / 'matlab' / ('v14_redundancy_' + suffix + 'fast_batch.m')
    code = source.read_text().replace('=v14_workspace_' + suffix + 'fast_batch(', '=v14_redundancy_' + suffix + 'fast_batch(', 1)
    if not destination.exists() or destination.read_text() != code:
        destination.write_text(code)
    paths += [source, binary, destination]
paths += reports
manifest = dict(enabled=True, method='exact_diagonal_mass_products_and_persistent_foil_workspace',
                original_kernels_replaced=False, scratch_arrays=66,
                files=[dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()) for path in paths])
(ROOT / 'runtime/redundancy_optimization_sources.json').write_text(json.dumps(manifest, indent=2))
print('Mass arithmetic and persistent foil workspaces enabled after numerical and lifetime checks')
