"""Reuse the source diagnostic assembly with state-local native observations."""
from pathlib import Path
import subprocess,os
ROOT=Path(__file__).resolve().parent
source=(ROOT.parent/'model/auv_dynamics_rhs.m').read_text()
source=source.replace('function [f,diagnostics]=auv_dynamics_rhs(state,command,P,time)',
                      'function [f,diagnostics]=v14_rhs_diagnostics(state,command,P,time,snapshot)')
source=source.replace('state=auv_flood_initialize(state,P);','''state=auv_flood_initialize(state,P);
% POD fields omitted from the numeric RHS are restored for the complete GUI.
flood=snapshot.flood;
if ~P.flood.enable,flood.status='disabled';
elseif P.flood.capacity_m3-state(13)<=P.flood.volume_tolerance_m3 && state(14)<=P.flood.volume_tolerance_m3 && flood.vent_wet_fraction>=1
 flood.status='flooded_circulation';
elseif flood.vent_air_fraction>0,flood.status='ventilated_drain_or_exchange';
else,flood.status='submerged_water_air_exchange';end
snapshot.flood=flood;snapshot.matrices.flood=flood;snapshot.matrices.command=command;''',1)
replacements={
 'P.evaluation.context=auv_force_context(state,command,P);':'P.evaluation.context=snapshot.context;',
 'P.evaluation.water=auv_flood_mass_properties(state,P,[],[],command);':'P.evaluation.water=snapshot.water;',
 'P.evaluation.flood=auv_flood_system(state,command,P,time);':'P.evaluation.flood=snapshot.flood;',
 'matrices=auv_6dof_matrices(state,command,P,time);':'matrices=snapshot.matrices;',
 '[tau,detail]=P.dynamics.force_model(state,command,P,time);':'[tau,detail]=v14_force_moment(state,command,P,time);',
}
for old,new in replacements.items():
 assert source.count(old)==1,old
 source=source.replace(old,new)
(ROOT/'matlab/v14_rhs_diagnostics.m').write_text('% Generated from model/auv_dynamics_rhs.m; no physical equations replaced.\n'+source)
source=(ROOT.parent/'model/auv_force_moment.m').read_text().replace('function [tau,detail]=auv_force_moment(', 'function [tau,detail]=v14_force_moment(',1)
marker='    else\n        [part,info]=terms(j).model(state,command,P,time);'
assert source.count(marker)==1
source=source.replace(marker,"    elseif isequal(terms(j).model,@auv_force_retained_water)\n        [part,info]=v14_retained_diagnostics(state,command,P,time);\n    elseif isequal(terms(j).model,@auv_force_side_wings)\n        [part,info]=v14_side_wings(state,command,P,time);"+marker)
(ROOT/'matlab/v14_force_moment.m').write_text('% Generated from model/auv_force_moment.m.\n'+source)
source=(ROOT.parent/'model/forces/auv_force_side_wings.m').read_text().replace('function [tau,detail]=auv_force_side_wings(', 'function [tau,detail]=v14_side_wings(',1)
start=source.index('function [tau,aux,detail]=foil_wrench_point(')
body=source.index('\n',start)+1
end=source.index('\nfunction d=empty_foil_formula()',body)
replacement='''% Numeric polar and point wrench use the original formula in C++.
if isfield(P,'execution'),h=P.execution.side_hydro;K=P.execution.side_parameters;
else,[h,K]=auv_foil_batch_numeric_parameters(hydro,P);end
[tau,aux,detail]=v14_foil_point(v_origin,omega,r_cp,R_bw,h,foil,inc,imm,K,H,rdot_cp,distributed);
end
'''
source=source[:body]+replacement+source[end:]
(ROOT/'matlab/v14_side_wings.m').write_text('% Generated from model/forces/auv_force_side_wings.m.\n'+source)
for original,name in [('model/forces/auv_force_retained_water.m','v14_retained_diagnostics'),('model/auv_cabin_retained_model.m','v14_cabin_retained_diagnostics')]:
 source=(ROOT.parent/original).read_text()
 old_name='auv_force_retained_water' if 'forces/' in original else 'auv_cabin_retained_model'
 source=source.replace('='+old_name+'(', '='+name+'(',1)
 target='cabin' if 'forces/' in original else 'w'
 old=target+'=auv_flood_mass_properties(state,P,[],[],command);'
 assert source.count(old)==1
 source=source.replace(old,"if isfield(P,'evaluation') && isfield(P.evaluation,'water'),"+target+"=P.evaluation.water;\nelse,"+old+'end')
 if 'forces/' in original:source=source.replace('auv_cabin_retained_model(state,command,P,time)','v14_cabin_retained_diagnostics(state,command,P,time)')
 (ROOT/'matlab'/(name+'.m')).write_text('% Generated diagnostic assembly; reuse the same-state water observation.\n'+source)
if os.environ.get('V14_DIAGNOSTICS_NO_RECOMPILE')=='1':raise SystemExit(0)
target=ROOT/'compat/v14_foil_point.new.mex'
subprocess.run(['g++','-std=c++17','-O2','-fno-fast-math','-ffp-contract=off','-fPIC','-shared',
 '-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),str(ROOT/'cpp/foil_point_mex.cpp'),'-o',str(target)],check=True)
target.replace(ROOT/'compat/v14_foil_point.mex')
