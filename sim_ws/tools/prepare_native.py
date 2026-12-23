#!/usr/bin/env python3
"""Prepare a host-native deployment without changing the reference project."""
from pathlib import Path
import hashlib, json, platform, shutil
BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / '动力学仿真/AUV_V14_Stonefish_源码与程序/auv_model_v14'
TARGET = BASE / 'sim_ws/native/auv_model_v14'
if TARGET.exists():
    raise SystemExit('Deployment already exists; preserve results and use build_native.sh to rebuild.')

def ignore(folder, names):
    return [n for n in names if n in {'build', 'runtime', 'results', '__pycache__'} or n.endswith(('.mex', '.mexa64', '.mexw64', '.o', '.so', '.pyc'))]
shutil.copytree(SOURCE, TARGET, ignore=ignore)
d = TARGET / 'stonefish_v14'
for name in ('build', 'runtime', 'results'):
    (d / name).mkdir(exist_ok=True)
(d / 'runtime/octave').symlink_to(BASE / 'sim_ws/native/octave', target_is_directory=True)
# Only deployment glue changes. All model/, accelerators/, gui/ and data/ stay byte-identical.
for name in ('build_native.py', 'build_leaves.py'):
    p = d / name
    p.write_text(p.read_text().replace('aarch64-linux-gnu', 'x86_64-linux-gnu').replace('-mcpu=native', '-march=native'))
p = d / 'server.py'
p.write_text(p.read_text().replace('/home/nvidia/Documents/Codex/2026-10-27/bang/outputs/stonefish', '/usr/local').replace('aarch64-linux-gnu', 'x86_64-linux-gnu'))
p = d / 'octave.sh'
p.write_text(p.read_text().replace('aarch64-linux-gnu', 'x86_64-linux-gnu'))
# Do not import activation records or test reports belonging to ARM binaries.
files = {}
for folder in ('model', 'accelerators', 'gui', 'data'):
    for p in (TARGET / folder).rglob('*'):
        if p.is_file():
            rel = p.relative_to(TARGET)
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            assert digest == hashlib.sha256((SOURCE / rel).read_bytes()).hexdigest()
            files[str(rel)] = digest
(BASE / 'sim_ws/native/source_manifest.json').write_text(json.dumps({'source': str(SOURCE), 'architecture': platform.machine(), 'files': files}, indent=2))
print('Prepared original V14; unchanged source/data files:', len(files))

# User-authorized buoyancy data: same STL SHA256, original MATLAB table.
lookup = BASE / 'auv_model_v8/data/buoyancy_lookup.mat'
shutil.copy2(lookup, TARGET / 'data/buoyancy_lookup.mat')
shutil.copy2(lookup, d / 'runtime/buoyancy_lookup_octave.mat')
(BASE / 'sim_ws/native/buoyancy_provenance.json').write_text(json.dumps({'source': str(lookup), 'sha256': hashlib.sha256(lookup.read_bytes()).hexdigest(), 'method': 'original_V14_lookup_with_original_STL_outside_domain'}, indent=2))

# Local Stonefish 1.6 lacks the deployment's optional thread-count setter.
p = d / 'cpp/viewer.cpp'
p.write_text(p.read_text().replace('app.setMaxPhysicsThreads(2);', ''))
p = d / 'server.py'
p.write_text(p.read_text().replace("    model=Model(viewer=not args.no_viewer);", "    os.environ['V14_CONTROL_PORT']=str(args.port)\n    model=Model(viewer=not args.no_viewer);"))
