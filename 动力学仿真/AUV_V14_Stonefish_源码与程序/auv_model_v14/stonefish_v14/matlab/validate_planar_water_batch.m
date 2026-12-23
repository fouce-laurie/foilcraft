function validate_planar_water_batch()
% Short comparisons on frozen copies; no request is sent to the live model.
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
frozen=fullfile(deploy,'results/planar_water_frozen_state.json');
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
 Q=P;
 if mode~=3,Q=v14_slosh_base_parameters(Q);end
 raw=s.state;if mode~=3,raw=raw(1:14);end;x=auv_flood_initialize(raw,Q);
 testwave=wave;if mode==1,testwave.enabled=false;end
 if mode==1,reference=@v14_fast_batch;candidate=@v14_planar_fast_batch;
 elseif mode==2,reference=@v14_forced_fast_batch;candidate=@v14_planar_forced_fast_batch;
 else,reference=@v14_slosh_fast_batch;candidate=@v14_planar_slosh_fast_batch;end
 for scenario=1:4
  initial=x;
  if scenario==2,initial(4)=.03;
  elseif scenario==3,initial(13)=Q.flood.capacity_m3*.5;initial(14)=Q.flood.capacity_m3*.5;
  elseif scenario==4,initial(13)=Q.flood.capacity_m3;initial(14)=0;end
  args={initial,command,s.dt,Q,s.time,8};if mode~=1,args{end+1}=testwave;end
  % Warm both entry points before timing the same starting state/phase.
  [a,da,sa]=reference(args{:});[b,db,sb]=candidate(args{:});
  state_error=max(abs(a-b));force_error=max(abs(da.total_wrench_b-db.total_wrench_b));acc_error=max(abs(da.body_acceleration-db.body_acceleration));
  lhs_error=max(abs(da.matrices.M(:)-db.matrices.M(:)));
  assert(state_error<2e-6 && force_error<2e-4 && acc_error<2e-5 && lhs_error<2e-6,'Planar batch mismatch');
  assert(numel(sa)==numel(sb));sample_error=0;
  for k=1:numel(sa),assert(sa{k}.time==sb{k}.time);sample_error=max(sample_error,max(abs(sa{k}.state-sb{k}.state)));end
  assert(sample_error<2e-6);
  if scenario==1,assert(db.water_geometry_execution.planar_calls>0);end
  if scenario==2,assert(db.water_geometry_execution.spatial_calls>0);end
  started=tic;reference(args{:});old=toc(started);started=tic;candidate(args{:});new=toc(started);
  reports{end+1}=struct('mode',mode,'scenario',scenario,'state_error',state_error,'force_error',force_error,'acceleration_error',acc_error,'matrix_error',lhs_error,'sample_error',sample_error,'reference_seconds',old,'candidate_seconds',new,'speedup',old/new,'geometry',db.water_geometry_execution);
 end
end
report=struct('passed',true,'scenarios',{reports},'live_model_modified',false,'samples_per_comparison',8);
fid=fopen(fullfile(deploy,'results/planar_water_batch_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
function value=restore(value,defaults)
if isa(defaults,'function_handle')
 assert(ischar(value) && strcmp(value,func2str(defaults)));value=defaults;
elseif isstruct(value)&&isstruct(defaults)
 for k=1:numel(value)
  ref=defaults(min(k,numel(defaults)));names=fieldnames(value(k));
  for j=1:numel(names),n=names{j};if isfield(ref,n),value(k).(n)=restore(value(k).(n),ref.(n));end;end
 end
elseif (isnumeric(defaults)||islogical(defaults)) && (isnumeric(value)||islogical(value))
 if numel(value)==numel(defaults),value=reshape(value,size(defaults));end
 value=cast(value,class(defaults));
end
end
