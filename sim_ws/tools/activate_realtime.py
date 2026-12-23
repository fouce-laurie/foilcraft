#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json,shutil
BASE=Path(__file__).resolve().parents[1];p=BASE/'native/auv_model_v14';d=p/'stonefish_v14'
args=argparse.ArgumentParser();args.add_argument('--leaves-only',action='store_true');opt=args.parse_args()
for name in ('leaves_validation.json','flood_leaf_validation.json'):
 assert json.loads((d/'results'/name).read_text())['passed']
def records(paths):
 return [{'path':str(f.relative_to(p)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in paths]
entries=[]
for alias,binary in (('auv_main_diagnostics_v14_mex','v14_main_diagnostics'),('auv_struts_v14_mex','v14_struts'),('auv_flood_geometry_v14_mex','v14_flood_geometry')):
 src=d/'compat'/f'{binary}.mex';target=d/'compat'/f'{alias}.mex';temporary=target.with_suffix('.new.mex');shutil.copy2(src,temporary);temporary.replace(target)
 paths=[src,target,*[f for f in (p/'accelerators').rglob('*') if f.is_file() and f.suffix in ('.cpp','.h','.m')]]
 entries.append({'name':alias,'binary_path':str(target.relative_to(p)),'files':records(paths)})
(d/'runtime/performance_sources.json').write_text(json.dumps({'entries':entries,'step_files':records([d/'compat/v14_native_step.mex',d/'matlab/v14_partial_native_batch.m'])},indent=2))
if not opt.leaves_only:
 report=json.loads((d/'results/partial_batch_validation.json').read_text());assert report['passed']
 assert report['binary_sha256']==hashlib.sha256((d/'compat/v14_native_step.mex').read_bytes()).hexdigest()
 paths=[d/'compat/v14_native_step.mex',d/'matlab/v14_partial_native_batch.m',d/'matlab/v14_partial_ready.m',d/'matlab/v14_worker.m',d/'cpp/native_lookup.hpp',d/'cpp/native_mesh_lookup.hpp',p/'accelerators/auv_exact_clip_mex.cpp',d/'results/partial_batch_validation.json',d/'runtime/performance_sources.json']
 if (d/'matlab/v14_ros_command.m').exists():paths.append(d/'matlab/v14_ros_command.m')
 if (d/'matlab/v14_realtime_diagnostics.m').exists():
  observation_report=d/'results/realtime_observation_validation.json'
  observation=json.loads(observation_report.read_text());assert observation['passed'] and len(observation['cases'])>=6
  for item in observation['files']:
   assert hashlib.sha256((d/'matlab'/item['name']).read_bytes()).hexdigest()==item['sha256'], 'Observation sources changed after equivalence validation'
  paths.extend([d/'matlab/v14_realtime_diagnostics.m',observation_report])
 paths += [f for f in (p/'model').rglob('*.m')]
 paths += [d/'matlab'/name for name in ('v14_rhs_diagnostics.m','v14_force_moment.m','v14_side_wings.m')]
 (d/'runtime/partial_sources.json').write_text(json.dumps({'enabled':True,'files':records(paths)},indent=2))
print('Activated validated diagnostic leaves'+(' and partial-table native batch.' if not opt.leaves_only else '.'))
