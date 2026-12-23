"""Batch the existing diagnostic point kernel without changing its arithmetic."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'build/diagnostics_optimization'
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
static const PreparedTables& prepared_tables(const mxArray* hydro){
 static thread_local std::unique_ptr<PreparedTables> saved;
 if(!saved||!saved->matches(hydro))saved=std::make_unique<PreparedTables>(hydro);
 return *saved;
}
'''
source = source.replace(marker, tables + '\nstatic void point_kernel(int nl,mxArray** out,int nr,const mxArray** in){')
old = 'Table lift(hydro,"foil_alpha_deg","foil_CL"),drag(hydro,"foil_CD_alpha_deg","foil_CD"),cp(hydro,"foil_xcp_alpha_deg","foil_xcp_from_mac_m");'
assert source.count(old) == 1
source = source.replace(old, 'const auto& tables=prepared_tables(hydro);const Table& lift=tables.lift;const Table& drag=tables.drag;const Table& cp=tables.cp;')
source = '#include <memory>\n#include <cstring>\n' + source
source += '''
void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){
 if(nr!=12||nl!=3)mexErrMsgTxt("V14 diagnostic batch expects twelve inputs and three outputs");
 const size_t count=mxGetN(in[2]);
 if(!mxIsDouble(in[2])||mxIsComplex(in[2])||mxGetM(in[2])!=3||
    !mxIsDouble(in[7])||mxGetNumberOfElements(in[7])!=count||
    !mxIsDouble(in[9])||mxGetNumberOfElements(in[9])!=count||
    !mxIsDouble(in[10])||mxGetM(in[10])!=3||mxGetN(in[10])!=count)mexErrMsgTxt("V14 diagnostic batch shape mismatch");
 const char* names[]={"V","Vxz","q","S","immersion","alpha_rad","CL","CD","KL","KD","post_stall","speed_gate","lift_N","depth_H_m","mu"};
 out[0]=mxCreateDoubleMatrix(6,count,mxREAL);out[1]=mxCreateDoubleMatrix(3,count,mxREAL);out[2]=mxCreateStructMatrix(1,count,15,names);
 const mxArray* args[12];std::copy_n(in,12,args);
 mxArray* position=mxCreateDoubleMatrix(3,1,mxREAL);mxArray* immersion=mxCreateDoubleScalar(0.);
 mxArray* depth=mxCreateDoubleScalar(0.);mxArray* velocity=mxCreateDoubleMatrix(3,1,mxREAL);
 args[2]=position;args[7]=immersion;args[9]=depth;args[10]=velocity;
 for(size_t j=0;j<count;++j){
  std::copy_n(mxGetPr(in[2])+3*j,3,mxGetPr(position));mxGetPr(immersion)[0]=mxGetPr(in[7])[j];
  mxGetPr(depth)[0]=mxGetPr(in[9])[j];std::copy_n(mxGetPr(in[10])+3*j,3,mxGetPr(velocity));
  mxArray* result[3];point_kernel(3,result,12,args);
  std::copy_n(mxGetPr(result[0]),6,mxGetPr(out[0])+6*j);std::copy_n(mxGetPr(result[1]),3,mxGetPr(out[1])+3*j);
  for(int k=0;k<15;++k){mxSetFieldByNumber(out[2],j,k,mxGetFieldByNumber(result[2],0,k));mxSetFieldByNumber(result[2],0,k,nullptr);}
  for(auto* a:result)mxDestroyArray(a);
 }
 mxDestroyArray(position);mxDestroyArray(immersion);mxDestroyArray(depth);mxDestroyArray(velocity);
}
'''
cpp = OUT / 'foil_points_cached.cpp'
cpp.write_text(source)
target = ROOT / 'compat/v14_diag_foil_points.new.mex'
subprocess.run(['g++', '-std=c++17', '-O2', '-fno-fast-math', '-fno-associative-math', '-ffp-contract=off',
                '-shared', '-fPIC', '-I' + str(ROOT / 'runtime/octave/usr/include/octave-6.4.0/octave'),
                str(cpp), '-o', str(target)], check=True)
target.replace(ROOT / 'compat/v14_diag_foil_points.mex')

side = (ROOT / 'matlab/v14_side_wings.m').read_text().replace('=v14_side_wings(', '=v14_diag_side_wings(', 1)
old = '''for j=1:numel(weights)
    offset=R_bw*[points(j,:)';0];point=r_cp+offset;
    velocity=rdot_cp+cross([0;fold_rate;0],offset);
    [t,a,d]=foil_wrench_point(v_origin,omega,point,R_bw,hydro,foil,inc,...
        activation*weights(j),P,H+normal'*offset,velocity,true);
    tau=tau+t;'''
new = '''% Retain every point expression and the original reduction order.
point_positions=zeros(3,numel(weights));point_velocities=zeros(3,numel(weights));
point_immersion=zeros(numel(weights),1);point_depth=zeros(numel(weights),1);
for j=1:numel(weights)
    offset=R_bw*[points(j,:)';0];point=r_cp+offset;
    velocity=rdot_cp+cross([0;fold_rate;0],offset);
    point_positions(:,j)=point;point_velocities(:,j)=velocity;
    point_immersion(j)=activation*weights(j);point_depth(j)=H+normal'*offset;
end
if isfield(P,'execution'),h=P.execution.side_hydro;K=P.execution.side_parameters;
else,[h,K]=auv_foil_batch_numeric_parameters(hydro,P);end
[point_forces,point_aux,point_details]=v14_diag_foil_points(v_origin,omega,point_positions,R_bw,h,foil,inc,point_immersion,K,point_depth,point_velocities,true);
for j=1:numel(weights)
    t=point_forces(:,j);a=point_aux(:,j);d=point_details(j);
    tau=tau+t;'''
assert side.count(old) == 1
side = side.replace(old, new)
(ROOT / 'matlab/v14_diag_side_wings.m').write_text(side)
force = (ROOT / 'matlab/v14_force_moment.m').read_text().replace('=v14_force_moment(', '=v14_diag_force_moment(', 1)
force = force.replace(']=v14_side_wings(', ']=v14_diag_side_wings(')
assert ']=v14_diag_side_wings(' in force
(ROOT / 'matlab/v14_diag_force_moment.m').write_text(force)
rhs = (ROOT / 'matlab/v14_rhs_diagnostics.m').read_text().replace('=v14_rhs_diagnostics(', '=v14_diag_rhs_diagnostics(', 1)
rhs = rhs.replace(']=v14_force_moment(', ']=v14_diag_force_moment(')
(ROOT / 'matlab/v14_diag_rhs_diagnostics.m').write_text(rhs)
for suffix in ('', 'forced_', 'slosh_'):
    name = 'v14_compute_' + suffix + 'fast_batch'
    new_name = 'v14_diag_' + suffix + 'fast_batch'
    code = (ROOT / 'matlab' / (name + '.m')).read_text().replace('=' + name + '(', '=' + new_name + '(', 1)
    code = code.replace(']=v14_rhs_diagnostics(', ']=v14_diag_rhs_diagnostics(')
    (ROOT / 'matlab' / (new_name + '.m')).write_text(code)
print('Separate diagnostic batch kernel built; original point kernel and reduction order retained')
