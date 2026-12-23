"""Cache only body-fixed strip geometry; retain all pose-dependent mass math."""
from pathlib import Path
import os
import shutil
import subprocess
import re

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'accelerators/generated_v14_rhs/build_rhs'
OUT = ROOT / 'build/added_mass_optimization'
OUT.mkdir(parents=True, exist_ok=True)
code = (SOURCE / 'auv_added_mass_compiled.cpp').read_text()
cache = '''
namespace v14_mass_geometry {
struct Strip {bool diagonal=false;std::array<double,3> point{};std::array<double,36> local{},J{};};
struct Entry {bool valid=false,ready=false;unsigned long long age=0;std::array<double,23> key{};std::vector<Strip> strips;};
static thread_local std::array<Entry,24> entries;
static thread_local unsigned long long clock=0;
static Entry& get(const double* r,const double* Q,const double* dimensions,double axis,const double* density,double count){
 std::array<double,23> key{};std::copy_n(r,3,key.begin());std::copy_n(Q,9,key.begin()+3);std::copy_n(dimensions,3,key.begin()+12);
 key[15]=axis;std::copy_n(density,6,key.begin()+16);key[22]=count;
 for(auto& e:entries)if(e.valid&&std::memcmp(key.data(),e.key.data(),sizeof(key))==0){e.age=++clock;return e;}
 auto* victim=&entries[0];for(auto& e:entries)if(!e.valid){victim=&e;break;}else if(e.age<victim->age)victim=&e;
 victim->valid=true;victim->ready=false;victim->age=++clock;victim->key=key;victim->strips.resize(size_t(2*std::ceil(count/2.)));return *victim;
}
}
'''
marker = '// Function Definitions'
assert code.count(marker) == 1
code = code.replace(marker, cache + '\n' + marker)
start = code.index('static real_T strip_part(', code.index('// Function Definitions'))
end = code.index('\nvoid auv_added_mass_compiled(', start)
body = code[start:end]
marker = '  ds_tmp = dimensions[static_cast<int32_T>(axis) - 1];'
assert body.count(marker) == 1
body = body.replace(marker, '  auto& geometry_cache=v14_mass_geometry::get(r,Q,dimensions,axis,density,A_strip_count);\n' + marker)
point_start = body.index('        section[0] = 0.0;')
point_end = body.index('        if (!A_surface_enable)', point_start)
original = body[point_start:point_end]
replacement = '''        auto& static_strip=geometry_cache.strips[2*k+side_index];
        if(geometry_cache.ready){std::copy_n(static_strip.point.begin(),3,point);}else{
''' + original + '''        std::copy_n(point,3,static_strip.point.begin());}
'''
body = body[:point_start] + replacement + body[point_end:]
matrix_start = body.index('        std::memset(&local[0], 0, 36U * sizeof(real_T));')
matrix_end = body.index('        for (int32_T i1{0}; i1 < 6; i1++) {', matrix_start)
original = body[matrix_start:matrix_end]
replacement = '''        if(geometry_cache.ready){std::copy_n(static_strip.local.begin(),36,local);std::copy_n(static_strip.J.begin(),36,J);}else{
''' + original + '''        std::copy_n(local,36,static_strip.local.begin());std::copy_n(J,36,static_strip.J.begin());
        static_strip.diagonal=std::all_of(J,J+36,[](double v){return std::isfinite(v);});
        for(int row=0;row<6;++row)for(int col=0;col<6;++col)if(row!=col&&local[row+6*col]!=0.)static_strip.diagonal=false;
        }
'''
body = body[:matrix_start] + replacement + body[matrix_end:]
assert body.count('  return wet;') == 1
body = body.replace('  return wet;', '  geometry_cache.ready=true;\n  return wet;')

# A diagonal local mass matrix has one nonzero contributor per column.
# Keep the +0 reduction seed and the original multiplication association.
# The second (dense) matrix product remains exactly the original loop.
original="""            for (b_j = 0; b_j < 6; b_j++) {
              j += J[b_j + 6 * i1] * (a * local[b_j + 6 * i2]);
            }"""
assert body.count(original)==1
body=body.replace(original,"""            if(static_strip.diagonal&&std::isfinite(a)){
              j=0.0+J[i2+6*i1]*(a*local[i2+6*i2]);
            }else{
"""+original+"\n            }")

code = code[:start] + body + code[end:]

original="""      for (d_J_tmp = 0; d_J_tmp < 6; d_J_tmp++) {
        v += J[d_J_tmp + 6 * i] * (a * b[d_J_tmp + 6 * k]);
      }"""
assert code.count(original)==1
# For ellipsoids b is assembled from exactly six diagonal entries.
start=code.index('static real_T ellipsoid_part(',code.index('// Function Definitions'))
where=code.index('  for (int32_T i{0}; i < 6; i++) {',start)
code=code[:where]+"  const bool diagonal_product=std::isfinite(a)&&std::all_of(J,J+36,[](double x){return std::isfinite(x);});\n"+code[where:]
code=code.replace(original,"""      if(diagonal_product){v=0.0+J[k+6*i]*(a*b[k+6*k]);}else{
"""+original+"\n      }")

code = '#include <array>\n#include <vector>\n#include <cmath>\n#include <algorithm>\n#include <cstring>\n' + code
code = re.sub(r'#include "([^"]+)"', lambda m: '#include "' + str(SOURCE / m[1]) + '"' if (SOURCE / m[1]).exists() else m[0], code)
cached = OUT / 'added_mass_cached.cpp'
cached.write_text(code)
for mode in ('plain', 'forced', 'slosh'):
    folder = OUT / mode
    folder.mkdir(exist_ok=True)
    build = (ROOT / 'build/compute_optimization' / mode / 'build.py').read_text()
    old = 'v14_compute_' + ('step' if mode == 'plain' else mode + '_step')
    new = 'v14_mass_' + ('step' if mode == 'plain' else mode + '_step')
    build = build.replace("('" + old + "',", "('" + new + "',")
    marker = "digest=hashlib.sha256(' '.join(flags).encode())"
    assert marker in build
    build = build.replace(marker, "files=[" + repr(str(cached)) + " if Path(f).name=='auv_added_mass_compiled.cpp' else f for f in files]\n" + marker)
    script = folder / 'build.py'
    script.write_text(build)
    subprocess.run(['python3', str(script), '--output-dir', str(folder / 'bin')], check=True, env=dict(os.environ, PYTHONPATH=str(ROOT)))
    temporary = ROOT / 'compat' / (new + '.new.mex')
    shutil.copy2(folder / 'bin' / (new + '.mex'), temporary)
    temporary.replace(ROOT / 'compat' / (new + '.mex'))
for suffix in ('', 'forced_', 'slosh_'):
    old = 'v14_diag_' + suffix + 'fast_batch'
    new = 'v14_mass_' + suffix + 'fast_batch'
    code = (ROOT / 'matlab' / (old + '.m')).read_text().replace('=' + old + '(', '=' + new + '(', 1)
    code = code.replace(']=v14_compute_' + suffix + 'step(', ']=v14_mass_' + suffix + 'step(')
    (ROOT / 'matlab' / (new + '.m')).write_text(code)
print('Separate added-mass integrators built; wet fractions and all mass reductions retained')
