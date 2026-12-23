"""Compare original and cached surface quadrature arrays directly."""
from pathlib import Path
import re
import subprocess
import os

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'accelerators/generated_v14_rhs/build_rhs'
OUT = ROOT / 'build/surface_quadrature_optimization/check'
OUT.mkdir(exist_ok=True)
renames = {'auv_foil_surface_quadrature': 'reference_surface_rule',
           'clip_polygon': 'reference_clip_polygon', 'foil_wrench': 'reference_foil_wrench'}
header = (SOURCE / 'rhs_force_side_wings.h').read_text()
code = (SOURCE / 'rhs_force_side_wings.cpp').read_text()
for old, new in renames.items():
    header = re.sub(r'\b' + old + r'\b', new, header)
    code = re.sub(r'\b' + old + r'\b', new, code)
header = re.sub(r'#include "([^"]+)"', lambda m: '#include "' + str(SOURCE / m[1]) + '"' if (SOURCE / m[1]).exists() else m[0], header)
(OUT / 'reference.hpp').write_text(header)
code = code.replace('#include "rhs_force_side_wings.h"', '#include "' + str(OUT / 'reference.hpp') + '"')
code = re.sub(r'#include "([^"]+)"', lambda m: '#include "' + str(SOURCE / m[1]) + '"' if (SOURCE / m[1]).exists() else m[0], code)
reference = OUT / 'reference.cpp'
reference.write_text(code)
check = '''#include <mex.h>
#include "rhs_force_side_wings.h"
#include "reference.hpp"
#include "rt_nonfinite.h"
#include <cstring>
void v14_surface_rule_statistics(double*,bool);
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=1||nl!=1||!mxIsDouble(in[0])||mxIsComplex(in[0])||mxGetNumberOfElements(in[0])!=19)mexErrMsgTxt("Surface rule check expects nineteen doubles");
 mex_InitInfAndNan();const double* p=mxGetPr(in[0]);
 coder::array<double,2U> a,b;coder::array<double,1U> wa,wb;
 const double wet=reference_surface_rule(p[0],p[1],p[2],p+3,p+12,p[15],p[16]!=0,p[17]!=0,p[18],a,wa);
 v14_surface_rule_statistics(nullptr,true);
 for(int repeat=0;repeat<2;++repeat){
  double actual=auv_foil_surface_quadrature(p[0],p[1],p[2],p+3,p+12,p[15],p[16]!=0,p[17]!=0,p[18],b,wb);
  if(a.size(0)!=b.size(0)||a.size(1)!=b.size(1)||wa.numel()!=wb.numel())mexErrMsgTxt("Surface rule shapes changed");
  if(std::memcmp(&wet,&actual,sizeof(double))||(a.numel()&&std::memcmp(a.data(),b.data(),a.numel()*sizeof(double)))||
     (wa.numel()&&std::memcmp(wa.data(),wb.data(),wa.numel()*sizeof(double))))mexErrMsgTxt("Surface points, weights or wet fraction bits changed");
 }
 out[0]=mxCreateDoubleMatrix(3,1,mxREAL);mxGetPr(out[0])[0]=a.size(0);v14_surface_rule_statistics(mxGetPr(out[0])+1,false);
}
'''
target = OUT / 'check.cpp'
target.write_text(check)
build = (ROOT / 'build/workspace_optimization/plain/build.py').read_text()
start = build.index('paths=[*files,str(trace_source)')
build = build[:start] + '''
paths=[*files,REFERENCE_SOURCE,CACHED_SOURCE,CHECK_SOURCE]
with ThreadPoolExecutor(max_workers=2) as pool:objects=dict(zip(paths,pool.map(compile_one,paths)))
common=[objects[f] for f in files if Path(f).name not in ('auv_rhs_numeric_compiled.cpp','rhs_force_side_wings.cpp')]
link=['g++','-shared','-fopenmp','-Wl,-Bsymbolic']
if args.lto:link+=['-'+args.optimization,'-flto=2']
subprocess.run([*link,*common,objects[REFERENCE_SOURCE],objects[CACHED_SOURCE],objects[CHECK_SOURCE],'-L'+str(ROOT/'runtime/octave/usr/lib/aarch64-linux-gnu'),'-lqhull','-o',str(ROOT/'compat/v14_surface_rule_check.mex')],check=True)
'''.replace('REFERENCE_SOURCE', repr(str(reference))).replace('CACHED_SOURCE', repr(str(ROOT / 'build/surface_quadrature_optimization/side_surface_cached.cpp'))).replace('CHECK_SOURCE', repr(str(target)))
script = OUT / 'build.py'
script.write_text(build)
subprocess.run(['python3', str(script)], check=True, env=dict(os.environ, PYTHONPATH=str(ROOT)))
