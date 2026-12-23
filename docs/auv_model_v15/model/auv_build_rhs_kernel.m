function auv_build_rhs_kernel()
% Compile the original force and inertia formulas as one numerical operation.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
folder=fullfile(root,'accelerators');generated=fullfile(folder,'generated_v14_rhs');
% Side-by-side output avoids overwriting the legacy DLL loaded by an open GUI.
binary_dir=fullfile(folder,'bounded_slosh_vent80_v15');if ~exist(binary_dir,'dir'),mkdir(binary_dir);end
if ~exist(generated,'dir'),mkdir(generated);end
source_dir=fullfile(folder,'generated_v14');geometry_dir=fullfile(folder,'generated_v14_equivalent');
addpath(generated,source_dir,geometry_dir,'-begin');
cleanup=onCleanup(@()rmpath(generated,source_dir,geometry_dir)); %#ok<NASGU>
names={'auv_force_side_wings','auv_force_propellers','auv_force_rudders','auv_force_gravity',...
 'auv_force_pistons','auv_force_hull_damping','auv_force_air_drag','auv_force_external',...
 'auv_6dof_matrices','auv_added_mass_rate','auv_force_joint_reaction','auv_rigid_body_matrix',...
 'auv_component_immersion','auv_propeller_submergence','auv_propeller_empirical','auv_propeller_lmodel_coefficients','auv_coriolis_matrices',...
 'auv_flood_mass_properties','auv_flood_system','auv_cabin_longitudinal',...
 'auv_cabin_mass_matrix','auv_cabin_coupled_solve','auv_cabin_matrix_rate','auv_pump_inertia','auv_pump_two_phase'};
paths=cell(1,numel(names));
for j=1:numel(names)
 name=names{j};file=which(name);paths{j}=strrep(file(numel(root)+2:end),filesep,'/');source=fileread(file);
 source=strrep(source,sprintf('\r\n'),newline);
 if strcmp(name,'auv_flood_mass_properties')
  first=strfind(source,'if nargin<3');last=strfind(source,'if ~P.flood.enable');
  source=[source(1:first(1)-1),source(last(1):end)];
  first=strfind(source,'use_mex=P.model.');last=strfind(source,'persistent keys values cursor');
  source=[source(1:first(1)-1) 'use_mex=volume>1e-5*P.flood.capacity_m3 && volume<(1-1e-5)*P.flood.capacity_m3;' newline source(last(1):end)];
  first=strfind(source,'persistent keys values cursor');last=strfind(source,'d=g.dimensions_m(:);');
  source=[source(1:first(1)-1),source(last(1):end)];
  source=strrep(source,'cursor=mod(cursor,8)+1;keys{cursor}=key;values{cursor}=water;','');
  source=strrep(source,'auv_flood_geometry_v14_mex(','auv_flood_geometry(');
  source=strrep(source,'faces=convhulln(points);',sprintf('coder.extrinsic(''convhulln'');faces=zeros(0,3);coder.varsize(''faces'',[40 3],[true false]);faces=convhulln(points);'));
  source=strrep(source,'points(end+1,:)=vertices(a,:)+s(a)/(s(a)-s(b))*(vertices(b,:)-vertices(a,:));',...
   'points=[points;vertices(a,:)+s(a)/(s(a)-s(b))*(vertices(b,:)-vertices(a,:))];');
 elseif strcmp(name,'auv_flood_system')
  source=strrep(source,'auv_flood_system(state,command,P,time)','auv_flood_system(state,command,P,time,w)');
  first=strfind(source,"if isfield(P,'evaluation') && isfield(P.evaluation,'flood')");last=strfind(source,"f=struct('water',w");
  source=[source(1:first(1)-1) 'settings=P.flood;' newline source(last(1):end)];
  source=strrep(source,'if ~isempty(key),oldkey=key;oldvalue=f;end','');
  source=strrep(source,'f.status=status;','');
 elseif strcmp(name,'auv_rigid_body_matrix')
  first=strfind(source,'persistent execution_key');last=strfind(source,'masses=[P.mass.hull;');
  source=[source(1:first(1)-1),source(last(1):end)];
  first=strfind(source,"if isfield(P,'execution')");last=strfind(source,'if nargin>=3');
  source=[source(1:first(1)-1),source(last(1):end)];
 elseif strcmp(name,'auv_force_side_wings')
  first=strfind(source,'function [tau,aux,detail]=foil_wrench_local(');
  last=strfind(source,'function [tau,aux,detail]=foil_wrench_point(');
  batch=sprintf(['function [tau,aux,detail]=foil_wrench_local(v_origin,omega,r_cp,R_bw,hydro,foil,inc,imm,P,H,rdot_cp,normal,fold_rate,is_main)\n'...
   '[points,weights,wet]=auv_foil_surface_quadrature(foil,R_bw,normal,H,P);\n'...
   'h=P.execution.side_hydro;K=P.execution.side_parameters;\n'...
   'f=struct(''chord'',foil.chord,''span'',foil.span,''thickness'',foil.thickness,...\n'...
   '''area_each_user_override'',logical(foil.area_each_user_override),''area_each'',foil.area_each);\n'...
   '[tau,aux,detail]=auv_foil_batch_compiled(v_origin,omega,r_cp,R_bw,h,f,inc,imm/max(wet,realmin),K,H,rdot_cp,normal,fold_rate,points,weights);\nend\n\n']);
  source=[source(1:first(1)-1) batch source(last(1):end)];
  first=strfind(source,'persistent keys cached_points');last=strfind(source,'% Uniform chord profile');
  source=[source(1:first(1)-1),source(last(1):end)];
  first=strfind(source,'    function remember()');last=strfind(source,'    function append(q,area)');
  source=[source(1:first(1)-1),source(last(1):end)];
  source=strrep(source,'remember();','');
  source=strrep(source,['    function append(q,area)' newline '        depth=H+q*n(1:2);'],...
   ['    function append(q,area)' newline '        append_depth=H+q*n(1:2);']);
  source=strrep(source,'(depth+a)/(2*a)','(append_depth+a)/(2*a)');
  source=strrep(source,'else,f=double(depth>=0);end','else,f=double(append_depth>=0);end');
  source=strrep(source," && auv_compiled_kernels_ready('auv_foil_surface_exact_mex')",'');
  source=strrep(source,'auv_foil_surface_exact_mex(','auv_foil_batch_compiled(');
  source=strrep(source,'points(end+1,:)=q;weights(end+1,1)=weight;','points=[points;q];weights=[weights;weight];');
  source=strrep(source,'out(end+1,:)=previous+(current-previous)*dp/(dp-dc);','out=[out;previous+(current-previous)*dp/(dp-dc)];');
  source=strrep(source,'out(end+1,:)=current;','out=[out;current];');
 elseif any(strcmp(name,{'auv_force_propellers','auv_force_rudders'}))
  source=strrep(source,'for j=1:2','for j=coder.unroll(1:2)');
  if strcmp(name,'auv_force_propellers')
   source=strrep(source,'pod=P.geom.prop;',"pod=struct('diameter',P.geom.prop.diameter,'length',P.geom.prop.length,'housing_diameter',P.geom.prop.housing_diameter);");
   source=strrep(source,'pod=P.fixed_prop;',"pod=struct('diameter',P.fixed_prop.diameter,'length',P.fixed_prop.length,'housing_diameter',P.fixed_prop.housing_diameter);");
  end
 end
 for k=1:numel(names),source=strrep(source,[names{k} '('],['rhs_' names{k}(5:end) '(']);end
 source=strrep(source,'auv_geometry(','auv_geometry_compiled(');
 source=strrep(source,'auv_force_context(','rhs_context(');
 source=strrep(source,'auv_force_buoyancy(','rhs_buoyancy(');
 source=strrep(source,'auv_flood_system(','rhs_flood(');
 source=strrep(source,'rhs_flood_system(state,command,P,time)','rhs_flood(state,command,P,time)');
 source=strrep(source,'auv_added_mass(','rhs_added(');
 source=strrep(source,'auv_wave_environment(','auv_wave_compiled(');
 source=strrep(source,'H=[]','H=NaN');source=strrep(source,'isempty(H)','isnan(H)');
 source=strrep(source,'c=auv_command();',"c=struct('fold_front_deg',0,'fold_rear_deg',0,'foil_incidence_deg',zeros(4,1),'side_wing_rotation_deg',zeros(2,1));");
 write_source(fullfile(generated,['rhs_' name(5:end) '.m']),source);
end
write_source(fullfile(generated,'rhs_context.m'),sprintf('function a=rhs_context(~,~,P)\na=P.evaluation.context;\nend\n'));
write_source(fullfile(generated,'rhs_buoyancy.m'),sprintf('function [tau,d]=rhs_buoyancy(~,~,P,~)\ntau=P.evaluation.environment.buoyancy_tau;d=struct(''immersion'',P.evaluation.environment.immersion);\nend\n'));
write_source(fullfile(generated,'rhs_flood.m'),sprintf('function f=rhs_flood(~,~,P,~)\nf=P.evaluation.environment;\nend\n'));
write_source(fullfile(generated,'rhs_added.m'),sprintf(['function [MA,parts,wet,radius]=rhs_added(eta,g,P)\n'...
 '[MA,parts,wet]=auv_added_mass_compiled(eta,g,P.added_parameters);\n'...
 '[MA,parts,wet]=auv_apply_stowed_added_mass(MA,parts,wet,g,P);radius=NaN;\nend\n']));
% Decode contiguous numeric inputs inside C++ instead of repeatedly marshaling
% hundreds of nested MATLAB struct fields at every RK4 stage.
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
K=auv_rhs_numeric_parameters(P);cmd=rmfield(c,'mode');
[unpack,~]=unpack_source(K,'P',1);write_source(fullfile(generated,'auv_rhs_unpack_parameters.m'),...
 ['function P=auv_rhs_unpack_parameters(v)' newline unpack newline 'end' newline]);
[unpack,count]=unpack_source(cmd,'command',1);count=count-1;
write_source(fullfile(generated,'auv_rhs_unpack_command.m'),...
 ['function command=auv_rhs_unpack_command(v)' newline unpack newline 'end' newline]);
context=fileread(fullfile(root,'model','auv_force_context.m'));first=strfind(context,'p=state(4);');
context=['function a=rhs_make_context(state,command,P)' newline context(first(1):end)];
context=strrep(context,'auv_geometry(','auv_geometry_compiled(');write_source(fullfile(generated,'rhs_make_context.m'),context);
source=sprintf(['function [f,tau,M]=auv_rhs_numeric_compiled(state,values,parameters,time,geometric)\n'...
 'P=auv_rhs_unpack_parameters(parameters);command=auv_rhs_unpack_command(values);\n'...
 'P.transition.fold_rate_f=values(%d);P.transition.fold_rate_r=values(%d);\n'...
 'P.transition.fold_accel_f=values(%d);P.transition.fold_accel_r=values(%d);\n'...
 'a=rhs_make_context(state,command,P);e=P.evaluation.environment;\n'...
 'e.geometric_wrench_b=geometric(1:6);e.immersion=geometric(7);\n'...
 'P.evaluation=struct(''context'',a,''environment'',e);\n'...
 'w=rhs_flood_mass_properties(state,P,state(13),a.normal,command);\n'...
 'flow=rhs_flood_system(state,command,P,time,w);\n'...
 'Fw=(w.mass_kg*P.env.g)*a.normal;e.buoyancy_tau=e.geometric_wrench_b+[Fw;cross(w.center_b,Fw)];\n'...
 'e.water=struct(''mass_kg'',w.mass_kg,''center_b'',w.center_b,''inertia_O'',w.inertia_O);\n'...
 'e.momentum_wrench_b=flow.momentum_wrench_b;e.water_mass_matrix_rate=flow.water_mass_matrix_rate;\n'...
 'e.water_mass_configuration_rate=flow.water_mass_configuration_rate;\n'...
 'e.volume_rate_m3_s=flow.volume_rate_m3_s;e.air_content_rate_m3_s=flow.air_content_rate_m3_s;\n'...
 'P.evaluation.environment=e;tau=zeros(6,1);\n'],count+1,count+2,count+3,count+4);
for j=1:numel(P.dynamics.force_terms)
 name=func2str(P.dynamics.force_terms(j).model);
 if strcmp(name,'auv_force_buoyancy'),call='e.buoyancy_tau';
 elseif strcmp(name,'auv_force_internal_pump'),call='e.momentum_wrench_b';
 elseif strcmp(name,'auv_force_retained_water'),call='zeros(6,1)';
 elseif strcmp(name,'auv_force_main_wings'),call='auv_main_force_compiled(state(1:12),command,P.main_parameters,time,a)';
 elseif strcmp(name,'auv_force_struts'),call='auv_struts_compiled(state(1:12),P.main_parameters,a)';
 else,call=['rhs_' name(5:end) '(state,command,P,time)'];end
 source=[source 'tau=tau+' call ';' newline]; %#ok<AGROW>
end
source=[source sprintf(['m=rhs_6dof_matrices(state,command,P,time);M=m.M;[~,flag]=chol(M);assert(flag==0);\n'...
 'added=-m.MA_dot*m.nu_r;transport=m.MA*[-cross(state(10:12),m.current_b);zeros(3,1)];\n'...
 'water=-e.water_mass_configuration_rate*state(7:12);inertia=m.tau_joint+added+transport+water;\n'...
 'right=tau+inertia-m.CRB*state(7:12)-m.CA*m.nu_r;mode_rate=zeros(2,1);\n'...
 'if P.flood.internal.enable,[nd,mode_rate]=rhs_cabin_coupled_solve(state,P,M,right,a.normal,flow.volume_rate_m3_s);else,nd=M\\right;end\n'...
 'eta_dot=kinematics(state);f=[eta_dot;nd];\n'...
 'if P.flood.enable,f=[f;e.volume_rate_m3_s;e.air_content_rate_m3_s];end\n'...
 'if P.flood.internal.enable,f=[f;mode_rate;flow.pump_flow_rates_m3_s2];end\n'...
 'if P.flood.two_phase.enable,f=[f;flow.pump_two_phase_rate];end\nend\n'])];
original=fileread(fullfile(root,'model','auv_dynamics_rhs.m'));first=strfind(original,'function [eta_dot,R]=auv_kinematics(state)');
source=[source strrep(original(first(1):end),'auv_kinematics','kinematics')];
write_source(fullfile(generated,'auv_rhs_numeric_compiled.m'),source);
cfg=coder.config('mex');cfg.TargetLang='C++';cfg.GenerateReport=false;cfg.IntegrityChecks=false;cfg.ResponsivenessChecks=false;
clear auv_rhs_numeric_v14_mex
state_type=coder.typeof(0,[22 1],[true false]);
codegen('-config',cfg,'auv_rhs_numeric_compiled','-args',{state_type,auv_rhs_pack_command(c,P.transition),auv_rhs_pack_parameters(K),0,zeros(7,1)},...
 '-d',fullfile(generated,'build_rhs'),'-o',fullfile(binary_dir,'auv_rhs_numeric_v14_mex'));
addpath(binary_dir,'-begin');rehash;
prototype=K;save(fullfile(folder,'rhs_numeric_prototype.mat'),'prototype');
extra={'model/auv_rhs_numeric_parameters.m','model/auv_rhs_numeric_environment.m','model/auv_build_rhs_kernel.m',...
 'model/auv_rhs_kernel_compatible.m','model/auv_dynamics_rhs.m','model/auv_added_mass.m','model/auv_rhs_geometric_environment.m',...
 'model/forces/auv_force_main_wings.m','model/forces/auv_force_struts.m','model/auv_main_wing_quadrature.m','model/auv_wave_environment.m',...
 'model/auv_flood_geometry.m','model/auv_apply_stowed_added_mass.m','model/auv_fold_exposure.m','model/auv_mechanism_exposure.m','model/auv_glide_tail_geometry.m',...
 'model/auv_rhs_pack_parameters.m','model/auv_rhs_pack_command.m','model/auv_force_context.m',...
 'model/auv_wing_strip_quadrature.m','accelerators/auv_added_mass_compiled.m','accelerators/auv_foil_batch_compiled.m',...
 'accelerators/generated_v14/auv_main_force_compiled.m','accelerators/generated_v14/auv_main_quadrature_compiled.m',...
 'accelerators/generated_v14/auv_wave_compiled.m','accelerators/generated_v14/auv_struts_compiled.m',...
 'accelerators/generated_v14_equivalent/auv_geometry_compiled.m'};
paths=[paths extra];files=dir(fullfile(generated,'*.m'));
for j=1:numel(files),paths{end+1}=['accelerators/generated_v14_rhs/' files(j).name];end %#ok<AGROW>
entry=struct('paths',{paths},'contents',{{}},'binary_path','accelerators/bounded_slosh_vent80_v15/auv_rhs_numeric_v14_mex.mexw64');for j=1:numel(paths),entry.contents{j}=fileread(fullfile(root,paths{j}));end
file=fullfile(folder,'compiled_kernel_manifest.mat');saved=load(file,'manifest');manifest=saved.manifest;
manifest.auv_rhs_numeric_v14_mex=entry;save(file,'manifest');clear auv_compiled_kernels_ready
fprintf('V14 numeric RHS compiled.\n');
end
function [source,cursor]=unpack_source(value,name,cursor)
source='';
if isstruct(value)
 fields=fieldnames(value);
 for j=1:numel(fields)
  [part,cursor]=unpack_source(value.(fields{j}),[name '.' fields{j}],cursor);source=[source part]; %#ok<AGROW>
 end
elseif ischar(value) && endsWith(name,'.main_wings.flap.input_mode')
 source=sprintf('slot%d=char(v(%d:%d)'');len%d=int32(v(%d));assert(len%d>=1 && len%d<=16);%s=slot%d(1:len%d);\n',...
  cursor,cursor+1,cursor+16,cursor,cursor,cursor,cursor,name,cursor,cursor);cursor=cursor+17;
else
 count=numel(value);shape=size(value);argument=sprintf('reshape(v(%d:%d),[%d %d])',cursor,cursor+count-1,shape(1),shape(2));
 if islogical(value),argument=['logical(' argument ')'];elseif ischar(value),argument=['char(' argument ')'];end
 source=sprintf('%s=%s;\n',name,argument);cursor=cursor+count;
end
end
function write_source(file,source)
source=regexprep(source,'''[^''\r\n]*[^\x00-\x7F][^''\r\n]*''','''V14 numeric validation failed.''');
fid=fopen(file,'w','n','UTF-8');assert(fid>=0);cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',source);
end
