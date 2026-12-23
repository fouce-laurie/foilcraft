function profile_underwater(native_directory)
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
if nargin>0,addpath(native_directory,'-begin');end
s=jsondecode(fileread(fullfile(deploy,'results','underwater_before_session.json')));
P=auv_parameters(restore(s.parameters,auv_parameters()));x=s.state;c=auv_command(s.command);t=s.time;
[x,d,~,P,t]=v14_fast_batch(x,c,s.dt,P,t,8);c=d.command;
profile on;started=tic;
for k=1:4
 [x,d,samples,P,t]=v14_fast_batch(x,c,s.dt,P,t,8);c=d.command;
 dashboard=v14_dashboard(x,c,P,d,t);
 jsonencode(struct('state',x,'command',c,'diagnostics',d,'dashboard',dashboard,'samples',{samples}));
end
elapsed=toc(started);profile off;data=profile('info');
[~,idx]=sort([data.FunctionTable.TotalTime],'descend');
fid=fopen(fullfile(deploy,'results','underwater_profile.txt'),'w');fprintf(fid,'32 samples %.6f s\n',elapsed);
for j=idx(1:min(45,numel(idx))),f=data.FunctionTable(j);fprintf(fid,'%9.5f %6d %s\n',f.TotalTime,f.NumCalls,f.FunctionName);end;fclose(fid);
end
function value=restore(value,defaults)
if isa(defaults,'function_handle'),assert(strcmp(value,func2str(defaults)));value=defaults;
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
