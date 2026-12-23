function benchmark_fast()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=4;
[x,d]=v14_fast_step(x,c,.02,P,0);P.transition=d.transition_next;
profile on;started=tic;
for j=1:5
 [x,d]=v14_fast_step(x,c,.02,P,.02*j);P.transition=d.transition_next;
 ui=v14_dashboard(x,c,P,d,.02*(j+1));[~,e]=auv_prepare_step_parameters(P);value=jsonencode(struct('state',x,'command',c,'diagnostics',d,'dashboard',ui));
end
elapsed=toc(started);profile off;data=profile('info');[~,idx]=sort([data.FunctionTable.TotalTime],'descend');
fid=fopen(fullfile(deploy,'results','profile_fast.txt'),'w');fprintf(fid,'5 samples %.6g s\n',elapsed);
for j=idx(1:min(50,numel(idx))),f=data.FunctionTable(j);fprintf(fid,'%9.5f %6d %s\n',f.TotalTime,f.NumCalls,f.FunctionName);end
fclose(fid);
end
