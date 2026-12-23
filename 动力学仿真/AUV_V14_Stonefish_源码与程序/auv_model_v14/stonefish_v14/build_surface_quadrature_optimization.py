"""Reuse the complete side-foil rule, including its full grid clipping path."""
from pathlib import Path
import os
import re
from build_foil_result_cache import generate
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'accelerators/generated_v14_rhs/build_rhs'
OUT = ROOT / 'build/surface_quadrature_optimization'
OUT.mkdir(parents=True, exist_ok=True)
code = (SOURCE / 'rhs_force_side_wings.cpp').read_text()
signature = re.search(r'real_T auv_foil_surface_quadrature\((.*?)\)\s*\{', code, re.S)
assert signature
prototype = signature[1]
code = code.replace('real_T auv_foil_surface_quadrature(', 'static real_T original_surface_quadrature(', 1)
code = re.sub(r'#include "([^"]+)"', lambda m: '#include "' + str(SOURCE / m[1]) + '"' if (SOURCE / m[1]).exists() else m[0], code)
code = '#include <array>\n#include <vector>\n#include <algorithm>\n#include <cstring>\n' + code
code += '''
namespace v14_surface_rule_cache {
struct Entry {
 bool valid=false,enabled=false,strip=false;
 std::array<double,17> key{};double wet=0.;int rows=0,cols=0;
 std::vector<double> points,weights;
};
static thread_local std::array<Entry,16> entries;
static thread_local size_t cursor=0,hits=0,misses=0;
}
void v14_surface_rule_statistics(double* out,bool reset){
 using namespace v14_surface_rule_cache;
 if(reset){hits=misses=0;return;}out[0]=double(hits);out[1]=double(misses);
}
'''
code += 'real_T auv_foil_surface_quadrature(' + prototype + '''){
 using namespace v14_surface_rule_cache;
 if(P_surface_foil_strip_enable)return original_surface_quadrature(foil_span,foil_chord,foil_thickness,R,normal,H,P_surface_enable,P_surface_foil_strip_enable,c_P_surface_foil_quadrature_sub,points,weights);
 std::array<double,17> key{};key[0]=foil_span;key[1]=foil_chord;key[2]=foil_thickness;
 std::copy_n(R,9,key.begin()+3);std::copy_n(normal,3,key.begin()+12);key[15]=H;key[16]=c_P_surface_foil_quadrature_sub;
 for(const auto& e:entries)if(e.valid&&e.enabled==P_surface_enable&&e.strip==P_surface_foil_strip_enable&&std::memcmp(e.key.data(),key.data(),sizeof(key))==0){
  ++hits;points.set_size(e.rows,e.cols);weights.set_size(e.weights.size());
  if(!e.points.empty())std::copy(e.points.begin(),e.points.end(),points.data());
  if(!e.weights.empty())std::copy(e.weights.begin(),e.weights.end(),weights.data());return e.wet;
 }
 ++misses;
 const double wet=original_surface_quadrature(foil_span,foil_chord,foil_thickness,R,normal,H,P_surface_enable,P_surface_foil_strip_enable,c_P_surface_foil_quadrature_sub,points,weights);
 auto& e=entries[cursor];cursor=(cursor+1)%entries.size();e.valid=false;e.key=key;e.enabled=P_surface_enable;e.strip=P_surface_foil_strip_enable;
 e.rows=points.size(0);e.cols=points.size(1);e.wet=wet;
 if(points.numel())e.points.assign(points.data(),points.data()+points.numel());else e.points.clear();
 if(weights.numel())e.weights.assign(weights.data(),weights.data()+weights.numel());else e.weights.clear();e.valid=true;return wet;
}
'''
cached = OUT / 'side_surface_cached.cpp'
cached.write_text(code)
foil_cached = OUT / 'side_force_cached.cpp'
generate(SOURCE, ROOT / 'build/workspace_optimization/foil_workspace.cpp', foil_cached)
for mode in ('plain', 'forced', 'slosh'):
    folder = OUT / mode
    folder.mkdir(exist_ok=True)
    original = ROOT / 'build/compute_optimization' / mode / 'step_mex.cpp'
    step = original.read_text().replace('#include <array>', '#include <array>\nvoid v14_surface_rule_statistics(double*,bool);\nvoid v14_foil_result_statistics(double*,bool);', 1)
    step = step.replace('v14_wing_quadrature_statistics(nullptr,true);', 'v14_wing_quadrature_statistics(nullptr,true);v14_surface_rule_statistics(nullptr,true);v14_foil_result_statistics(nullptr,true);', 1)
    output = 6 if mode == 'slosh' else 5
    marker = f'out[{output}]=mxCreateDoubleMatrix(4,1,mxREAL);'
    assert marker in step
    step = step.replace(marker, marker.replace('Matrix(4,1', 'Matrix(8,1'))
    marker = f'v14_wing_quadrature_statistics(mxGetPr(out[{output}])+2,false);'
    step = step.replace(marker, marker + f'v14_surface_rule_statistics(mxGetPr(out[{output}])+4,false);v14_foil_result_statistics(mxGetPr(out[{output}])+6,false);')
    target = folder / 'step_mex.cpp'
    target.write_text(step)
    build = (ROOT / 'build/workspace_optimization' / mode / 'build.py').read_text().replace(str(original), str(target))
    old = 'v14_workspace_' + ('step' if mode == 'plain' else mode + '_step')
    new = 'v14_surface_' + ('step' if mode == 'plain' else mode + '_step')
    build = build.replace("('" + old + "',", "('" + new + "',")
    marker = "digest=hashlib.sha256(' '.join(flags).encode())"
    build = build.replace(marker, "files=[" + repr(str(cached)) + " if Path(f).name=='rhs_force_side_wings.cpp' else f for f in files]\n" + marker)
    build = build.replace(marker, "files=[" + repr(str(foil_cached)) + " if Path(f).name=='foil_workspace.cpp' else f for f in files]\n" + marker)
    script = folder / 'build.py'
    script.write_text(build)
    subprocess.run(['python3', str(script), '--output-dir', str(folder / 'bin')], check=True, env=dict(os.environ, PYTHONPATH=str(ROOT)))
    temporary = ROOT / 'compat' / (new + '.new.mex')
    shutil.copy2(folder / 'bin' / (new + '.mex'), temporary)
    temporary.replace(ROOT / 'compat' / (new + '.mex'))
for suffix in ('', 'forced_', 'slosh_'):
    old = 'v14_reduce_' + suffix + 'fast_batch'
    new = 'v14_surface_' + suffix + 'fast_batch'
    code = (ROOT / 'matlab' / (old + '.m')).read_text().replace('=' + old + '(', '=' + new + '(', 1)
    code = code.replace(']=v14_workspace_' + suffix + 'step(', ']=v14_surface_' + suffix + 'step(')
    code = code.replace('P.transition=Q.transition;', "d.compute_optimization.surface_rule_hits=water_stats(5);d.compute_optimization.surface_rule_misses=water_stats(6);d.compute_optimization.foil_force_hits=water_stats(7);d.compute_optimization.foil_force_misses=water_stats(8);\nP.transition=Q.transition;")
    (ROOT / 'matlab' / (new + '.m')).write_text(code)
print('Complete side-foil quadrature reuse built; both original integration rules preserved')
