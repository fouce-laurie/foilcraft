function profile_batch()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();P=auv_parameters();c=auv_command();s=jsondecode(fileread(fullfile(deploy,'results','performance_before_session.json')));x=s.state;c=auv_command(s.command);time=s.time;
[x,d]=v14_fast_step(x,c,.02,P,time);P.transition=d.transition_next;c=d.command;time=time+.02;
profile on;started=tic;samples={};
for k=1:8
 [x,d,sample]=v14_fast_step(x,c,.02,P,time,k==8);P.transition=d.transition_next;c=d.command;time=time+.02;samples{end+1}=sample;
end
ui=v14_dashboard(x,c,P,d,time);[~,e]=auv_prepare_step_parameters(P);value=jsonencode(struct('state',x,'command',c,'diagnostics',d,'dashboard',ui,'samples',{samples}));elapsed=toc(started);profile off;data=profile('info');[~,idx]=sort([data.FunctionTable.TotalTime],'descend');fid=fopen(fullfile(deploy,'results','profile_batch.txt'),'w');fprintf(fid,'8 samples %.6g s\n',elapsed);for j=idx(1:min(45,numel(idx))),f=data.FunctionTable(j);fprintf(fid,'%9.5f %6d %s\n',f.TotalTime,f.NumCalls,f.FunctionName);end;fclose(fid);
end
