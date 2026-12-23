"""Build separate planar-water integrators, preserving all reference binaries."""
from pathlib import Path
import os,re,subprocess,shutil,sys

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/planar_water'
OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT.parent/'accelerators/generated_v14_rhs/build_rhs'

# Add one guarded entry to a build copy of the original 3D leaf.
code=(SOURCE/'auv_flood_geometry.cpp').read_text()
pattern=r'(real_T auv_flood_geometry\([^;]*?\)\s*\{)'
code,count=re.subn(pattern,lambda m:m[1]+'''
  double planar_volume;
  if(v14_planar_water::geometry(d,normal,volume,planar_volume,b_first,b_second,cut)){
    ++v14_planar_water::calls[0];return planar_volume;
  }
  ++v14_planar_water::calls[1];
''',code,count=1,flags=re.S)
assert count==1
code=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+str(SOURCE/m[1])+'"' if (SOURCE/m[1]).exists() else m[0],code)
geometry=OUT/'auv_flood_geometry_planar.cpp'
geometry.write_text('#include "planar_water.hpp"\n'+code)

def recipe(name):
    if name=='plain':
        return (ROOT/'build_native.py').read_text(),ROOT/'cpp/native_step_mex.cpp','v14_native_step',5
    builder=ROOT/('build_slosh_demo.py' if name=='slosh' else 'build_vertical_disturbance.py')
    text=builder.read_text();marker="subprocess.run(['python3',str(script)]"
    assert text.count(marker)==1
    ns={'__file__':str(builder),'__name__':'planar_build_recipe'}
    # Generate the existing, source-owned adapter recipe without building or
    # copying any of its standard binaries.
    exec(compile(text.split(marker)[0],str(builder),'exec'),ns)
    return ns['build'],ns['target'],'v14_slosh_step' if name=='slosh' else 'v14_forced_step',6 if name=='slosh' else 5

for name in (() if '--adapters-only' in sys.argv else ('plain','forced','slosh')):
    build,old_step,old_binary,outputs=recipe(name)
    binary='v14_planar_'+('step' if name=='plain' else name+'_step')
    folder=OUT/name;folder.mkdir(exist_ok=True)
    step=old_step.read_text().replace('#include <array>','#include <array>\n#include "planar_water.hpp"',1)
    step=step.replace('||nl>'+str(outputs)+')','||nl>'+str(outputs+1)+')',1)
    step=step.replace('v14_capture_enabled=false;\n if(v14_captured_snapshot)',
                      'v14_capture_enabled=false;v14_planar_water::calls.fill(0);\n if(v14_captured_snapshot)',1)
    end=step.rfind('\n}')
    step=step[:end]+f'''
 if(nl>{outputs}){{out[{outputs}]=mxCreateDoubleMatrix(2,1,mxREAL);for(int i=0;i<2;++i)mxGetPr(out[{outputs}])[i]=double(v14_planar_water::calls[i]);}}
'''+step[end:]
    target=folder/'step_mex.cpp';target.write_text(step)
    build=build.replace('ROOT=Path(__file__).resolve().parent','ROOT=Path('+repr(str(ROOT))+')')
    build=build.replace(repr(str(old_step)),repr(str(target))) if name!='plain' else build.replace("str(ROOT/'cpp/native_step_mex.cpp')",repr(str(target)))
    start=build.index("for name,extra in [(");end=build.index('\n target=args.output_dir',start)
    build=build[:start]+"for name,extra in [("+repr(binary)+",[objects[str(trace_source)],objects["+repr(str(target))+"]])]:"+build[end:]
    marker="digest=hashlib.sha256(' '.join(flags).encode())"
    assert marker in build
    build=build.replace(marker,"files=["+repr(str(geometry))+" if Path(f).name=='auv_flood_geometry.cpp' else f for f in files]\n"+marker)
    script=folder/'build.py';script.write_text(build)
    subprocess.run(['python3',str(script),'--output-dir',str(folder/'bin')],check=True,env=dict(os.environ,PYTHONPATH=str(ROOT)))
    temporary=ROOT/'compat'/(binary+'.new.mex')
    shutil.copy2(folder/'bin'/(binary+'.mex'),temporary);temporary.replace(ROOT/'compat'/(binary+'.mex'))

# Boundary adapters are derived from their unchanged reference counterparts.
for name,original,target in (
 ('plain','v14_fast_batch','v14_planar_fast_batch'),
 ('forced','v14_forced_fast_batch','v14_planar_forced_fast_batch'),
 ('slosh','v14_slosh_fast_batch','v14_planar_slosh_fast_batch')):
    code=(ROOT/'matlab'/(original+'.m')).read_text().replace('='+original+'(', '='+target+'(',1)
    old='v14_native_step' if name=='plain' else 'v14_'+name+'_step'
    new='v14_planar_step' if name=='plain' else 'v14_planar_'+name+'_step'
    # Replace the call only, retaining the original base-readiness checks.
    code=code.replace('snapshot,slosh]=v14_slosh_step(', 'snapshot,slosh,water_stats]='+new+'(') if name=='slosh' else code.replace('snapshot]='+old+'(', 'snapshot,water_stats]='+new+'(')
    first_line=code.index('\n');code=code[:first_line+1]+'preparation_at=tic;\n'+code[first_line+1:]
    call_start=code.index('[states,traces');call_end=code.index('\n',call_start)
    code=code[:call_start]+'preparation_seconds=toc(preparation_at);native_at=tic;\n'+code[call_start:call_end]+'\nnative_seconds=toc(native_at);diagnostics_at=tic;'+code[call_end:]
    code=code.replace('P.transition=Q.transition;', "d.water_geometry_execution=struct('method','planar_exact_with_3d_fallback','planar_calls',water_stats(1),'spatial_calls',water_stats(2),'preparation_seconds',preparation_seconds,'native_seconds',native_seconds,'diagnostics_seconds',toc(diagnostics_at));\nP.transition=Q.transition;")
    (ROOT/'matlab'/(target+'.m')).write_text(code)
print('Planar-water adapters generated' if '--adapters-only' in sys.argv else 'Separate planar-water integrators built; reference binaries preserved')

if '--adapters-only' not in sys.argv:
    subprocess.run(['g++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fPIC','-shared','-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),str(ROOT/'cpp/planar_water_geometry_mex.cpp'),'-o',str(ROOT/'compat/v14_planar_geometry.mex')],check=True)
