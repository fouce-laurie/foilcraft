"""Wrap pure original Coder functions with exact, field-complete input caches.

No rounding, interpolation, tolerance or numerical expression changes. Keys
include every declared input field, without struct padding. Mutable array
inputs are saved after a miss and restored on a hit as well as the output.
"""
from pathlib import Path
import re

def generate(source: Path, output: Path, functions):
    output.mkdir(parents=True,exist_ok=True)
    types=dict(re.findall(r'struct (\w+)\s*\{(.*?)\};',(source/'auv_rhs_numeric_compiled_internal_types.h').read_text(),re.S))
    header='''#pragma once
#include "auv_rhs_numeric_compiled_internal_types.h"
#include <array>
#include <cstring>
#include <type_traits>
template<class T> struct ExactInput {
 static_assert(std::is_arithmetic_v<T>,"Cache keys must enumerate every field");
 static constexpr size_t size=sizeof(T);
 static void append(unsigned char*& at,const T& value){std::memcpy(at,&value,sizeof(T));at+=sizeof(T);}
};
template<class T,size_t N> struct ExactInput<T[N]> {
 static constexpr size_t size=N*ExactInput<T>::size;
 static void append(unsigned char*& at,const T(&value)[N]){for(size_t i=0;i<N;++i)ExactInput<T>::append(at,value[i]);}
};
'''
    emitted=set()
    def emit(kind):
        nonlocal header
        if kind not in types or kind in emitted:return
        fields=[]
        for declaration in types[kind].strip().split(';'):
            if not declaration.strip():continue
            match=re.fullmatch(r'\s*(\w+)\s+(\w+)(?:\[(\d+)\])?\s*',declaration)
            assert match,(kind,declaration)
            item,name,count=match.groups();emit(item);fields.append((item,name,count))
        header+=f'template<> struct ExactInput<{kind}> {{\n static constexpr size_t size='
        header+='+'.join(f'ExactInput<{item}{"["+count+"]" if count else ""}>::size' for item,_,count in fields)+';\n'
        header+=f' static void append(unsigned char*& at,const {kind}& value){{\n'
        for item,name,count in fields:
            header+=f'  ExactInput<{item}{"["+count+"]" if count else ""}>::append(at,value.{name});\n'
        header+=' }\n};\n';emitted.add(kind)
    replacements={}
    for name in functions:
        prototype=re.search(r'void '+name+r'\((.*?)\);',(source/(name+'.h')).read_text(),re.S).group(1)
        args=[]
        for declaration in prototype.split(','):
            match=re.fullmatch(r'\s*(const\s+)?(\w+)\s*(&)?\s*(\w+)(?:\[(\d+)\])?\s*',declaration)
            assert match,(name,declaration)
            const,kind,ref,key,count=match.groups();emit(kind)
            args.append(dict(kind=kind,name=key,count=count,mutable=not const and bool(count),ref=bool(ref)))
        result=args[-1];inputs=args[:-1]
        assert result['ref'] and result['kind'] in types
        for item in inputs:assert not item['ref'] or 'const' in prototype.split(',')[inputs.index(item)]
        code=(source/(name+'.cpp')).read_text()
        assert code.count('void '+name+'(')==1
        code=code.replace('void '+name+'(','static void '+name+'_uncached(',1)
        # The build copy must resolve local Coder headers before Octave headers.
        code=re.sub(r'#include "([^"]+)"',lambda m:'#include "'+str(source/m.group(1))+'"' if (source/m.group(1)).exists() else m.group(0),code)
        code='#include "exact_inputs_generated.hpp"\n'+code
        def key_type(item):return item['kind']+('['+item['count']+']' if item['count'] else '')
        key_size='+'.join(f'ExactInput<{key_type(item)}>::size' for item in inputs)
        code+=f'\nvoid {name}({prototype}){{\n'
        code+=f' constexpr size_t key_size={key_size};\n std::array<unsigned char,key_size> key;auto* at=key.data();\n'
        for item in inputs:
            if item['count']:
                code+=f' for(size_t i=0;i<{item["count"]};++i)ExactInput<{item["kind"]}>::append(at,{item["name"]}[i]);\n'
            else:code+=f' ExactInput<{item["kind"]}>::append(at,{item["name"]});\n'
        mutable=[item for item in inputs if item['mutable']]
        code+=f' struct Entry{{bool valid=false;std::array<unsigned char,key_size> key;{result["kind"]} result;'
        for item in mutable:code+=f'{key_type(item).split("[")[0]} after_{item["name"]}[{item["count"]}];'
        code+='};\n static thread_local std::array<Entry,8> entries;static thread_local size_t cursor=0;\n'
        code+=' for(const auto& entry:entries)if(entry.valid&&std::memcmp(entry.key.data(),key.data(),key_size)==0){\n'
        code+=f'  std::memcpy(&{result["name"]},&entry.result,sizeof({result["name"]}));\n'
        for item in mutable:code+=f'  std::memcpy({item["name"]},entry.after_{item["name"]},sizeof(entry.after_{item["name"]}));\n'
        code+='  return;\n }\n'
        code+=f' {name}_uncached('+','.join(item['name'] for item in args)+');\n'
        code+=' auto& entry=entries[cursor];cursor=(cursor+1)%entries.size();entry.key=key;\n'
        code+=f' std::memcpy(&entry.result,&{result["name"]},sizeof({result["name"]}));\n'
        for item in mutable:code+=f' std::memcpy(entry.after_{item["name"]},{item["name"]},sizeof(entry.after_{item["name"]}));\n'
        code+=' entry.valid=true;\n}\n'
        target=output/(name+'_cached.cpp');target.write_text(code);replacements[str(source/(name+'.cpp'))]=str(target)
    (output/'exact_inputs_generated.hpp').write_text(header)
    return replacements
