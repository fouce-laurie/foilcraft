function result=auv_gui_compute_batch(state,command,dt,P,time,count,session)
% 独立进程运行原单步入口；每个采样都返回完整状态、载荷和诊断。
% session区分GUI实例，使已打开的计算池在重新启动GUI后加载当前源码/内核。
persistent initialized_session
if ~isequal(initialized_session,session)
    root=fileparts(fileparts(mfilename('fullpath')));
    addpath(root,'-begin');auv_v15_prepare_paths();initialized_session=session;
end
validateattributes(count,{'numeric'},{'scalar','integer','>=',1,'<=',4});
started=tic;
result=struct('states',zeros(numel(state),count),'diagnostics',{cell(1,count)},...
    'times',zeros(1,count),'compute_seconds',0);
for j=1:count
    [state,d]=auv_step(state,command,dt,P,time);
    time=time+dt;command=d.command;P.transition=d.transition_next;
    result.states(:,j)=state;result.diagnostics{j}=d;result.times(j)=time;
end
result.compute_seconds=toc(started);
end
