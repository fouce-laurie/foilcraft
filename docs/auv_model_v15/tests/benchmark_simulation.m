function report=benchmark_simulation(label,profiling,overrides)
% 固定精细5ms RK4，比较同一物理模型的耗时和轨迹。
if nargin<1,label='current';end
if nargin<2,profiling=false;end
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','performance');if ~exist(out,'dir'),mkdir(out);end
if nargin<3,overrides=struct();end
P=auv_parameters(overrides);c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;
cases=struct('name',{'deep','surface','folding'},'P',{P,P,auv_plan_fold_motion(c,50,2,P)},...
 'x',{x,x,x},'c',{c,c,c});
cases(2).x(3)=-P.flood.vent.position_b(3)-.01;
cases(2).x(4:5)=[.03;-.06];cases(2).x(13)=.4*P.flood.capacity_m3;
cases(2).x(14)=P.flood.capacity_m3-cases(2).x(13);
cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
% 预热解释器和几何缓存，不计MATLAB启动。
auv_step(x,c,.02,P,0);
if profiling,profile clear;profile on;end
results=cell(3,1);
for k=1:3
 Q=cases(k).P;cc=cases(k).c;xx=cases(k).x;states=zeros(numel(xx),6);loads=zeros(6,6);timer=tic;
 for j=1:6
  [xx,d]=auv_step(xx,cc,.02,Q,(j-1)*.02);cc=d.command;Q.transition=d.transition_next;
  states(:,j)=xx;loads(:,j)=d.total_wrench_b+d.inertial_wrench_b;
 end
 seconds=toc(timer);
 results{k}=struct('name',cases(k).name,'wall_s',seconds,'simulation_s',.12,...
  'slowdown',seconds/.12,'states',states,'loads',loads);
 fprintf('%s %s: %.4f wall s / .12 model s = %.2fx real time\n',label,cases(k).name,seconds,seconds/.12);
end
if profiling
 profile off;info=profile('info');save(fullfile(out,[label '_profile.mat']),'info');
 f=info.FunctionTable;[~,idx]=sort([f.TotalTime],'descend');
 for k=idx(1:min(25,numel(idx))),fprintf('%8.3f %7d %s\n',f(k).TotalTime,f(k).NumCalls,f(k).FunctionName);end
end
report=struct('label',label,'results',{results});save(fullfile(out,[label '.mat']),'report');
end
