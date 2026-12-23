"""Reuse generated foil scratch buffers; preserve all sizes and assignments."""
from pathlib import Path
import os
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'accelerators/generated_v14_rhs/build_rhs'
OUT = ROOT / 'build/workspace_optimization'
OUT.mkdir(parents=True, exist_ok=True)
code = (SOURCE / 'auv_foil_batch_compiled.cpp').read_text()
pattern = r'^( +)(coder::array<[^\n;]+>\s+[A-Za-z_]\w*;)$'
def retain(match):
    indent,declaration=match.groups()
    name=re.search(r'([A-Za-z_]\w*);$',declaration)[1]
    return indent+'static thread_local '+declaration+'\n'+indent+'static thread_local bool registered_'+name+'=false;\n'+indent+'V14BufferLifetime<decltype('+name+')> lifetime_'+name+'('+name+',registered_'+name+');'
code, count = re.subn(pattern, retain, code, flags=re.M)
assert count == 66, 'Generated scratch-buffer declarations changed; inspect before rebuilding'
code = re.sub(r'#include "([^"]+)"', lambda m: '#include "' + str(SOURCE / m[1]) + '"' if (SOURCE / m[1]).exists() else m[0], code)

# coder::array uses mxMalloc: make owned scratch allocations persistent before
# each MEX return and release them while the MEX API is still available.
lifetime=r"""
#include <mex.h>
#include <vector>
#include <new>
struct V14BufferRecord {void* array;void(*release)(void*);bool* registered;};
static thread_local bool v14_buffers_hooked=false;
static thread_local std::vector<V14BufferRecord> v14_buffer_records;
static void v14_release_buffers(){for(auto it=v14_buffer_records.rbegin();it!=v14_buffer_records.rend();++it){it->release(it->array);*it->registered=false;}v14_buffer_records.clear();v14_buffers_hooked=false;}
template<class Array>struct V14BufferLifetime{
 Array& value;
 static void release(void* raw){auto* a=static_cast<Array*>(raw);a->~Array();new(a)Array();}
 V14BufferLifetime(Array& array,bool& registered):value(array){
  if(!v14_buffers_hooked){mexAtExit(v14_release_buffers);v14_buffers_hooked=true;}
  if(!registered){v14_buffer_records.push_back({&value,release,&registered});registered=true;}
 }
 ~V14BufferLifetime(){if(value.is_owner()&&value.data())mexMakeMemoryPersistent(value.data());}
};
"""
code=lifetime+code

cached = OUT / 'foil_workspace.cpp'
cached.write_text(code)
for mode in ('plain', 'forced', 'slosh'):
    folder = OUT / mode
    folder.mkdir(exist_ok=True)
    build = (ROOT / 'build/added_mass_optimization' / mode / 'build.py').read_text()
    old = 'v14_mass_' + ('step' if mode == 'plain' else mode + '_step')
    new = 'v14_workspace_' + ('step' if mode == 'plain' else mode + '_step')
    build = build.replace("('" + old + "',", "('" + new + "',")
    marker = "digest=hashlib.sha256(' '.join(flags).encode())"
    assert marker in build
    build = build.replace(marker, "files=[" + repr(str(cached)) + " if Path(f).name=='auv_foil_batch_compiled.cpp' else f for f in files]\n" + marker)
    script = folder / 'build.py'
    script.write_text(build)
    subprocess.run(['python3', str(script), '--output-dir', str(folder / 'bin')], check=True, env=dict(os.environ, PYTHONPATH=str(ROOT)))
    temporary = ROOT / 'compat' / (new + '.new.mex')
    shutil.copy2(folder / 'bin' / (new + '.mex'), temporary)
    temporary.replace(ROOT / 'compat' / (new + '.mex'))
for suffix in ('', 'forced_', 'slosh_'):
    old = 'v14_mass_' + suffix + 'fast_batch'
    new = 'v14_workspace_' + suffix + 'fast_batch'
    code = (ROOT / 'matlab' / (old + '.m')).read_text().replace('=' + old + '(', '=' + new + '(', 1)
    code = code.replace(']=v14_mass_' + suffix + 'step(', ']=v14_workspace_' + suffix + 'step(')
    (ROOT / 'matlab' / (new + '.m')).write_text(code)
print('Separate kernels built with 66 reusable foil scratch buffers')
