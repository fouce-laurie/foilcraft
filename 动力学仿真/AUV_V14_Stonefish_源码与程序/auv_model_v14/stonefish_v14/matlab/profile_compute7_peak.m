function profile_compute7_peak()
% Short comparisons on frozen copies; no request is sent to the live model.
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
s=jsondecode(fileread(fullfile(deploy,'results/compute7_heavy_frozen_state.json')));
parameters=restore(s.parameters,auv_parameters());
if ischar(parameters.cabin_retained.model) && strcmp(parameters.cabin_retained.model,'v14_slosh_coupled_demo'),parameters.cabin_retained.model=@v14_slosh_coupled_demo;end
P=auv_parameters(parameters);command=auv_command(s.command);wave=s.disturbance;


args={s.state,command,s.dt,P,s.time,8,wave};
[~,~,~]=v14_redundancy_slosh_fast_batch(args{:});
profile on;started=tic;[~,d]=v14_redundancy_slosh_fast_batch(args{:});wall=toc(started);profile off;info=profile('info');
[~,order]=sort([info.FunctionTable.TotalTime],'descend');fid=fopen(fullfile(deploy,'results/compute7_peak_octave_profile.txt'),'w');fprintf(fid,'batch wall %.6f\n',wall);
for i=order(1:min(40,numel(order))),f=info.FunctionTable(i);fprintf(fid,'%9.6f %6d %s\n',f.TotalTime,f.NumCalls,f.FunctionName);end;fclose(fid);disp(d.water_geometry_execution);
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
