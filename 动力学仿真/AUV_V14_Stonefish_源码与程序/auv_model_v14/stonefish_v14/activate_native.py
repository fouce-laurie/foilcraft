"""Enable only the numerical source matching V14's own Coder manifest."""
from pathlib import Path
import hashlib,json,shutil
from scipy.io import loadmat
ROOT=Path(__file__).resolve().parent;project=ROOT.parent
report=json.loads((ROOT/'results/native_validation.json').read_text());assert report['passed']
assert report['binary_sha256']==hashlib.sha256((ROOT/'compat/v14_native_rhs.mex').read_bytes()).hexdigest(),'RHS validation belongs to another binary'
precision=json.loads((ROOT/'results/phase3_o3_precision.json').read_text())
assert precision['passed'] and precision['rhs_bitwise_equal'] and precision['rhs_sha256']==report['binary_sha256'],'RHS exact precision validation belongs to another binary'
manifest=loadmat(project/'accelerators/compiled_kernel_manifest.mat',struct_as_record=False,squeeze_me=True)['manifest']
e=manifest.auv_rhs_numeric_v14_mex
paths=[]
for p,c in zip(e.paths.ravel(),e.contents.ravel()):
    p=str(p);actual=(project/p).read_text();assert actual==str(c).replace('\r\n','\n'),f'Stale Coder source: {p}'
    paths.append(p)
paths += [str(p.relative_to(project)) for p in (project/'accelerators/generated_v14_rhs/build_rhs').glob('*') if p.suffix in ('.h','.cpp')]
paths += [str(p.relative_to(project)) for p in (ROOT/'cpp/octave_coder').glob('*')]
paths += ['stonefish_v14/cpp/native_qhull.hpp','stonefish_v14/cpp/native_rhs_mex.cpp','stonefish_v14/build_native.py','stonefish_v14/build_exact_cache.py','stonefish_v14/compat/v14_native_rhs.mex','stonefish_v14/results/native_validation.json','stonefish_v14/results/phase3_o3_precision.json']
files=[dict(path=p,sha256=hashlib.sha256((project/p).read_bytes()).hexdigest()) for p in paths]
temporary=ROOT/'compat/auv_rhs_numeric_v14_mex.new.mex'
shutil.copy2(ROOT/'compat/v14_native_rhs.mex',temporary)
temporary.replace(ROOT/'compat/auv_rhs_numeric_v14_mex.mex')
files.append(dict(path='stonefish_v14/compat/auv_rhs_numeric_v14_mex.mex',sha256=hashlib.sha256((ROOT/'compat/auv_rhs_numeric_v14_mex.mex').read_bytes()).hexdigest()))
(ROOT/'runtime/native_sources.json').write_text(json.dumps(dict(files=files),indent=2))
print('Enabled validated V14 RHS; checked',len(files),'source/binary hashes')
