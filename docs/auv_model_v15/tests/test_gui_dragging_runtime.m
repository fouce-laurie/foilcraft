function report=test_gui_dragging_runtime(duration)
% Visible running GUI: real ValueChanging/ValueChanged paths, then warm resume.
if nargin<1,duration=30;end
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','gui_live_edit_crash_v14');if ~exist(out,'dir'),mkdir(out);end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(13)=0;x(14)=P.flood.capacity_m3;app.set_state(x);
c=auv_command();c.fixed_prop_rpm=1738;c.folding_prop_rpm=1738;app.set_command(c);app.start();wait_until(.4,90);
cold=app.get_display_stats();H=app.get_history();n=numel(H.time);before=app.get_time();stats=app.get_display_stats();
tags={'flap_1','flap_2','flap_3','flap_4','side_wing_1','side_wing_2'};
handles=cellfun(@(tag)findall(app.figure,'Tag',[tag '_slider']),tags,'UniformOutput',false);
started=tic;changes=0;max_callback_s=0;
while toc(started)<duration
 index=1+mod(floor(changes/12),numel(tags));slider=handles{index};value=1.5*sin(changes*.12);callback=tic;
 feval(slider.ValueChangingFcn,slider,struct('Value',value));max_callback_s=max(max_callback_s,toc(callback));changes=changes+1;
 if mod(changes,12)==0,feval(slider.ValueChangedFcn,slider,struct('Value',value));end
 pause(.005);
 assert(isvalid(app.figure) && strcmp(app.timer.Running,'on'),'V14:DragStopped','GUI stopped during live dragging.');
end
feval(slider.ValueChangedFcn,slider,struct('Value',value));
requested=app.get_command();applied=false;ack=tic;
while ~applied && toc(ack)<5
 pause(.01);after=app.get_history();
 applied=any(cellfun(@(c)isequal(c.main_flap_deg,requested.main_flap_deg) && isequal(c.foil_incidence_deg,requested.foil_incidence_deg) && isequal(c.side_wing_rotation_deg,requested.side_wing_rotation_deg),after.command(n+1:end)));
end
assert(applied && all(isfinite(after.state),'all'));
assert(isequaln(H.model_wrench,after.model_wrench(:,1:n)) && isequaln(H.state,after.state(:,1:n)));
final=app.get_display_stats();wall=toc(started);sim=app.get_time()-before;fps=(final.frames-stats.frames)/wall;app.pause();
resume_time=app.get_time();resume=tic;app.start();wait_until(resume_time+.2,15);resume_wall=toc(resume);warm=app.get_display_stats();app.pause();
assert(warm.worker_cache_reused && warm.startup_wall_s<2,'V14:WarmStart','Resume reloaded the model or was unexpectedly slow.');
after=app.get_history();assert(max(abs(diff(after.time)-.02))<1e-9);
report=struct('passed',true,'continuous_changes',changes,'drag_wall_s',wall,'simulation_s',sim,...
 'real_time_ratio',sim/wall,'submitted_fps',fps,'maximum_callback_s',max_callback_s,...
 'cold_startup_wall_s',cold.startup_wall_s,'resume_startup_wall_s',warm.startup_wall_s,...
 'resume_to_02s_wall_s',resume_wall,'worker_cache_reused',warm.worker_cache_reused,...
 'last_command_applied',applied,'history_unchanged',true);disp(report);
save(fullfile(out,'dragging_checks.mat'),'report');
 function wait_until(target,timeout)
  progress=tic;while app.get_time()<target && toc(progress)<timeout,pause(.01);end
  assert(app.get_time()>=target,'V14:DragProgress','GUI failed to advance.');
 end
end
