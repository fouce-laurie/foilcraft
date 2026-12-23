from pathlib import Path
import hashlib,json,shutil
import numpy as np
from scipy.io import loadmat
ROOT=Path(__file__).resolve().parent;project=ROOT.parent
assert json.loads((ROOT/'results/leaves_validation.json').read_text())['passed']
assert json.loads((ROOT/'results/fast_step_validation.json').read_text())['passed']
assert json.loads((ROOT/'results/phase2_validation.json').read_text())['passed']
assert json.loads((ROOT/'results/phase3_o3_precision.json').read_text())['passed']
precision=json.loads((ROOT/'results/phase3_o3_precision.json').read_text())
assert precision['bitwise_equal'] and precision['candidate_sha256']==hashlib.sha256((ROOT/'compat/v14_native_step.mex').read_bytes()).hexdigest(),'Step precision validation belongs to another binary'
roundoff=json.loads((ROOT/'results/water_roundoff_validation.json').read_text())
assert roundoff['passed'],'Full-water roundoff trajectory validation failed'
assert json.loads((ROOT/'results/water_roundoff_limits.json').read_text())['passed']
assert json.loads((ROOT/'results/water_roundoff_regression.json').read_text())['passed']
for path,expected in roundoff['source_sha256'].items():
 assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,'Roundoff validation belongs to another source'
reuse=json.loads((ROOT/'results/worker_packet_reuse_validation.json').read_text())
assert reuse['passed'] and reuse['full_worker_packets_identical']
assert json.loads((ROOT/'results/json_stream_validation.json').read_text())['passed']
for path,expected in reuse['source_sha256'].items():
 assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,'Diagnostic/transport validation belongs to another source'
original=loadmat(project/'accelerators/compiled_kernel_manifest.mat',struct_as_record=False,squeeze_me=True)['manifest']
modules=[('auv_main_diagnostics_v14_mex','v14_main_diagnostics','accelerators/generated_v14_diagnostics/build_main_detail'),('auv_struts_v14_mex','v14_struts','accelerators/generated_v14/build_struts'),('auv_flood_geometry_v14_mex','v14_flood_geometry','accelerators/generated_v14_equivalent/build_water')]
entries=[]
for name,binary,source in modules:
 entry=getattr(original,name)
 paths=[]
 for p,c in zip(np.atleast_1d(entry.paths).ravel(),np.atleast_1d(entry.contents).ravel()):
  p=str(p);assert (project/p).read_text()==str(c).replace('\r\n','\n'),f'Stale Coder leaf {p}';paths.append(p)
 paths += [str(p.relative_to(project)) for p in (project/source).glob('*') if p.suffix in ('.h','.cpp')]
 paths += ['stonefish_v14/cpp/native_qhull.hpp','stonefish_v14/build_leaves.py',*['stonefish_v14/cpp/octave_coder/'+p.name for p in (ROOT/'cpp/octave_coder').glob('*')]]
 temporary=ROOT/'compat'/(name+'.new.mex')
 shutil.copy2(ROOT/'compat'/(binary+'.mex'),temporary)
 temporary.replace(ROOT/'compat'/(name+'.mex'))
 paths += ['stonefish_v14/compat/'+binary+'.mex','stonefish_v14/compat/'+name+'.mex']
 entries.append(dict(name=name,binary_path='stonefish_v14/compat/'+name+'.mex',files=[dict(path=p,sha256=hashlib.sha256((project/p).read_bytes()).hexdigest()) for p in paths]))
paths=['model/auv_integrate_rk4.m','model/auv_fold_motion.m','model/auv_lookup_buoyancy.m','model/auv_rhs_geometric_environment.m','model/auv_lookup_cubic_height.m','stonefish_v14/cpp/native_trace.hpp','stonefish_v14/cpp/native_lookup.hpp','stonefish_v14/cpp/native_step_mex.cpp','stonefish_v14/compat/v14_native_step.mex','stonefish_v14/matlab/v14_fast_step.m','stonefish_v14/build_native.py','stonefish_v14/results/fast_step_validation.json']
paths += ['model/auv_dynamics_rhs.m','model/auv_force_moment.m','model/forces/auv_force_side_wings.m',
 'stonefish_v14/build_snapshot.py','stonefish_v14/build_diagnostics.py','stonefish_v14/cpp/foil_point_mex.cpp',
 'stonefish_v14/compat/v14_foil_point.mex','stonefish_v14/matlab/v14_fast_batch.m',
 'stonefish_v14/matlab/v14_rhs_diagnostics.m','stonefish_v14/matlab/v14_force_moment.m','stonefish_v14/matlab/v14_side_wings.m',
 'stonefish_v14/results/phase2_validation.json']
paths += ['stonefish_v14/build_exact_cache.py','stonefish_v14/results/phase3_o3_precision.json']
paths += ['stonefish_v14/matlab/v14_resolve_full_water_roundoff.m','stonefish_v14/results/water_roundoff_validation.json','stonefish_v14/results/water_roundoff_limits.json','stonefish_v14/results/water_roundoff_regression.json']
paths += ['stonefish_v14/matlab/v14_retained_diagnostics.m','stonefish_v14/matlab/v14_cabin_retained_diagnostics.m','stonefish_v14/cpp/json_bridge.cpp','stonefish_v14/cpp/json_stream.hpp','stonefish_v14/compat/jsonencode.mex','stonefish_v14/results/worker_packet_reuse_validation.json','stonefish_v14/results/json_stream_validation.json']
paths += ['model/forces/auv_force_retained_water.m','model/auv_cabin_retained_model.m']
(ROOT/'runtime/performance_sources.json').write_text(json.dumps(dict(entries=entries,step_files=[dict(path=p,sha256=hashlib.sha256((project/p).read_bytes()).hexdigest()) for p in paths]),indent=2))
print('Validated performance kernels activated')
