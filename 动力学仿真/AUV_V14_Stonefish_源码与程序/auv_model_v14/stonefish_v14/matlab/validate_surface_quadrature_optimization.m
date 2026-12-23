function validate_surface_quadrature_optimization(frozen_name,report_name)
% Frozen copies only. Retain all integration points, states and diagnostics.
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
if nargin<1,frozen_name='compute3_frozen_state.json';end
if nargin<2,report_name='surface10_validation.json';end
frozen=fullfile(deploy,'results',frozen_name);
if exist(frozen,'file')
 s=jsondecode(fileread(frozen));parameters=restore(s.parameters,auv_parameters());
 if ischar(parameters.cabin_retained.model) && strcmp(parameters.cabin_retained.model,'v14_slosh_coupled_demo'),parameters.cabin_retained.model=@v14_slosh_coupled_demo;end
 P=auv_parameters(parameters);command=auv_command(s.command);wave=s.disturbance;
else
 P=v14_slosh_parameters(auv_parameters(),true);command=auv_command();wave=v14_disturbance_default();wave.enabled=true;
 x=zeros(16,1);x(3)=.2;x(5)=.023;x(11)=.1;x(13)=P.flood.capacity_m3*.002;x(14)=P.flood.capacity_m3-x(13);
 s=struct('state',x,'time',1,'dt',.02);
end
reports={};
for mode=1:3
 Q=P;if mode~=3,Q=v14_slosh_base_parameters(Q);end
 raw=s.state;if mode~=3,raw=raw(1:14);end;x=auv_flood_initialize(raw,Q);
 testwave=wave;testwave.enabled=mode~=1;
 if mode==1,reference=@v14_reduce_fast_batch;candidate=@v14_surface_fast_batch;
 elseif mode==2,reference=@v14_reduce_forced_fast_batch;candidate=@v14_surface_forced_fast_batch;
 else,reference=@v14_reduce_slosh_fast_batch;candidate=@v14_surface_slosh_fast_batch;end
 for scenario=1:9
  initial=x;testP=Q;c=command;
  if scenario==2,initial(4)=.03;initial(8)=.3;initial(10)=.1;initial(12)=.15;c.side_wing_rotation_deg=[2;-3];c.main_flap_deg=[5;-3;2;0];
  elseif scenario==3,initial(13)=Q.flood.capacity_m3*.5;initial(14)=initial(13);
  elseif scenario==4,initial(3)=-1;
  elseif scenario==5,initial(3)=3;
  elseif scenario==6,testP.surface.foil_quadrature_subdivisions=3;testP.transition.fold_rate_f=.03;testP.transition.fold_rate_r=.02;
  elseif scenario==7,testP.hydro.foil_CL(3)=testP.hydro.foil_CL(3)+.003;testP.hydro.foil_CD(3)=testP.hydro.foil_CD(3)+.001;testP.hydro.foil_table_enforce_symmetry=false;
  elseif scenario==8,testP.added_mass.strip_count=5;
  elseif scenario==9,testP.added_mass.strip_count=13;testP.env.rho=Q.env.rho*1.01;end
  args={initial,c,s.dt,testP,s.time,8};if mode~=1,args{end+1}=testwave;end
  [a,da,sa]=reference(args{:});[b,db,sb]=candidate(args{:});
  assert(isequal(typecast(a(:),'uint64'),typecast(b(:),'uint64')),'State bits changed');
  assert(isequaln(sa,sb),'Complete history samples changed');
  da=rmfield(da,{'water_geometry_execution','compute_optimization'});details=db;details=rmfield(details,{'water_geometry_execution','compute_optimization'});
  assert(strcmp(jsonencode(da),jsonencode(details)),'Complete physical diagnostics changed');

  if scenario==1 && strcmp(frozen_name,'compute8_last_frozen_state.json'),assert(db.compute_optimization.surface_rule_hits>0);end
  started=tic;reference(args{:});old=toc(started);started=tic;[~,db]=candidate(args{:});new=toc(started);
  reports{end+1}=struct('mode',mode,'scenario',scenario,'bitwise_state_equal',true,'all_samples_equal',true,'physical_diagnostics_equal',true,'reference_seconds',old,'candidate_seconds',new,'speedup',old/new,'reuse',db.compute_optimization,'timing',db.water_geometry_execution);
 end
end
report=struct('passed',true,'scenarios',{reports},'live_model_modified',false,'samples_per_comparison',8);
fid=fopen(fullfile(deploy,'results',report_name),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
function value=restore(value,defaults)
if isa(defaults,'function_handle'),assert(ischar(value)&&strcmp(value,func2str(defaults)));value=defaults;
elseif isstruct(value)&&isstruct(defaults)
 for k=1:numel(value)
  ref=defaults(min(k,numel(defaults)));names=fieldnames(value(k));
  for j=1:numel(names),n=names{j};if isfield(ref,n),value(k).(n)=restore(value(k).(n),ref.(n));end;end
 end
elseif (isnumeric(defaults)||islogical(defaults))&&(isnumeric(value)||islogical(value))
 if numel(value)==numel(defaults),value=reshape(value,size(defaults));end
 value=cast(value,class(defaults));
end
end
