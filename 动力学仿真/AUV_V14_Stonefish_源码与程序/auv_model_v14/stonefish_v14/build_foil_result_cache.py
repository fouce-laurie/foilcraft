"""Generate a complete input key for the pure generated side-foil force unit."""
from pathlib import Path
import re


def generate(source: Path, workspace: Path, target: Path):
    types = dict(re.findall(r'struct (\w+)\s*\{(.*?)\};',
                            (source / 'auv_rhs_numeric_compiled_internal_types.h').read_text(), re.S))
    header = '''#include "TYPES_HEADER"
#include <array>
#include <vector>
#include <type_traits>
#include <cstring>
namespace v14_foil_result_key {
template<class T>struct Input {
 static_assert(std::is_arithmetic_v<T>,"Enumerate all input fields");
 static constexpr size_t size=sizeof(T);
 static void put(unsigned char*& at,const T& value){std::memcpy(at,&value,sizeof(T));at+=sizeof(T);}
};
template<class T,size_t N>struct Input<T[N]>{
 static constexpr size_t size=N*Input<T>::size;
 static void put(unsigned char*& at,const T(&value)[N]){for(size_t i=0;i<N;++i)Input<T>::put(at,value[i]);}
};
'''.replace('TYPES_HEADER', str(source / 'auv_rhs_numeric_compiled_internal_types.h'))
    emitted = set()

    def emit(kind):
        nonlocal header
        if kind not in types or kind in emitted:
            return
        fields = []
        for item in types[kind].split(';'):
            if not item.strip():
                continue
            match = re.fullmatch(r'\s*(\w+)\s+(\w+)(?:\[(\d+)\])?\s*', item)
            assert match, (kind, item)
            field_kind, name, count = match.groups()
            emit(field_kind)
            fields.append((field_kind + ('[' + count + ']' if count else ''), name))
        header += 'template<>struct Input<' + kind + '>{\nstatic constexpr size_t size='
        header += '+'.join('Input<' + item + '>::size' for item, _ in fields) + ';\n'
        header += 'static void put(unsigned char*& at,const ' + kind + '& value){\n'
        header += ''.join('Input<' + item + '>::put(at,value.' + name + ');\n' for item, name in fields)
        header += '}};\n'
        emitted.add(kind)

    prototype = re.search(r'void auv_foil_batch_compiled\((.*?)\);',
                          (source / 'auv_foil_batch_compiled.h').read_text(), re.S)[1]
    declarations, start, depth = [], 0, 0
    for index, character in enumerate(prototype):
        if character == '<':
            depth += 1
        elif character == '>':
            depth -= 1
        elif character == ',' and depth == 0:
            declarations.append(prototype[start:index].strip())
            start = index + 1
    declarations.append(prototype[start:].strip())
    arguments = []
    for declaration in declarations:
        dynamic = re.fullmatch(r'const\s+coder::array<real_T,\s*(\d)U>\s*&\s*(\w+)', declaration)
        if dynamic:
            dimensions, name = dynamic.groups()
            arguments.append(dict(name=name, dimensions=int(dimensions)))
        else:
            match = re.fullmatch(r'(?:const\s+)?(\w+)\s*(&)?\s*(\w+)(?:\[(\d+)\])?', declaration)
            assert match, declaration
            kind, _, name, count = match.groups()
            emit(kind)
            arguments.append(dict(name=name, kind=kind, count=int(count) if count else None))
    assert [a['name'] for a in arguments[-2:]] == ['tau', 'aux']
    inputs = arguments[:-2]
    fixed_size, append = [], []
    dynamic_size = []
    for item in inputs:
        name = item['name']
        if 'dimensions' in item:
            fixed_size.append(str(item['dimensions']) + '*sizeof(int32_T)')
            for dim in range(item['dimensions']):
                append.append('{const int32_T size=' + name + '.size(' + str(dim) + ');Input<int32_T>::put(at,size);}')
            dynamic_size.append(name + '.numel()*sizeof(double)')
            append.append('if(' + name + '.numel()){std::memcpy(at,' + name + '.data(),' + name + '.numel()*sizeof(double));at+=' + name + '.numel()*sizeof(double);}')
        else:
            kind = item['kind']
            fixed_size.append(('%d*' % item['count'] if item['count'] else '') + 'Input<' + kind + '>::size')
            if item['count']:
                append.append('for(size_t i=0;i<' + str(item['count']) + ';++i)Input<' + kind + '>::put(at,' + name + '[i]);')
            else:
                append.append('Input<' + kind + '>::put(at,' + name + ');')
    header += '}\n'
    code = workspace.read_text()
    assert code.count('void auv_foil_batch_compiled(') == 1
    code = code.replace('void auv_foil_batch_compiled(', 'static void original_side_foil_force(', 1)
    code = header + code
    code += '''
namespace v14_foil_result_cache {
struct Entry {bool valid=false;std::vector<unsigned char> key;std::array<double,6> tau{};std::array<double,3> aux{};};
static thread_local std::array<Entry,8> entries;
static thread_local std::vector<unsigned char> scratch;
static thread_local size_t cursor=0,hits=0,misses=0;
}
void v14_foil_result_statistics(double* out,bool reset){using namespace v14_foil_result_cache;if(reset){hits=misses=0;return;}out[0]=double(hits);out[1]=double(misses);}
'''
    code += '\nvoid auv_foil_batch_compiled(' + prototype + '){\n'
    code += 'using namespace v14_foil_result_cache;using namespace v14_foil_result_key;\n'
    code += 'scratch.resize(' + '+'.join(fixed_size + dynamic_size) + ');auto* at=scratch.data();\n'
    code += '\n'.join(append) + '\n'
    code += '''for(const auto& e:entries)if(e.valid&&e.key.size()==scratch.size()&&std::memcmp(e.key.data(),scratch.data(),scratch.size())==0){++hits;std::copy_n(e.tau.begin(),6,tau);std::copy_n(e.aux.begin(),3,aux);return;}
++misses;
'''
    code += 'original_side_foil_force(' + ','.join(a['name'] for a in arguments) + ');\n'
    code += '''auto& e=entries[cursor];cursor=(cursor+1)%entries.size();e.valid=false;e.key=scratch;std::copy_n(tau,6,e.tau.begin());std::copy_n(aux,3,e.aux.begin());e.valid=true;
}
'''
    target.write_text(code)
