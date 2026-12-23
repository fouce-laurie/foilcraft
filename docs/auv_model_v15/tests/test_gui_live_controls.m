function report=test_gui_live_controls()
% Input callbacks, telemetry refresh and pause/resume preserve committed samples.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
app=launch_v15_gui();cleanup=onCleanup(@()app.close());app.figure.Visible='off'; %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;app.set_state(x);
c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;app.set_command(c);app.start();
wait_until(.2);before=app.get_history();n=numel(before.time);
c=app.get_command();c.rudder_deg=3;c.fixed_prop_rpm=1400;input_clock=tic;app.set_command(c);
after=app.get_history();assert(isequaln(before.model_wrench,after.model_wrench(:,1:n)));
assert(isequaln(before.command,after.command(1:n)));
applied=false;
while ~applied && toc(input_clock)<10
 pause(.01);H=app.get_history();applied=any(cellfun(@(u)u.rudder_deg==3 && u.fixed_prop_rpm==1400,H.command));
end
input_latency=toc(input_clock);assert(applied,'V14:LiveControls','Live input was not applied.');app.pause();H=app.get_history();
before=app.get_time();app.start();wait_until(before+.12);app.pause();H=app.get_history();
assert(max(abs(diff(H.time)-.02))<1e-10 && size(H.model_wrench,2)==numel(H.time));
report=struct('passed',true,'pending_input_preserves_history',true,'live_input_applied',true,'input_observed_wall_s',input_latency,'pause_resume_contiguous',true);disp(report);
save(fullfile(root,'output','gui_speed_v14','live_controls_checks.mat'),'report');
 function wait_until(target)
  started=tic;
  while app.get_time()<target && toc(started)<45,pause(.01);end
  assert(app.get_time()>=target,'V14:LiveControls','GUI did not reach the requested time.');
 end
end
