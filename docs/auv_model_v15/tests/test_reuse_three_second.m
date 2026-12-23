function report=test_reuse_three_second()
% 用此前保存的精细5ms RK4三秒时程检查累计结果，保留全部150个采样。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
baseline=load(fullfile(root,'output','performance','fast_long_run.mat'),'results');
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;X=zeros(numel(x),150);timer=tic;
for j=1:150
 [x,d]=auv_step(x,c,.02,P,(j-1)*.02);c=d.command;P.transition=d.transition_next;X(:,j)=x;
end
wall=toc(timer);error=max(abs(X-baseline.results{1}.state),[],'all');
assert(error==0,'V14:ReuseTrajectory','三秒运动结果与原精细RK4基线不一致。');
report=struct('passed',true,'simulation_s',3,'wall_s',wall,'maximum_state_error',error,'samples',150);
save(fullfile(root,'output','performance','reuse_three_second.mat'),'report','X');disp(report);
end
