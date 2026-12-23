function T=benchmark_gui_animation(duration)
% Visible CAD and full telemetry/history, after startup and loading complete.
if nargin<1,duration=20;end
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
app=launch_v15_gui();cleanup=onCleanup(@()app.close());P=app.get_parameters();
x=auv_flood_initialize(zeros(12,1),P);x(13)=0;x(14)=P.flood.capacity_m3;app.set_state(x);
c=auv_command();c.fixed_prop_rpm=1738;c.folding_prop_rpm=1738;app.set_command(c);
app.start();warm=tic;
while app.get_time()<.2 && toc(warm)<90,pause(.01);end
assert(app.get_time()>=.2,'V14:AnimationStart','GUI failed to advance.');
before=app.get_time();previous=app.get_display_stats();started=tic;
while toc(started)<duration,pause(.005);end
stats=app.get_display_stats();wall=toc(started);sim=app.get_time()-before;
frames=stats.frames-previous.frames;fps=frames/wall;app.pause();H=app.get_history();
assert(max(abs(diff(H.time)-.02))<1e-10 && size(H.state,2)==numel(H.time));
T=table(sim,wall,sim/wall,frames,fps,'VariableNames',{'simulation_s','wall_s','real_time_ratio','submitted_frames','submitted_fps'});disp(T);
out=fullfile(root,'output','gui_speed_v14');save(fullfile(out,'animation_benchmark.mat'),'T','stats');writetable(T,fullfile(out,'animation_benchmark.csv'));
end
