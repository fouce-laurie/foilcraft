"""Marshal the original Coder leaf types without changing numerical source."""
from pathlib import Path
import re,subprocess
ROOT=Path(__file__).resolve().parent;project=ROOT.parent;output=ROOT/'build/leaves';output.mkdir(parents=True,exist_ok=True)
# Real field names truncated by MATLAB Coder's C++ name limit.
rename={'c_side_wing_rotation_requested_':'side_wing_rotation_requested_deg','c_wave_surface_linearized_per_c':'wave_surface_linearized_per_cell'}
base=r'''
#include <mex.h>
#include <cstring>
#include <string>
#include <algorithm>
static const mxArray* field(const mxArray* a,const char* name){auto* v=mxGetField(a,0,name);if(!v)mexErrMsgIdAndTxt("V14:Marshal","Missing field %s",name);return v;}
static void read(const mxArray* a,double& v){if(!a||!mxIsDouble(a)||mxIsComplex(a)||mxGetNumberOfElements(a)!=1)mexErrMsgTxt("V14 scalar ABI mismatch");v=mxGetScalar(a);}
static void read(const mxArray* a,bool& v){if(!a||mxGetNumberOfElements(a)!=1)mexErrMsgTxt("V14 logical ABI mismatch");v=mxGetScalar(a)!=0;}
template<size_t N>static void read(const mxArray* a,double(&v)[N]){if(!a||!mxIsDouble(a)||mxIsComplex(a)||mxGetNumberOfElements(a)!=N)mexErrMsgTxt("V14 numeric ABI mismatch");std::copy_n(mxGetPr(a),N,v);}
template<size_t N>static void read(const mxArray* a,bool(&v)[N]){if(!a||mxGetNumberOfElements(a)!=N)mexErrMsgTxt("V14 logical array ABI mismatch");for(size_t i=0;i<N;++i)v[i]=mxIsLogical(a)?mxGetLogicals(a)[i]:mxGetPr(a)[i]!=0;}
template<size_t N>static void read(const mxArray* a,char(&v)[N]){if(!mxIsChar(a)||mxGetNumberOfElements(a)!=N)mexErrMsgTxt("V14 string ABI mismatch");auto* s=mxArrayToString(a);std::copy_n(s,N,v);mxFree(s);}
static mxArray* write(double v){return mxCreateDoubleScalar(v);}
static mxArray* write(bool v){return mxCreateLogicalScalar(v);}
template<size_t N>static mxArray* write(const double(&v)[N]){auto* a=mxCreateDoubleMatrix(N==9?3:N==36?6:N,N==9?3:N==36?6:1,mxREAL);std::copy_n(v,N,mxGetPr(a));return a;}
template<size_t N>static mxArray* write(const bool(&v)[N]){auto* a=mxCreateLogicalMatrix(N,1);std::copy_n(v,N,mxGetLogicals(a));return a;}
template<size_t N>static mxArray* write(const char(&v)[N]){return mxCreateString(std::string(v,N).c_str());}
'''
def marshal(types):
 structs=re.findall(r'struct (\w+)\s*\{(.*?)\};',types,re.S);text=base
 text+=r'''
template<typename T,int B,int D>static void read(const mxArray* a,coder::bounded_array<T,B,D>& v){if(!mxIsChar(a)||mxGetNumberOfElements(a)>B)mexErrMsgTxt("V14 bounded string ABI mismatch");auto* s=mxArrayToString(a);std::copy_n(s,mxGetNumberOfElements(a),v.data);mxFree(s);v.size[0]=mxGetM(a);v.size[1]=mxGetN(a);}
template<typename T,int B,int D>static mxArray* write(const coder::bounded_array<T,B,D>& v){return mxCreateString(std::string(v.data,v.size[0]*v.size[1]).c_str());}
template<typename T,int D>static void read(const mxArray* a,coder::array<T,D>& v){if(!mxIsDouble(a)||D!=2)mexErrMsgTxt("V14 dynamic array ABI mismatch");v.set_size(mxGetM(a),mxGetN(a));std::copy_n(mxGetPr(a),mxGetNumberOfElements(a),v.data());}
template<typename T,int D>static mxArray* write(const coder::array<T,D>& v){mwSize dims[D];for(unsigned i=0;i<D;++i)dims[i]=v.size(i);auto* a=mxCreateNumericArray(D,dims,mxDOUBLE_CLASS,mxREAL);std::copy_n(v.data(),v.numel(),mxGetPr(a));return a;}
'''
 for name,body in structs:
  fields=[]
  for line in body.strip().split(';'):
   if not line.strip():continue
   m=re.fullmatch(r'\s*(.+?)\s+(\w+)(\[\d+\])?\s*',line,re.S);assert m,(name,line)
   fields.append(m.group(2))
  # Dynamic arrays are outputs only for these modules.
  if True:
   text+=f'static void read(const mxArray* a,{name}& v){{\n'
   for f in fields:text+=f'read(field(a,"{rename.get(f,f)}"),v.{f});\n'
   text+='}\n'
  if True:
   text+=f'static mxArray* write(const {name}& v){{\n'
   if all(re.fullmatch(r'f\d+',f) for f in fields):
    text+=f'auto* a=mxCreateCellMatrix(1,{len(fields)});'
    for idx,f in enumerate(fields):text+=f'mxSetCell(a,{idx},write(v.{f}));'
    text+='return a;}\n';continue
   text+='const char* names[]={'+','.join('"'+rename.get(f,f)+'"' for f in fields)+'};auto* a=mxCreateStructMatrix(1,1,'+str(len(fields))+',names);\n'
   for f in fields:
    if f=='wrenches_b':text+='auto* wrench=mxCreateDoubleMatrix(6,4,mxREAL);std::copy_n(v.wrenches_b,24,mxGetPr(wrench));mxSetField(a,0,"wrenches_b",wrench);\n'
    elif f=='exposed_fraction':text+='auto* fraction=mxCreateDoubleMatrix(1,4,mxREAL);std::copy_n(v.exposed_fraction,4,mxGetPr(fraction));mxSetField(a,0,"exposed_fraction",fraction);\n'
    else:text+=f'mxSetField(a,0,"{rename.get(f,f)}",write(v.{f}));\n'
   text+='return a;}\n'
 return text
modules=[
 ('main_diagnostics','accelerators/generated_v14_diagnostics/build_main_detail','auv_main_detail_compiled',r'''
 if(nr!=5||nl<1||nl>2)mexErrMsgTxt("V14 main diagnostics ABI");
 double state[12],time;struct0_T command;struct1_T parameters;struct16_T context;struct18_T detail;double tau[6];
 read(in[0],state);read(in[1],command);read(in[2],parameters);read(in[3],time);read(in[4],context);
 auv_main_detail_compiled(state,&command,&parameters,time,&context,tau,&detail);out[0]=write(tau);if(nl>1)out[1]=write(detail);
 '''),
 ('struts','accelerators/generated_v14/build_struts','auv_struts_compiled',r'''
 if(nr!=3||nl<1||nl>2)mexErrMsgTxt("V14 struts ABI");double state[12],tau[6];struct0_T parameters;struct15_T context;struct17_T detail;
 read(in[0],state);read(in[1],parameters);read(in[2],context);auv_struts_compiled(state,&parameters,&context,tau,&detail);out[0]=write(tau);if(nl>1)out[1]=write(detail);
 '''),
 ('flood_geometry','accelerators/generated_v14_equivalent/build_water','auv_flood_geometry',r'''
 if(nr!=3||nl<1||nl>4)mexErrMsgTxt("V14 flood geometry ABI");double d[3],normal[3],volume,V,first[3],second[9],cut;read(in[0],d);read(in[1],normal);read(in[2],volume);auv_flood_geometry(d,normal,volume,&V,first,second,&cut);out[0]=write(V);if(nl>1)out[1]=write(first);if(nl>2)out[2]=write(second);if(nl>3)out[3]=write(cut);
 ''')]
for label,path,func,body in modules:
 source=project/path;types=source/(func+'_types.h');content=f'#include "{func}.h"\n#include "rt_nonfinite.h"\n'
 if (source/'coder_bounded_array.h').exists():content+='#include "coder_bounded_array.h"\n'
 content+='#include "coder_array.h"\n'
 content+=marshal(types.read_text()) if types.exists() else base
 content+='\nvoid mexFunction(int nl,mxArray** out,int nr,const mxArray** in){static bool init=false;if(!init){mex_InitInfAndNan();init=true;}\n'+body+'\n}'
 wrapper=output/(label+'_mex.cpp');wrapper.write_text(content)
 files=[str(p) for p in source.glob('*.cpp') if not p.stem.endswith(('_initialize','_terminate'))]
 command=['g++','-std=c++17','-O2','-fno-fast-math','-ffp-contract=off','-fPIC','-shared','-Wl,-Bsymbolic','-fopenmp','-I'+str(ROOT/'cpp/octave_coder'),'-I'+str(ROOT/'runtime/octave/usr/include'),'-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),'-I'+str(source),'-I'+str(project/'accelerators/generated_v14_rhs/build_rhs'),*files,str(wrapper),'-L'+str(ROOT/'runtime/octave/usr/lib/aarch64-linux-gnu'),'-lqhull','-o',str(ROOT/'compat'/('v14_'+label+'.mex'))]
 print('Building',label,flush=True);subprocess.run(command,check=True)
