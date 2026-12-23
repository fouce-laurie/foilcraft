function report=benchmark_v15_realtime(duration)
% Sustained timing after JIT/parameter warmup; visible GUI retains every sample.
if nargin<1,duration=40;end
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=1;
names={'deep','surface','folding'};ratios=zeros(3,1);median_step_ms=ratios;
for k=1:3
 Q=P;x=auv_flood_initialize(zeros(12,1),P);x(3)=1;
 if k==2,x(3)=.05;x(13)=.12*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);end
 if k==3,Q=auv_plan_fold_motion(c,50,5,Q);end
 command=c;time=0;
 for j=1:30,[x,d]=auv_step(x,command,.02,Q,time);Q.transition=d.transition_next;command=d.command;time=time+.02;end
 times=zeros(100,1);started=tic;
 for j=1:100
  one=tic;[x,d]=auv_step(x,command,.02,Q,time);times(j)=toc(one);Q.transition=d.transition_next;command=d.command;time=time+.02;
 end
 wall=toc(started);ratios(k)=2/wall;median_step_ms(k)=1000*median(times);
 fprintf('SUSTAINED_STEP %s model_per_wall %.4f median_ms %.4f\n',names{k},ratios(k),median_step_ms(k));
end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
assert(~app.get_parameters().test.vertical_disturbance.enable);
app.set_command(c);app.start();warm=tic;
while app.get_time()<.3 && toc(warm)<90,pause(.01);end
assert(app.get_time()>=.3,'V15:RealtimeStartup','Visible GUI did not start.');
previous=app.get_display_stats();before=app.get_time();started=tic;
while toc(started)<duration,pause(.01);end
stats=app.get_display_stats();wall=toc(started);sim=app.get_time()-before;app.pause();H=app.get_history();
assert(size(H.state,2)==numel(H.time) && max(abs(diff(H.time)-.02))<1e-9);
assert(all(isfinite(H.state),'all'));
report=struct('step_scenario',{names},'step_real_time_ratio',ratios,'median_step_ms',median_step_ms,...
 'gui_simulation_s',sim,'gui_wall_s',wall,'gui_real_time_ratio',sim/wall,...
 'gui_fps',(stats.frames-previous.frames)/wall,'samples',numel(H.time),...
 'maximum_rk4_step_s',P.model.maximum_rk4_step,'disturbance_enabled',P.test.vertical_disturbance.enable);
out=fullfile(root,'output','realtime_v15');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'benchmark.mat'),'report','H');disp(report);
end
