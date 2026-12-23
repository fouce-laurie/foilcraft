function report=test_gui_reset_controls()
% Actual button callbacks, unapplied edits, startup cancellation and stale jobs.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','gui_reset_v14');if ~exist(out,'dir'),mkdir(out);end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.4;app.set_state(x);
applied=app.get_state();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;app.set_command(c);
initial=findall(app.figure,'Tag','initial_state');feedback=findall(app.figure,'Tag','control_feedback');
run=findall(app.figure,'Tag','run_simulation');reset=findall(app.figure,'Tag','reset_simulation');apply=findall(app.figure,'Tag','apply_initial');
assert(isequal(run.Text,'运行') && isequal(reset.Text,'复位') && isequal(apply.Text,'应用初态'));
% A pending draft must not sneak into Reset. Applying it creates the new base.
initial.Data(3)=4;initial.Data(7)=.6;app.step();started=tic;click(reset);reset_wall=toc(started);
assert(app.get_time()==0 && isequal(app.get_state(),applied) && initial.Data(3)==4);
assert(contains(feedback.Text,'已复位'));check_reset_history();
click(apply);applied=app.get_state();assert(applied(3)==4 && applied(7)==.6 && app.get_time()==0);
initial.Data(3)=5;click(reset);assert(isequal(app.get_state(),applied) && initial.Data(3)==5);
% Start returns immediately, including before a process pool exists.
started=tic;click(run);start_callback_s=toc(started);fprintf('START_CALLBACK %.6f phase %s\n',start_callback_s,app.get_run_phase());assert(start_callback_s<1);
assert(strcmp(app.get_run_phase(),'queued') && contains(feedback.Text,'运行指令'));
click(reset);pause(.15);assert(app.get_time()==0 && strcmp(app.timer.Running,'off'));
assert(isequal(app.get_state(),applied) && strcmp(run.Enable,'on'));
% Prepare the process pool, then cancel while the worker loads the table.
click(run);clock=tic;
while ~strcmp(app.get_run_phase(),'loading') && ~strcmp(app.get_run_phase(),'running') && toc(clock)<90,pause(.005);end
assert(~strcmp(app.get_run_phase(),'queued'));started=tic;click(reset);cancel_loading_wall=toc(started);
pause(.1);assert(app.get_time()==0 && strcmp(app.timer.Running,'off'));
timings=zeros(3,3);
for k=1:3
 click(run);wait_until(.2,90);before=app.get_time();click(findall(app.figure,'Tag','pause_simulation'));
 assert(app.get_time()>=before && strcmp(app.timer.Running,'off'));
 click(run);wait_until(before+.12,30);
 started=tic;click(reset);timings(k,:)=[toc(started),app.get_time(),size(app.get_history().state,2)];
 assert(isequal(app.get_state(),applied));check_reset_history();
 pause(.15);assert(app.get_time()==0 && strcmp(app.timer.Running,'off'),'V14:StaleReset','A stale worker changed the reset state.');
end
% Apply during a live run, then reset to it despite another unapplied edit.
click(run);wait_until(.2,30);initial.Data(3)=2.5;click(apply);applied=app.get_state();
assert(app.get_time()==0 && applied(3)==2.5);initial.Data(3)=1.5;app.step();click(reset);
assert(isequal(app.get_state(),applied) && initial.Data(3)==1.5);check_reset_history();
% Bad draft does not change the committed initial/current state; UI says why.
initial.Data(13)=-1;click(apply);assert(isequal(app.get_state(),applied) && contains(feedback.Text,'操作失败'));
click(reset);assert(isequal(app.get_state(),applied) && contains(feedback.Text,'已复位'));
report=struct('passed',true,'separate_apply_reset',true,'draft_not_applied_by_reset',true,...
 'cancel_queued_start',true,'cancel_loading',true,'repeated_run_pause_reset',true,...
 'start_callback_s',start_callback_s,'first_reset_s',reset_wall,...
 'cancel_loading_s',cancel_loading_wall,'repeat_reset_timings',timings);disp(report);
initial.Data=applied([1:13,15:end]);exportapp(app.figure,fullfile(out,'separate_reset_controls.png'));
save(fullfile(out,'reset_checks.mat'),'report');
 function click(button),feval(button.ButtonPushedFcn,button,[]);end
 function wait_until(target,timeout)
  clock=tic;while app.get_time()<target && toc(clock)<timeout,pause(.01);end
  assert(app.get_time()>=target,'V14:ResetProgress','Run did not advance: %s',feedback.Text);
 end
 function check_reset_history()
  H=app.get_history();assert(isequal(H.time,0) && size(H.state,2)==1 && isequal(H.state,app.get_state()));
  current=findall(app.figure,'Tag','current_state');display=app.get_state();display(14)=[];assert(isequal(current.Data,display));
  line=findall(app.figure,'Tag','history_speed');assert(isequal(line.XData,0));
  assert(strcmp(app.timer.Running,'off') && strcmp(app.get_run_phase(),'idle'));
 end
end
