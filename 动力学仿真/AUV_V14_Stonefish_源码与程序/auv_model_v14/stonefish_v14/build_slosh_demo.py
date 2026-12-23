"""Build an isolated coupled demo integrator; preserve original model binaries."""
from pathlib import Path
import runpy
ROOT=Path(__file__).resolve().parent
out=ROOT/'build/slosh_demo';out.mkdir(parents=True,exist_ok=True)
code=(ROOT/'cpp/native_step_mex.cpp').read_text()
code=code.replace('#include <array>','#include <array>\n#include "slosh_demo.hpp"\nthread_local double v14_slosh_water_center[3];')
code=code.replace('#include <array>','#include <array>\n#include "vertical_disturbance.hpp"')
code=code.replace('std::array<double,15>','std::array<double,17>')
code=code.replace('i<15','i<17')
code=code.replace('x[13]=z[14];','x[13]=z[14];for(int i=0;i<2;++i)x[14+i]=z[15+i];')
code=code.replace('if((nr!=10&&nr!=11)||nl<1||nl>5)','if((nr!=12&&nr!=13)||nl<1||nl>6)')
code=code.replace('counts[]={14,27','counts[]={16,27')
code=code.replace('double input[14]','double input[16]').replace('mxGetPr(in[0]),14,input','mxGetPr(in[0]),16,input')
code=code.replace('int count=nr==11?int(mxGetScalar(in[10])):1;','const double disabled_wave[4]={0,600,1,0};if(nr==13&&(!mxIsDouble(in[12])||mxGetNumberOfElements(in[12])!=4))mexErrMsgTxt("Vertical force ABI mismatch");const double* wave=nr==13?mxGetPr(in[12]):disabled_wave;const double* cfg=mxGetPr(in[11]);if(!mxIsDouble(in[11])||mxGetNumberOfElements(in[11])!=12)mexErrMsgTxt("Slosh configuration ABI mismatch");int count=int(mxGetScalar(in[10]));')
code=code.replace('(nr==11&&mxGetScalar(in[10])!=count)','(mxGetScalar(in[10])!=count)')
code=code.replace('mxCreateDoubleMatrix(14,count','mxCreateDoubleMatrix(16,count')
code=code.replace('for(int sample=0;sample<count;++sample){','if(nl>5)out[5]=mxCreateDoubleMatrix(28,count,mxREAL);\n for(int sample=0;sample<count;++sample){')
code=code.replace('z[14]=input[13];','z[14]=input[13];for(int i=0;i<2;++i)z[15+i]=input[14+i];')
code=code.replace('double x[14],values','double x[16],values').replace('double decoded[14]','double decoded[16]')
marker='State result;std::copy_n(f,3,result.begin());'
assert marker in code
code=code.replace(marker,'v14_vertical::apply(x,wave,absolute+time,M,f+6);auto coupled=v14_slosh::evaluate(x,cfg,v14_slosh_water_center,M,f+6);std::copy(coupled.acceleration.begin(),coupled.acceleration.end(),f+6);State result{};result[15]=coupled.active?x[15]:0;result[16]=coupled.qdd[0];std::copy_n(f,3,result.begin());')
code=code.replace('i<14;++i)if(!std::isfinite(decoded[i]))','i<16;++i)if(!std::isfinite(decoded[i]))')
marker='  v14_capture_enabled=false;\n  std::copy_n(v14_sample_trace,21'
assert marker in code
code=code.replace(marker,'''  v14_capture_enabled=false;
  auto imposed=v14_vertical::apply(decoded,wave,absolute+Ts,matrix,f+6);
  auto coupled=v14_slosh::evaluate(decoded,cfg,v14_slosh_water_center,matrix,f+6);
  for(int i=0;i<6;++i){v14_sample_trace[i]+=imposed[i]+coupled.reaction[i];v14_sample_trace[6+i]+=imposed[i]+coupled.reaction[i];v14_sample_trace[12+i]=coupled.acceleration[i];}
  if(nl>5){auto record=v14_slosh::record(decoded,coupled);std::copy(record.begin(),record.end(),mxGetPr(out[5])+28*sample);}
  std::copy_n(v14_sample_trace,21''')
code=code.replace('std::copy_n(decoded,14,mxGetPr(out[0])+14*sample)','std::copy_n(decoded,16,mxGetPr(out[0])+16*sample)')
code=code.replace('std::copy_n(decoded,14,input)','std::copy_n(decoded,16,input)')
target=out/'slosh_step_mex.cpp';target.write_text(code)
build=(ROOT/'build_native.py').read_text()
build=build.replace('ROOT=Path(__file__).resolve().parent','ROOT=Path('+repr(str(ROOT))+')')
build=build.replace("default=ROOT/'compat'","default=ROOT/'build/slosh_demo/bin'")
build=build.replace("str(ROOT/'cpp/native_step_mex.cpp')",repr(str(target)))
start=build.index("for name,extra in [('v14_native_rhs'")
end=build.index('\n target=args.output_dir',start)
build=build[:start]+"for name,extra in [('v14_slosh_step',[objects[str(trace_source)],objects["+repr(str(target))+"]])]:"+build[end:]
marker="trace_source=trace_dir/'auv_rhs_numeric_compiled_trace.cpp';trace_source.write_text(traced)"
assert marker in build
build=build.replace(marker,"traced='#include <algorithm>\\nextern thread_local double v14_slosh_water_center[3];\\n'+traced\ntraced=traced.replace('  v14_capture_snapshot(', '  std::copy_n(w.center_b,3,v14_slosh_water_center);\\n  v14_capture_snapshot(')\n"+marker)
script=out/'build.py';script.write_text(build)
import subprocess,os
subprocess.run(['python3',str(script)],check=True,env=dict(os.environ,PYTHONPATH=str(ROOT)))
subprocess.run(['g++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fPIC','-shared','-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),str(ROOT/'cpp/slosh_couple_mex.cpp'),'-o',str(out/'bin/v14_slosh_couple.mex')],check=True)
import shutil
for name in ['v14_slosh_step','v14_slosh_couple']:
 target=ROOT/'compat'/(name+'.new.mex');shutil.copy2(out/'bin'/(name+'.mex'),target);target.replace(ROOT/'compat'/(name+'.mex'))
