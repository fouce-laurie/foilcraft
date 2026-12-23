"""Build an isolated bitwise comparison with the original quadrature source."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'accelerators/generated_v14_rhs/build_rhs'
folder = ROOT / 'build/compute_optimization'
code = '''#include <mex.h>
#include <array>
#define auv_wing_strip_quadrature reference_quadrature
#define polygon_moments reference_polygon_moments
#include ORIGINAL_SOURCE
#undef auv_wing_strip_quadrature
#undef polygon_moments
#include CANDIDATE_SOURCE
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=1||nl!=1||!mxIsDouble(in[0])||mxIsComplex(in[0])||mxGetNumberOfElements(in[0])!=10)
  mexErrMsgTxt("Quadrature comparison expects ten real doubles");
 mex_InitInfAndNan();const double* p=mxGetPr(in[0]);
 coder::array<double,2U> a,b;coder::array<double,1U> wa,wb,la,lb;
 double ca[2],cb[2],da[2],db[2];
 reference_quadrature(p[0],p[1],p[2],p+3,p[6],p[7],p[8],p[9],a,wa,la,ca,da);
 v14_wing_quadrature_statistics(nullptr,true);
 for(int repeat=0;repeat<2;++repeat){
  auv_wing_strip_quadrature(p[0],p[1],p[2],p+3,p[6],p[7],p[8],p[9],b,wb,lb,cb,db);
  if(a.size(0)!=b.size(0)||a.size(1)!=b.size(1)||wa.numel()!=wb.numel()||la.numel()!=lb.numel())mexErrMsgTxt("Output shape changed");
  if((a.numel()&&std::memcmp(a.data(),b.data(),a.numel()*sizeof(double)))||
     (wa.numel()&&std::memcmp(wa.data(),wb.data(),wa.numel()*sizeof(double)))||
     (la.numel()&&std::memcmp(la.data(),lb.data(),la.numel()*sizeof(double)))||
     std::memcmp(ca,cb,sizeof(ca))||std::memcmp(da,db,sizeof(da)))mexErrMsgTxt("Quadrature output bits changed");
 }
 out[0]=mxCreateDoubleMatrix(3,1,mxREAL);mxGetPr(out[0])[0]=a.size(0);
 v14_wing_quadrature_statistics(mxGetPr(out[0])+1,false);
}
'''.replace('ORIGINAL_SOURCE', json.dumps(str(SOURCE / 'auv_wing_strip_quadrature.cpp'))).replace(
    'CANDIDATE_SOURCE', json.dumps(str(folder / 'wing_quadrature_cached.cpp')))
target = folder / 'quadrature_check.cpp'
target.write_text(code)
subprocess.run(['g++', '-std=c++17', '-O3', '-fno-fast-math', '-fno-associative-math',
                '-ffp-contract=off', '-mcpu=native', '-shared', '-fPIC', '-fopenmp', '-Wl,-Bsymbolic',
                '-I' + str(ROOT / 'cpp/octave_coder'), '-I' + str(SOURCE),
                '-I' + str(ROOT / 'runtime/octave/usr/include'),
                '-I' + str(ROOT / 'runtime/octave/usr/include/octave-6.4.0/octave'),
                str(target), str(SOURCE / 'rt_nonfinite.cpp'),
                str(SOURCE / 'auv_rhs_numeric_compiled_data.cpp'),
                str(SOURCE / 'sumMatrixIncludeNaN.cpp'),
                '-o', str(ROOT / 'compat/v14_compute_quadrature_check.mex')], check=True)
