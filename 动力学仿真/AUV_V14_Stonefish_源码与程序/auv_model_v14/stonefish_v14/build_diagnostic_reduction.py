"""Batch the existing diagnostic point kernel without changing its arithmetic."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/diagnostic_reduction'
OUT.mkdir(parents=True, exist_ok=True)
source = (ROOT / 'cpp/foil_point_mex.cpp').read_text()
marker = 'void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){'
assert source.count(marker) == 1
tables = '''
struct PreparedTables {
 Table lift,drag,cp;
 std::array<std::vector<double>,6> keys;
 static const char* name(int i){const char* names[]={"foil_alpha_deg","foil_CL","foil_CD_alpha_deg","foil_CD","foil_xcp_alpha_deg","foil_xcp_from_mac_m"};return names[i];}
 PreparedTables(const mxArray* hydro):lift(hydro,"foil_alpha_deg","foil_CL"),drag(hydro,"foil_CD_alpha_deg","foil_CD"),cp(hydro,"foil_xcp_alpha_deg","foil_xcp_from_mac_m"){
  for(int i=0;i<6;++i){const auto* a=field(hydro,name(i));const auto n=mxGetNumberOfElements(a);if(n)keys[i].assign(mxGetPr(a),mxGetPr(a)+n);}
 }
 bool matches(const mxArray* hydro)const{
  for(int i=0;i<6;++i){const auto* a=field(hydro,name(i));const auto n=mxGetNumberOfElements(a);
   if(n!=keys[i].size()||(n&&std::memcmp(keys[i].data(),mxGetPr(a),n*sizeof(double))))return false;
  }return true;
 }
};
struct PointOutput {double tau[6],aux[3],detail[15];};
static thread_local const PreparedTables* active_tables=nullptr;
static thread_local bool in_batch=false;
struct BatchTables {BatchTables(){in_batch=true;active_tables=nullptr;}~BatchTables(){in_batch=false;active_tables=nullptr;}};
static const PreparedTables& prepared_tables(const mxArray* hydro){
 if(active_tables)return *active_tables;
 static thread_local std::unique_ptr<PreparedTables> saved;
 if(!saved||!saved->matches(hydro))saved=std::make_unique<PreparedTables>(hydro);
 if(in_batch)active_tables=saved.get();
 return *saved;
}
'''
source = source.replace(marker, tables + '\nstatic void point_kernel(int nl,mxArray** out,int nr,const mxArray** in,PointOutput* numeric=nullptr){')
old = 'Table lift(hydro,"foil_alpha_deg","foil_CL"),drag(hydro,"foil_CD_alpha_deg","foil_CD"),cp(hydro,"foil_xcp_alpha_deg","foil_xcp_from_mac_m");'
assert source.count(old) == 1
source = source.replace(old, 'const auto& tables=prepared_tables(hydro);const Table& lift=tables.lift;const Table& drag=tables.drag;const Table& cp=tables.cp;')

marker=' out[0]=mxCreateDoubleMatrix(6,1,mxREAL);'
assert source.count(marker)==1
source=source.replace(marker," if(numeric){std::copy_n(tau,6,numeric->tau);std::copy_n(aux,3,numeric->aux);std::copy_n(d,15,numeric->detail);return;}\n"+marker)

source = '#include <memory>\n#include <cstring>\n' + source
source += '''
extern "C" void dgemv_(const char*,const int*,const int*,const double*,const double*,const int*,const double*,const int*,const double*,double*,const int*);
extern "C" double ddot_(const int*,const double*,const int*,const double*,const int*);
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if((nr!=12&&nr!=15&&nr!=18)||nl!=3)mexErrMsgTxt("V14 diagnostic reduction expects twelve, fifteen or eighteen inputs and three outputs");
 const bool geometry=nr==18,reduce=nr>=15;const size_t count=geometry?mxGetM(in[15]):mxGetN(in[2]);
 if(geometry){
  if(!mxIsDouble(in[15])||mxGetN(in[15])!=2||!mxIsDouble(in[2])||mxGetNumberOfElements(in[2])!=3||
     !mxIsDouble(in[3])||mxGetNumberOfElements(in[3])!=9||mxGetNumberOfElements(in[7])!=1||mxGetNumberOfElements(in[9])!=1||
     !mxIsDouble(in[10])||mxGetNumberOfElements(in[10])!=3||!mxIsDouble(in[16])||mxGetNumberOfElements(in[16])!=3||mxGetNumberOfElements(in[17])!=1)mexErrMsgTxt("V14 diagnostic geometry shape mismatch");
 }else if(!mxIsDouble(in[2])||mxIsComplex(in[2])||mxGetM(in[2])!=3||
    !mxIsDouble(in[7])||mxGetNumberOfElements(in[7])!=count||
    !mxIsDouble(in[9])||mxGetNumberOfElements(in[9])!=count||
    !mxIsDouble(in[10])||mxGetM(in[10])!=3||mxGetN(in[10])!=count)mexErrMsgTxt("V14 diagnostic batch shape mismatch");
 if(reduce&&(!count||!mxIsDouble(in[12])||mxGetNumberOfElements(in[12])!=count||mxGetNumberOfElements(in[13])!=1||mxGetNumberOfElements(in[14])!=1))mexErrMsgTxt("V14 diagnostic reduction shape mismatch");
 const char* names[]={"V","Vxz","q","S","immersion","alpha_rad","CL","CD","KL","KD","post_stall","speed_gate","lift_N","depth_H_m","mu"};
 if(!reduce){out[0]=mxCreateDoubleMatrix(6,count,mxREAL);out[1]=mxCreateDoubleMatrix(3,count,mxREAL);out[2]=mxCreateStructMatrix(1,count,15,names);}
 const mxArray* args[12];std::copy_n(in,12,args);
 mxArray* position=mxCreateDoubleMatrix(3,1,mxREAL);mxArray* immersion=mxCreateDoubleScalar(0.);
 mxArray* depth=mxCreateDoubleScalar(0.);mxArray* velocity=mxCreateDoubleMatrix(3,1,mxREAL);
 args[2]=position;args[7]=immersion;args[9]=depth;args[10]=velocity;
 double tau[6]{},aux[3]{},averages[11]{},detail[15]{};
 const int fields[]={0,1,2,5,6,7,8,9,11,13,14};
 const double wet=reduce?mxGetScalar(in[13]):1.;const double* weights=reduce?mxGetPr(in[12]):nullptr;
 const int three=3,one=1;const double blas_one=1.,blas_zero=0.;const char no_transpose='N';
 BatchTables scope;
 for(size_t j=0;j<count;++j){
  if(geometry){
   const double* points=mxGetPr(in[15]);const double local[]={points[j],points[j+count],0.};double offset[3]{};
   dgemv_(&no_transpose,&three,&three,&blas_one,mxGetPr(in[3]),&three,local,&one,&blas_zero,offset,&one);
   const double fold_rate=mxGetScalar(in[17]);const double folded[]={fold_rate*offset[2]-0.*offset[1],0.*offset[0]-0.*offset[2],0.*offset[1]-fold_rate*offset[0]};
   for(int k=0;k<3;++k){mxGetPr(position)[k]=mxGetPr(in[2])[k]+offset[k];mxGetPr(velocity)[k]=mxGetPr(in[10])[k]+folded[k];}
   mxGetPr(depth)[0]=mxGetScalar(in[9])+ddot_(&three,mxGetPr(in[16]),&one,offset,&one);
   mxGetPr(immersion)[0]=mxGetScalar(in[7])*weights[j];
  }else{
   std::copy_n(mxGetPr(in[2])+3*j,3,mxGetPr(position));mxGetPr(immersion)[0]=mxGetPr(in[7])[j];
   mxGetPr(depth)[0]=mxGetPr(in[9])[j];std::copy_n(mxGetPr(in[10])+3*j,3,mxGetPr(velocity));
  }
  if(reduce){
   PointOutput point;point_kernel(3,nullptr,12,args,&point);
   for(int k=0;k<6;++k)tau[k]=tau[k]+point.tau[k];
   for(int k=0;k<2;++k)aux[k]=aux[k]+point.aux[k];
   aux[2]=aux[2]+weights[j]*point.aux[2]/wet;
   if(j==0)std::copy_n(point.detail,15,detail);
   const double weight=weights[j]/wet;
   for(int k=0;k<11;++k)averages[k]=averages[k]+weight*point.detail[fields[k]];
  }else{
   mxArray* result[3];point_kernel(3,result,12,args);
   std::copy_n(mxGetPr(result[0]),6,mxGetPr(out[0])+6*j);std::copy_n(mxGetPr(result[1]),3,mxGetPr(out[1])+3*j);
   for(int k=0;k<15;++k){mxSetFieldByNumber(out[2],j,k,mxGetFieldByNumber(result[2],0,k));mxSetFieldByNumber(result[2],0,k,nullptr);}
   for(auto* a:result)mxDestroyArray(a);
  }
 }
 if(reduce){
  for(int k=0;k<11;++k)detail[fields[k]]=averages[k];
  detail[4]=mxGetScalar(in[14]);detail[12]=aux[0];detail[5]=aux[2];
  out[0]=mxCreateDoubleMatrix(6,1,mxREAL);std::copy_n(tau,6,mxGetPr(out[0]));
  out[1]=mxCreateDoubleMatrix(3,1,mxREAL);std::copy_n(aux,3,mxGetPr(out[1]));
  out[2]=mxCreateStructMatrix(1,1,15,names);
  for(int k=0;k<15;++k)mxSetFieldByNumber(out[2],0,k,k==10?mxCreateLogicalScalar(detail[k]!=0):mxCreateDoubleScalar(detail[k]));
 }
 mxDestroyArray(position);mxDestroyArray(immersion);mxDestroyArray(depth);mxDestroyArray(velocity);
}
'''
cpp = OUT / 'foil_points_cached.cpp'
cpp.write_text(source)
target = ROOT / 'compat/v14_reduce_foil_points.new.mex'
subprocess.run(['g++', '-std=c++17', '-O2', '-fno-fast-math', '-fno-associative-math', '-ffp-contract=off',
                '-shared', '-fPIC', '-I' + str(ROOT / 'runtime/octave/usr/include/octave-6.4.0/octave'),
                str(cpp), '-L' + str(ROOT / 'runtime/octave/usr/lib/aarch64-linux-gnu'), '-l:libblas.so.3', '-o', str(target)], check=True)
target.replace(ROOT / 'compat/v14_reduce_foil_points.mex')

side = (ROOT / 'matlab/v14_side_wings.m').read_text().replace('=v14_side_wings(', '=v14_reduce_side_wings(', 1)
start=side.index("for j=1:numel(weights)\n    offset=R_bw*[points(j,:)';0];point=r_cp+offset;")
end=side.index('\nfunction [tau,aux,detail]=foil_wrench_point(',start)
replacement="""% Use the same BLAS point transforms and sequential point reductions.
if isfield(P,'execution'),h=P.execution.side_hydro;K=P.execution.side_parameters;
else,[h,K]=auv_foil_batch_numeric_parameters(hydro,P);end
[tau,aux,detail]=v14_reduce_foil_points(v_origin,omega,r_cp,R_bw,h,foil,inc,activation,K,H,rdot_cp,true,weights,wet,imm,points,normal,fold_rate);
end
"""
side=side[:start]+replacement+side[end:]
side=side.replace('activation=imm/wet;averages=zeros(1,11);','activation=imm/wet;')

(ROOT / 'matlab/v14_reduce_side_wings.m').write_text(side)
force = (ROOT / 'matlab/v14_force_moment.m').read_text().replace('=v14_force_moment(', '=v14_reduce_force_moment(', 1)
force = force.replace(']=v14_side_wings(', ']=v14_reduce_side_wings(')
assert ']=v14_reduce_side_wings(' in force

# auv_prepare_step_parameters already compared all immutable parameters and
# gives each validated configuration a unique execution.id. Reuse callback
# validation/dispatch for that id; keep full comparisons for standalone calls.
force=force.replace('persistent validated cached_names','persistent validated cached_names dispatch_id dispatch')
force=force.replace('if isempty(validated) || ~isequaln(terms,validated)',"""current_id='';
if isfield(P,'execution') && isfield(P.execution,'id'),current_id=P.execution.id;end
if isempty(validated) || isempty(dispatch) || ...
 (~isempty(current_id) && ~strcmp(current_id,dispatch_id)) || ...
 (isempty(current_id) && ~isequaln(terms,validated))""")
for name,kind in [('auv_force_main_wings',1),('auv_force_retained_water',2),('auv_force_side_wings',3)]:
 force=force.replace('isequal(terms(j).model,@'+name+')','dispatch(j)=='+str(kind))
marker='validated=terms;cached_names=names;'
assert force.count(marker)==1
force=force.replace(marker,marker+"""
dispatch=zeros(1,numel(terms));
for j=1:numel(terms)
 model=terms(j).model;
 if isequal(model,@auv_force_main_wings),dispatch(j)=1;
 elseif isequal(model,@auv_force_retained_water),dispatch(j)=2;
 elseif isequal(model,@auv_force_side_wings),dispatch(j)=3;end
end
dispatch_id=current_id;""")

(ROOT / 'matlab/v14_reduce_force_moment.m').write_text(force)
rhs = (ROOT / 'matlab/v14_rhs_diagnostics.m').read_text().replace('=v14_rhs_diagnostics(', '=v14_reduce_rhs_diagnostics(', 1)
rhs = rhs.replace(']=v14_force_moment(', ']=v14_reduce_force_moment(')
(ROOT / 'matlab/v14_reduce_rhs_diagnostics.m').write_text(rhs)
for suffix in ('', 'forced_', 'slosh_'):
    name = 'v14_workspace_' + suffix + 'fast_batch'
    new_name = 'v14_reduce_' + suffix + 'fast_batch'
    code = (ROOT / 'matlab' / (name + '.m')).read_text().replace('=' + name + '(', '=' + new_name + '(', 1)
    code = code.replace(']=v14_diag_rhs_diagnostics(', ']=v14_reduce_rhs_diagnostics(')
    (ROOT / 'matlab' / (new_name + '.m')).write_text(code)
print('Native diagnostic reduction built; original point expressions and reduction order retained')
