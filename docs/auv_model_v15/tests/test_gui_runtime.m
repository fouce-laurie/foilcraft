function report=test_gui_runtime()
% 精细RK4、完整显示的真实timer运行；暂停后核对完整曲线与原始状态。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
app=auv_maneuvering_gui();clean=onCleanup(@()app.close());app.figure.Visible='off'; %#ok<NASGU>
assert(isempty(findall(app.figure,'Tag','integration_method')) && isempty(findall(app.figure,'Tag','runtime_display_mode')));
P=app.get_parameters();assert(~isfield(P.model,'adaptive_max_step'));
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;
app.set_state(x);c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;app.set_command(c);
app.step();app.reset();drawnow;pause(.1);
timer=tic;app.start();progress=tic;
while app.get_time()<.2 && toc(progress)<30,pause(.01);end % Test progress separately from synchronous cold pool creation.
app.pause();wall=toc(timer);simulation=app.get_time();h=app.get_history();
assert(simulation>=.2,'V14:GuiRuntime','GUI未完成运行推进。');
assert(numel(h.time)>=11 && size(h.state,2)==numel(h.time) && size(h.model_wrench,2)==numel(h.time));
plot=findall(app.figure,'Tag','history_speed');assert(isequal(plot.XData,h.time));
current=findall(app.figure,'Tag','current_state');visible=app.get_state();if numel(visible)>=14,visible(14)=[];end;assert(isequal(current.Data,visible));
assert(strcmp(app.timer.Running,'off'));stopped=app.get_time();pause(.05);assert(app.get_time()==stopped);
% 撤回快算设置后，先前保存的会话仍可载入，但运行设置必须为当前精细路径。
old=fullfile(root,'output','performance','gui_runtime_session.mat');
if exist(old,'file')==2
 app.load_session(old);Q=app.get_parameters();assert(~isfield(Q.model,'integration_method'));
 before=app.get_time();app.step();assert(app.get_time()>before);
end
report=struct('passed',true,'wall_s',wall,'simulation_s',simulation,'real_time_ratio',simulation/wall,...
 'history_samples',numel(h.time),'method','rk4','display','full');
save(fullfile(root,'output','performance','gui_equivalent_runtime.mat'),'report');disp(report);
end
