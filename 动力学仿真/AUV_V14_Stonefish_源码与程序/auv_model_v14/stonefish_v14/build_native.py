from pathlib import Path
import subprocess,re,hashlib,runpy,argparse
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--optimization',choices=['O2','O3'],default='O3')
parser.add_argument('--cpu-native',action='store_true',default=True)
parser.add_argument('--generic-cpu',action='store_false',dest='cpu_native')
parser.add_argument('--lto',action='store_true',default=True)
parser.add_argument('--no-lto',action='store_false',dest='lto')
parser.add_argument('--cache',choices=['none','geometry','geometry-water'],default='geometry-water')
parser.add_argument('--output-dir',type=Path,default=ROOT/'compat')
args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
source=ROOT.parent/'accelerators/generated_v14_rhs/build_rhs'
files=[str(p) for p in source.glob('*.cpp') if not p.stem.endswith(('_initialize','_terminate'))]
command=['g++','-std=c++17','-'+args.optimization,'-fno-fast-math','-fno-associative-math','-ffp-contract=off','-fPIC','-shared','-Wl,-Bsymbolic','-fopenmp',
 '-I'+str(ROOT/'cpp/octave_coder'),'-I'+str(ROOT/'runtime/octave/usr/include'),'-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),'-I'+str(source),
 *files,str(ROOT/'cpp/native_rhs_mex.cpp'),'-L'+str(ROOT/'runtime/octave/usr/lib/aarch64-linux-gnu'),'-lqhull','-o',str(ROOT/'compat/v14_native_rhs.mex')]

# Add observation-only trace assignments to a build copy; preserve every
# numerical expression and all original source files.
trace_dir=ROOT/'build/step_trace';trace_dir.mkdir(parents=True,exist_ok=True)
runpy.run_path(str(ROOT/'build_snapshot.py'))
original=(source/'auv_rhs_numeric_compiled.cpp').read_text()
marker='  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);'
assert original.count(marker)==1
traced=original.replace('#include "auv_rhs_numeric_compiled.h"','#include "auv_rhs_numeric_compiled.h"\n#include "native_trace.hpp"\n#include "native_snapshot_generated.hpp"\n#include <array>')
# Cache only the unpacked static parameter value, never an evaluated context.
# Copy it into the state-local P before the original code updates motion/state.
unpack='  auv_rhs_unpack_parameters(parameters, P);'
assert traced.count(unpack)==1
traced=traced.replace(unpack,'''  static thread_local std::array<double,1728> packed_key;
  static thread_local tc_struct_T unpacked_parameters;
  static thread_local bool packed_ready=false;
  if(!packed_ready || std::memcmp(packed_key.data(),parameters,1728*sizeof(double))!=0){
    auv_rhs_unpack_parameters(parameters,unpacked_parameters);
    std::copy_n(parameters,1728,packed_key.begin());packed_ready=true;
  }
  P=unpacked_parameters;''')
trace_loop='    d = ((tau[i] + ((b_Pk[i] + d_expl_temp[i]) + d)) - d1) - a;'
assert traced.count(trace_loop)==1
traced=traced.replace(trace_loop,'    v14_sample_trace[6+i] = tau[i] + ((b_Pk[i] + d_expl_temp[i]) + d);\n'+trace_loop)
traced=traced.replace(marker,'  v14_capture_snapshot(P.evaluation.context,w,b_expl_temp,c_expl_temp);\n  for(int i=0;i<6;++i){v14_sample_trace[i]=tau[i];v14_sample_trace[12+i]=f_data[6+i];}\n  v14_sample_trace[18]=w.mass_kg;\n  v14_sample_trace[19]=b_expl_temp.pump_flows_m3_s[0];\n  v14_sample_trace[20]=b_expl_temp.pump_flows_m3_s[1];\n'+marker)
traced=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+str(source/m.group(1))+'"' if (source/m.group(1)).exists() else m.group(0),traced)
trace_source=trace_dir/'auv_rhs_numeric_compiled_trace.cpp';trace_source.write_text(traced)
# Compile the unchanged shared numerical units once for both MEX entry points.
cache=ROOT/'build/native_objects';cache.mkdir(parents=True,exist_ok=True)
flags=command[1:command.index(str(files[0]))]
flags=[f for f in flags if f not in ('-shared','-Wl,-Bsymbolic')]
flags += ['-I'+str(trace_dir),'-I'+str(ROOT/'cpp'),'-I'+str(ROOT.parent/'accelerators')]
headers=[*trace_dir.glob('*.hpp'),*source.glob('*.h'),*(ROOT/'cpp/octave_coder').glob('*.h'),*(ROOT/'cpp').glob('*.hpp')]
if args.cpu_native:flags+=['-mcpu=native']
if args.lto:flags+=['-flto=2','-fno-semantic-interposition']
if args.cache!='none':
 from build_exact_cache import generate
 cache_dir=ROOT/'build/exact_cache'
 names=['auv_geometry_compiled']
 if args.cache=='geometry-water':names+=['rhs_flood_mass_properties']
 replacements=generate(source,cache_dir,names)
 files=[replacements.get(f,f) for f in files]
 flags+=['-I'+str(cache_dir)];headers+=list(cache_dir.glob('*.hpp'))
digest=hashlib.sha256(' '.join(flags).encode())
for header in sorted(headers):digest.update(header.read_bytes())
common_digest=digest.digest()
def compile_one(path):
 path=Path(path);key=hashlib.sha256(common_digest+path.read_bytes()+str(path).encode()).hexdigest()[:16]
 obj=cache/(path.stem+'-'+key+'.o')
 if not obj.exists():subprocess.run(['g++',*flags,'-c',str(path),'-o',str(obj)],check=True)
 return str(obj)
paths=[*files,str(trace_source),str(ROOT/'cpp/native_rhs_mex.cpp'),str(ROOT/'cpp/native_step_mex.cpp')]
with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(paths,pool.map(compile_one,paths)))
common=[objects[f] for f in files if Path(f).name!='auv_rhs_numeric_compiled.cpp']
link=['g++','-shared','-fopenmp','-Wl,-Bsymbolic']
if args.lto:link+=['-'+args.optimization,'-flto=2']
for name,extra in [('v14_native_rhs',[objects[str(source/'auv_rhs_numeric_compiled.cpp')],objects[str(ROOT/'cpp/native_rhs_mex.cpp')]]),('v14_native_step',[objects[str(trace_source)],objects[str(ROOT/'cpp/native_step_mex.cpp')]])]:
 target=args.output_dir/(name+'.new.mex')
 subprocess.run([*link,*common,*extra,'-L'+str(ROOT/'runtime/octave/usr/lib/aarch64-linux-gnu'),'-lqhull','-o',str(target)],check=True)
 target.replace(args.output_dir/(name+'.mex'))
print('Native RHS and RK4 built',flush=True)
