function report=test_gui_reset_browser_buttons()
% Native browser button presses while the real simulation timer is active.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','gui_reset_v14');if ~exist(out,'dir'),mkdir(out);end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.5;app.set_state(x);
c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;app.set_command(c);
tc=matlab.uitest.TestCase.forInteractiveUse;
run=findall(app.figure,'Tag','run_simulation');reset=findall(app.figure,'Tag','reset_simulation');apply=findall(app.figure,'Tag','apply_initial');
table=findall(app.figure,'Tag','initial_state');table.Data(3)=2;
tc.press(apply);value=app.get_state();assert(app.get_time()==0 && value(3)==2);
applied=app.get_state();times=zeros(3,1);
for k=1:3
 tc.press(run);clock=tic;
 while app.get_time()<.2 && toc(clock)<90,pause(.01);end
 assert(app.get_time()>=.2);
 table.Data(3)=1;clock=tic;tc.press(reset);times(k)=toc(clock);
 pause(.1);assert(app.get_time()==0 && isequal(app.get_state(),applied) && table.Data(3)==1);
 assert(contains(findall(app.figure,'Tag','control_feedback').Text,'已复位'));
 fprintf('BROWSER_RESET %d wall %.5f t %.3f\n',k,times(k),app.get_time());
end
exportapp(app.figure,fullfile(out,'native_reset_buttons.png'));
report=struct('passed',true,'native_run_reset_cycles',3,'native_apply',true,'reset_press_wall_s',times);disp(report);
save(fullfile(out,'browser_reset_checks.mat'),'report');
end
