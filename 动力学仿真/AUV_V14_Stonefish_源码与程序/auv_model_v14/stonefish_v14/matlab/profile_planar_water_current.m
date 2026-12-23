function profile_planar_water_current()
% Short comparisons on frozen copies; no request is sent to the live model.
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
s=jsondecode(fileread(fullfile(deploy,'results/planar_water_frozen_state.json')));
parameters=restore(s.parameters,auv_parameters());
if ischar(parameters.cabin_retained.model) && strcmp(parameters.cabin_retained.model,'v14_slosh_coupled_demo'),parameters.cabin_retained.model=@v14_slosh_coupled_demo;end
P=auv_parameters(parameters);command=auv_command(s.command);wave=s.disturbance;

args={s.state,command,s.dt,P,s.time,8,wave};
[a,da]=v14_slosh_fast_batch(args{:});[b,db]=v14_planar_slosh_fast_batch(args{:});
old=zeros(1,6);new=old;parts=cell(1,6);
for k=1:6
 if mod(k,2)
  started=tic;v14_slosh_fast_batch(args{:});old(k)=toc(started);started=tic;[b,db]=v14_planar_slosh_fast_batch(args{:});new(k)=toc(started);
 else
  started=tic;[b,db]=v14_planar_slosh_fast_batch(args{:});new(k)=toc(started);started=tic;v14_slosh_fast_batch(args{:});old(k)=toc(started);
 end
 parts{k}=db.water_geometry_execution;
end
report=struct('reference_seconds',old,'candidate_seconds',new,'median_speedup',median(old)/median(new),'breakdown',{parts},'state_error',max(abs(a-b)),'live_model_modified',false);
fid=fopen(fullfile(deploy,'results/planar_water_current_profile.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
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
