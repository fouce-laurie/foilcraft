"""Build a stage-wise periodic-force integrator; do not run simulations/tests."""
from pathlib import Path
import os,subprocess,shutil
ROOT=Path(__file__).resolve().parent
out=ROOT/'build/vertical_disturbance';out.mkdir(parents=True,exist_ok=True)
code=(ROOT/'cpp/native_step_mex.cpp').read_text().replace('#include <array>','#include <array>\n#include "vertical_disturbance.hpp"')
code=code.replace('if((nr!=10&&nr!=11)||nl<1||nl>5)','if(nr!=12||nl<1||nl>5)')
code=code.replace('int count=nr==11?int(mxGetScalar(in[10])):1;','if(!mxIsDouble(in[11])||mxGetNumberOfElements(in[11])!=4)mexErrMsgTxt("Vertical force ABI mismatch");const double* wave=mxGetPr(in[11]);int count=int(mxGetScalar(in[10]));')
code=code.replace('(nr==11&&mxGetScalar(in[10])!=count)','(mxGetScalar(in[10])!=count)')
code=code.replace('State result;std::copy_n(f,3,result.begin());','v14_vertical::apply(x,wave,absolute+time,M,f+6);State result;std::copy_n(f,3,result.begin());')
marker='  v14_capture_enabled=false;\n  std::copy_n(v14_sample_trace,21'
assert marker in code
code=code.replace(marker,'''  v14_capture_enabled=false;
  auto imposed=v14_vertical::apply(decoded,wave,absolute+Ts,matrix,f+6);
  for(int i=0;i<6;++i){v14_sample_trace[i]+=imposed[i];v14_sample_trace[6+i]+=imposed[i];v14_sample_trace[12+i]=f[6+i];}
  std::copy_n(v14_sample_trace,21''')
target=out/'forced_step_mex.cpp';target.write_text(code)
build=(ROOT/'build_native.py').read_text().replace('ROOT=Path(__file__).resolve().parent','ROOT=Path('+repr(str(ROOT))+')')
build=build.replace("default=ROOT/'compat'","default=ROOT/'build/vertical_disturbance/bin'").replace("str(ROOT/'cpp/native_step_mex.cpp')",repr(str(target)))
start=build.index("for name,extra in [('v14_native_rhs'");end=build.index('\n target=args.output_dir',start)
build=build[:start]+"for name,extra in [('v14_forced_step',[objects[str(trace_source)],objects["+repr(str(target))+"]])]:"+build[end:]
script=out/'build.py';script.write_text(build)
subprocess.run(['python3',str(script)],check=True,env=dict(os.environ,PYTHONPATH=str(ROOT)))
temporary=ROOT/'compat/v14_forced_step.new.mex';shutil.copy2(out/'bin/v14_forced_step.mex',temporary);temporary.replace(ROOT/'compat/v14_forced_step.mex')
