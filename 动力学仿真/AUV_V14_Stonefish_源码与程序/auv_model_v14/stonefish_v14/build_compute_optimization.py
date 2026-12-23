"""Reuse identical wing quadrature outputs; retain all numerical operations."""
from pathlib import Path
import re,subprocess,shutil,os

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'build/compute_optimization';OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT.parent/'accelerators/generated_v14_rhs/build_rhs'
code=(SOURCE/'auv_wing_strip_quadrature.cpp').read_text()
assert code.count('void auv_wing_strip_quadrature(')==1
code=code.replace('void auv_wing_strip_quadrature(', 'static void original_wing_strip_quadrature(',1)

# Each edge repeatedly asks pow for the same base/exponent. Evaluate each
# distinct pair once with the very same std::pow call and retain sum order.
marker='      dy = poly[r + poly.size(0)] - y;'
assert code.count(marker)==1
code=code.replace(marker,marker+"""
      std::array<std::array<double,6>,4> edge_powers{};
      std::array<std::array<bool,6>,4> edge_power_ready{};
      auto edge_power=[&](int axis,double base,double exponent){
        const int power=static_cast<int>(exponent);
        if(!edge_power_ready[axis][power]){
          edge_powers[axis][power]=muDoubleScalarPower(base,exponent);
          edge_power_ready[axis][power]=true;
        }
        return edge_powers[axis][power];
      };""")
for axis,expression in enumerate((
 'muDoubleScalarPower(x, static_cast<real_T>(p - b_i) + 1.0)',
 'muDoubleScalarPower(dx, static_cast<real_T>(b_i))',
 'muDoubleScalarPower(y, static_cast<real_T>(edge_tmp))',
 'muDoubleScalarPower(dy, static_cast<real_T>(k))')):
 assert code.count(expression)==1
 code=code.replace(expression,expression.replace('muDoubleScalarPower(',f'edge_power({axis},'))

code=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+str(SOURCE/m[1])+'"' if (SOURCE/m[1]).exists() else m[0],code)
code+="""
namespace v14_wing_quadrature_cache {
struct Entry {
 bool valid=false;std::array<double,10> key{};int rows=0,cols=0;
 std::vector<double> points,area,load;std::array<double,2> wet{},center{};
};
static thread_local std::array<Entry,16> entries;
static thread_local size_t cursor=0,hits=0,misses=0;
}
void v14_wing_quadrature_statistics(double* out,bool reset){
 using namespace v14_wing_quadrature_cache;
 if(reset){hits=misses=0;return;}out[0]=double(hits);out[1]=double(misses);
}
void auv_wing_strip_quadrature(real_T c,real_T b,real_T t,const real_T n[3],
 real_T H,real_T nx,real_T ny,real_T offset,
 coder::array<real_T,2U>& points,coder::array<real_T,1U>& area_weights,
 coder::array<real_T,1U>& load_weights,real_T wet_center[2],real_T load_center[2]){
 using namespace v14_wing_quadrature_cache;
 const std::array<double,10> key={c,b,t,n[0],n[1],n[2],H,nx,ny,offset};
 for(const auto& e:entries)if(e.valid&&std::memcmp(key.data(),e.key.data(),sizeof(key))==0){
  ++hits;points.set_size(e.rows,e.cols);area_weights.set_size(e.area.size());load_weights.set_size(e.load.size());
  if(!e.points.empty())std::copy(e.points.begin(),e.points.end(),points.data());if(!e.area.empty())std::copy(e.area.begin(),e.area.end(),area_weights.data());
  if(!e.load.empty())std::copy(e.load.begin(),e.load.end(),load_weights.data());std::copy(e.wet.begin(),e.wet.end(),wet_center);std::copy(e.center.begin(),e.center.end(),load_center);return;
 }
 ++misses;
 original_wing_strip_quadrature(c,b,t,n,H,nx,ny,offset,points,area_weights,load_weights,wet_center,load_center);
 auto& e=entries[cursor];cursor=(cursor+1)%entries.size();e.valid=false;e.key=key;e.rows=points.size(0);e.cols=points.size(1);
 if(points.numel())e.points.assign(points.data(),points.data()+points.numel());else e.points.clear();
 if(area_weights.numel())e.area.assign(area_weights.data(),area_weights.data()+area_weights.numel());else e.area.clear();
 if(load_weights.numel())e.load.assign(load_weights.data(),load_weights.data()+load_weights.numel());else e.load.clear();std::copy_n(wet_center,2,e.wet.begin());std::copy_n(load_center,2,e.center.begin());e.valid=true;
}
"""
cached=OUT/'wing_quadrature_cached.cpp';cached.write_text('#include <array>\n#include <vector>\n#include <algorithm>\n#include <cstring>\n'+code)

for mode in ('plain','forced','slosh'):
    folder=OUT/mode;folder.mkdir(exist_ok=True)
    old=ROOT/'build/planar_water'/mode/'step_mex.cpp'
    step=old.read_text().replace('#include <array>','#include <array>\nvoid v14_wing_quadrature_statistics(double*,bool);',1)
    step=step.replace('v14_planar_water::calls.fill(0);','v14_planar_water::calls.fill(0);v14_wing_quadrature_statistics(nullptr,true);',1)
    output=6 if mode=='slosh' else 5
    marker=f'out[{output}]=mxCreateDoubleMatrix(2,1,mxREAL);for(int i=0;i<2;++i)mxGetPr(out[{output}])[i]=double(v14_planar_water::calls[i]);'
    assert marker in step
    step=step.replace(marker,marker.replace('Matrix(2,1','Matrix(4,1')+f'v14_wing_quadrature_statistics(mxGetPr(out[{output}])+2,false);')
    target=folder/'step_mex.cpp';target.write_text(step)
    build=(ROOT/'build/planar_water'/mode/'build.py').read_text().replace(repr(str(old)),repr(str(target)))
    old_binary='v14_planar_'+('step' if mode=='plain' else mode+'_step')
    binary='v14_compute_'+('step' if mode=='plain' else mode+'_step')
    build=build.replace("('"+old_binary+"',", "('"+binary+"',")
    marker="digest=hashlib.sha256(' '.join(flags).encode())"
    build=build.replace(marker,"files=["+repr(str(cached))+" if Path(f).name=='auv_wing_strip_quadrature.cpp' else f for f in files]\n"+marker)
    script=folder/'build.py';script.write_text(build)
    subprocess.run(['python3',str(script),'--output-dir',str(folder/'bin')],check=True,env=dict(os.environ,PYTHONPATH=str(ROOT)))
    temporary=ROOT/'compat'/(binary+'.new.mex');shutil.copy2(folder/'bin'/(binary+'.mex'),temporary);temporary.replace(ROOT/'compat'/(binary+'.mex'))

for suffix in ('','forced_','slosh_'):
    old='v14_planar_'+suffix+'fast_batch';new='v14_compute_'+suffix+'fast_batch'
    code=(ROOT/'matlab'/(old+'.m')).read_text().replace('='+old+'(', '='+new+'(',1)
    old_step='v14_planar_'+suffix+'step';new_step='v14_compute_'+suffix+'step'
    code=code.replace(']='+old_step+'(', ']='+new_step+'(',1)
    code=code.replace('P.transition=Q.transition;',"d.compute_optimization=struct('quadrature_cache_hits',water_stats(3),'quadrature_cache_misses',water_stats(4),'native_rhs',~isempty(execution.rhs_parameters));\nP.transition=Q.transition;")
    (ROOT/'matlab'/(new+'.m')).write_text(code)
print('Exact quadrature reuse built in separate integrators; original/planar binaries retained')
