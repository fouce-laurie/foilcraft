"""Generate output adapters for the original Coder diagnostic POD types."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'accelerators/generated_v14_rhs/build_rhs'
types=dict(re.findall(r'struct (\w+)\s*\{(.*?)\};',(SOURCE/'auv_rhs_numeric_compiled_internal_types.h').read_text(),re.S))
rename={'c_side_wing_rotation_requested_':'side_wing_rotation_requested_deg'}
text='''#pragma once
#include "auv_rhs_numeric_compiled_internal_types.h"
#include <algorithm>
#include <string>
extern thread_local bool v14_capture_enabled;
extern thread_local mxArray* v14_captured_snapshot;
inline mxArray* snapshot_write(double v){return mxCreateDoubleScalar(v);}
inline mxArray* snapshot_write(bool v){return mxCreateLogicalScalar(v);}
template<size_t N> inline mxArray* snapshot_write(const char(&v)[N]){return mxCreateString(std::string(v,N).c_str());}
template<size_t N> inline mxArray* snapshot_write(const double(&v)[N]){auto* a=mxCreateDoubleMatrix(N==9?3:N==36?6:N,N==9?3:N==36?6:1,mxREAL);std::copy_n(v,N,mxGetPr(a));return a;}
template<size_t N> inline mxArray* snapshot_write(const bool(&v)[N]){auto* a=mxCreateLogicalMatrix(N,1);std::copy_n(v,N,mxGetLogicals(a));return a;}
'''
written=set()
def emit(name):
 global text
 if name in written:return
 fields=[]
 for declaration in types[name].strip().split(';'):
  if not declaration.strip():continue
  m=re.fullmatch(r'\s*(\w+)\s+(\w+)(?:\[(\d+)\])?\s*',declaration);assert m,(name,declaration)
  kind,field,count=m.groups();fields.append((kind,field,count))
  if kind in types:emit(kind)
 text+=f'inline mxArray* snapshot_write(const {name}& v){{\n'
 text+='const char* names[]={'+','.join('"'+rename.get(f,f)+'"' for _,f,_ in fields)+'};\nauto* a=mxCreateStructMatrix(1,1,'+str(len(fields))+',names);\n'
 for kind,field,count in fields:
  key=rename.get(field,field)
  if field=='added_mass_parts':
   text+='mwSize dims[]={6,6,14};auto* parts=mxCreateNumericArray(3,dims,mxDOUBLE_CLASS,mxREAL);std::copy_n(v.added_mass_parts,504,mxGetPr(parts));mxSetField(a,0,"added_mass_parts",parts);\n'
  elif field=='pump_wrenches_b':
   text+='auto* jets=mxCreateDoubleMatrix(6,2,mxREAL);std::copy_n(v.pump_wrenches_b,12,mxGetPr(jets));mxSetField(a,0,"pump_wrenches_b",jets);\n'
  else:text+=f'mxSetField(a,0,"{key}",snapshot_write(v.{field}));\n'
 text+='return a;}\n';written.add(name)
for name in ['rc_struct_T','hc_struct_T','jc_struct_T','uc_struct_T']:emit(name)
text+='''inline void v14_capture_snapshot(const rc_struct_T& context,const hc_struct_T& water,const jc_struct_T& flood,const uc_struct_T& matrices){
 if(!v14_capture_enabled)return;
 const char* names[]={"context","water","flood","matrices"};
 v14_captured_snapshot=mxCreateStructMatrix(1,1,4,names);
 mxSetField(v14_captured_snapshot,0,"context",snapshot_write(context));
 mxSetField(v14_captured_snapshot,0,"water",snapshot_write(water));
 mxSetField(v14_captured_snapshot,0,"flood",snapshot_write(flood));
 mxSetField(v14_captured_snapshot,0,"matrices",snapshot_write(matrices));
}
'''
target=ROOT/'build/step_trace/native_snapshot_generated.hpp';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(text)
