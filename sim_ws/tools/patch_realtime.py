#!/usr/bin/env python3
"""Deployment-only optimizations; original model/ and Coder equations stay intact."""
from pathlib import Path
import shutil
BASE=Path(__file__).resolve().parents[1]
d=BASE/'native/auv_model_v14/stonefish_v14'
source=BASE.parent/'动力学仿真/AUV_V14_Stonefish_源码与程序/auv_model_v14/stonefish_v14'
s=(d/'server.py').read_text()
needle='    def do_GET(self):\n'
if "self.path=='/api/identity'" not in s:
 s=s.replace(needle,needle+"        if self.path=='/api/identity':return self.send({'application':'auv_v14_native','deployment':str(ROOT),'pid':os.getpid()})\n")
s=s.replace("'deployment':str(ROOT)})", "'deployment':str(ROOT),'pid':os.getpid()})")
(d/'server.py').write_text(s)
# Derive the same native batch integration/diagnostics from the supplied code.
s=(source/'matlab/v14_fast_batch.m').read_text().replace('=v14_fast_batch(', '=v14_partial_native_batch(',1)
s=s.replace('[~,validated]=v14_performance_entries();','validated=v14_partial_ready();')
s=s.replace("strcmp(getenv('V14_VALIDATE_FAST_STEP'),'1')", "strcmp(getenv('V14_VALIDATE_PARTIAL'),'1')")
s=s.replace(" ready=isfield(T,'periodic_full_attitude') && T.periodic_full_attitude && ...\n  T.pitch_axis(1)<=-90 && T.pitch_axis(end)>=90 && T.roll_axis(1)<=-180 && T.roll_axis(end)>=180;",' % Every RK4 stage uses the original table/STL blending policy.')
s=s.replace(' T=auv_load_buoyancy_lookup(Q.buoy.lookup_path);', " T=auv_load_buoyancy_lookup(Q.buoy.lookup_path);\n if strcmp(Q.buoy.lookup_outside_policy,'mesh'),T.v14_mesh=auv_load_displacement_mesh(Q.buoy.mesh_path,Q.buoy.mesh_length_scale,Q.buoy.body_origin_mesh);end")
s=s.replace('state=v14_resolve_full_water_roundoff(state,Q);','% No water-volume snapping: preserve the original auv_step initial state.')
needle='[states,traces,last,lastmotion,snapshot]=v14_native_step('
pos=s.index(needle);end=s.index('\n',pos)
call=s[pos:end]
fallback=call+"""
if isempty(states)
 % Native integration has not committed any inputs. Retry from the start.
 [state,d,samples,P,time]=v14_fast_batch(state,command,dt,P,time,count);
 return;
end"""
s=s[:pos]+fallback+s[end:]
s=s.replace('d.command=command;d.transition_next=Q.transition;',"d.native_partial_batch=true;d.command=command;d.transition_next=Q.transition;")
(d/'matlab/v14_partial_native_batch.m').write_text(s)
shutil.copy2(BASE/'tools/v14_partial_ready.m',d/'matlab/v14_partial_ready.m')
s=(d/'matlab/v14_worker.m').read_text()
if 'if v14_partial_ready()' not in s:
 s=s.replace('    if v14_surface_ready()', '''    if v14_partial_ready() && ~disturbance.enabled && ~v14_slosh_demo_active(P)
     [state,d,samples,P,time]=v14_partial_native_batch(state,command,dt,P,time,count);
    elseif v14_surface_ready()''')
if 'packet.partial_batch' not in s:
 s=s.replace('  packet.visual=struct(', "  packet.partial_batch=struct('enabled',v14_partial_ready(),'active',isfield(d,'native_partial_batch') && d.native_partial_batch);\n  packet.visual=struct(")
 s=s.replace('packet.native_batch=fast &&', "packet.native_batch=isfield(d,'native_partial_batch') && d.native_partial_batch;packet.legacy_native_batch=fast &&")
(d/'matlab/v14_worker.m').write_text(s)
# Limit graphical frame submission only. Physics still uses every fixed sample.
s=(d/'cpp/viewer.cpp').read_text()
needle='  const auto frame_started=std::chrono::steady_clock::now();'
if 'V14_VIEWER_FPS' not in s:
 s=s.replace(needle,'''  static auto next_frame=std::chrono::steady_clock::now();
  static const double fps=[](){const char* value=std::getenv("V14_VIEWER_FPS");return value?std::clamp(std::atof(value),10.,120.):30.;}();
  std::this_thread::sleep_until(next_frame);
  next_frame=std::chrono::steady_clock::now()+std::chrono::duration_cast<std::chrono::steady_clock::duration>(std::chrono::duration<double>(1./fps));
'''+needle)
(d/'cpp/viewer.cpp').write_text(s)
print('Patched partial-table batch dispatch, instance identity, and display pacing.')

# Domain exit is a recoverable C++ status, not an exception through the MEX ABI.
# Every RK4 stage still checks the actual angle against the table.
s=(source/'cpp/native_lookup.hpp').read_text()
s=s.replace('struct LookupValue{', 'struct V14LookupOutside {};\nstruct LookupValue{')
s=s.replace('mexErrMsgTxt("V14 native lookup domain mismatch")','throw V14LookupOutside{}').replace('mexErrMsgTxt("Native step requires lookup inside canonical attitude domain")','throw V14LookupOutside{}')
shutil.copy2(BASE/'tools/native_mesh_lookup.hpp',d/'cpp/native_mesh_lookup.hpp')
s=s.replace('class NativeLookup {', '#include "native_mesh_lookup.hpp"\nclass NativeLookup {')
s=s.replace(' double full_;', ' const mxArray* mesh_=nullptr;\n double full_;')
s=s.replace('  np_=mxGetNumberOfElements', '  mesh_=mxGetField(a,0,"v14_mesh");\n  np_=mxGetNumberOfElements')
s=s.replace('if(p<pa_[0]||p>pa_[np_-1]||r<ra_[0]||r>ra_[nr_-1])throw V14LookupOutside{};\n  if(refinements_', '''if(p<pa_[0]||p>pa_[np_-1]||r<ra_[0]||r>ra_[nr_-1]){
   if(!mesh_)throw V14LookupOutside{};
   auto actual=v14_mesh_value(mesh_,p,r,z);
   const double bp=std::clamp(p,pa_[0],pa_[np_-1]),br=std::clamp(r,ra_[0],ra_[nr_-1]);
   const double distance=std::max(std::abs(p-bp),std::abs(r-br));
   if(width>0 && distance<width){double w=distance/width;w=w*w*(3-2*w);return mix(table(bp,br,z),actual,w);}
   return actual;
  }
  if(refinements_''')
(d/'cpp/native_lookup.hpp').write_text(s)
s=(source/'cpp/native_step_mex.cpp').read_text()
s=s.replace('void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){', 'void mexFunction(int nl,mxArray** out,int nr,const mxArray** in){\n for(int i=0;i<nl;++i)out[i]=nullptr;\n try {')
end=s.rfind('}')
s=s[:end]+""" }catch(const V14LookupOutside&){
  v14_capture_enabled=false;
  if(v14_captured_snapshot){mxDestroyArray(v14_captured_snapshot);v14_captured_snapshot=nullptr;}
  for(int i=0;i<nl;++i){if(out[i])mxDestroyArray(out[i]);out[i]=mxCreateDoubleMatrix(0,0,mxREAL);}
 }
"""+s[end:]
(d/'cpp/native_step_mex.cpp').write_text(s)

# The exact-clip .cpp is included as a header; include its bytes in the native
# object-cache key so future source updates cannot reuse stale objects.
builder=d/'build_native.py'
text=builder.read_text()
if "headers.append(ROOT.parent/'accelerators/auv_exact_clip_mex.cpp')" not in text:
 text=text.replace("if args.cpu_native:flags+=", "headers.append(ROOT.parent/'accelerators/auv_exact_clip_mex.cpp')\nif args.cpu_native:flags+=")
 builder.write_text(text)
