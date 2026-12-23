function report=test_cabin_momentum_gui()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','cabin_momentum_v14');
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close());app.figure.Visible='off'; %#ok<NASGU>
P=app.get_parameters();P.flood.two_phase.enable=false;app.set_parameters(P);x=auv_flood_initialize(zeros(12,1),P);x(3)=.4;
x(13)=.5*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);x(15)=.12;
app.set_state(x);assert(numel(app.get_state())==18);
tabs=findall(app.figure,'Tag','monitor_tabs');
if isempty(tabs),groups=findall(app.figure,'Type','uitabgroup');else,groups=tabs;end
for wanted={'构型与边界','舱水与双泵'}
 for j=1:numel(groups)
  children=groups(j).Children;
  for k=1:numel(children),if strcmp(children(k).Title,wanted{1}),groups(j).SelectedTab=children(k);drawnow;end;end
 end
end
c=auv_command();c.pump_front=1;c.pump_rear=1;app.set_command(c);
for k=1:3,app.step();end
H=app.get_history();assert(size(H.state,1)==18 && size(H.cabin_relative_wrench,1)==6);
assert(all(isfinite(H.cabin_modal_mass_kg)) && all(H.cabin_modal_mass_kg>0));
assert(all(H.pump_flows_m3_s(:,end)>0));
initial=findall(app.figure,'Tag','initial_state');current=findall(app.figure,'Tag','current_state');
assert(numel(initial.Data)==17 && numel(current.Data)==17);
assert(any(contains(string(current.RowName),'纵向模态坐标')));
plots=findall(app.figure,'Tag','history_tabs');children=plots.Children;
for k=1:numel(children),if strcmp(children(k).Title,'舱水与双泵曲线'),plots.SelectedTab=children(k);end;end
drawnow;
line=findall(app.figure,'Tag','history_slosh');assert(isequaln(line.YData,H.state(15,:)));
filename=fullfile(out,'gui_new_session.mat');app.save_session(filename);original=app.get_state();
app.load_session(filename);assert(isequal(app.get_state(),original));
app.reset();assert(app.get_time()==0 && numel(app.get_state())==18);
% Old saved run keeps its previous physics and original historical rows.
app.load_session(fullfile(root,'output','当前运动测试.mat'));
old=app.get_parameters();assert(~old.flood.internal.enable && numel(app.get_state())==14);
app.step();assert(numel(app.get_state())==14);
app.load_session(filename);assert(numel(app.get_state())==18);
% Exercise process-owned streaming, live flap/pump edits, pause and reset.
app.start();started=tic;
while app.get_time()<.2 && toc(started)<60,pause(.01);end
assert(app.get_time()>=.2,'V14:CabinGUIStream','Background simulation did not advance.');
startup_s=toc(started);now=app.get_time();c=app.get_command();c.main_flap_deg=[2;2;-1;-1];c.pump_front=.4;
edited=tic;app.set_command(c);edit_s=toc(edited);
while app.get_time()<now+1 && toc(started)<65,pause(.01);end
app.pause();assert(app.get_time()>=now+1 && numel(app.get_state())==18);
assert(all(isfinite(app.get_state())) && all(isfinite(app.get_history().state),'all'));
app.reset();assert(app.get_time()==0 && numel(app.get_state())==18);
% Optional identified residual retains its own state after the new 4 states.
Q=app.get_parameters();Q.cabin_retained.enable=true;Q.cabin_retained.model=@zero;
Q.cabin_retained.state_count=1;Q.cabin_retained.initial_state=.1;
app.set_parameters(Q);assert(numel(app.get_state())==19);app.step();
Q.cabin_retained.enable=false;app.set_parameters(Q);assert(numel(app.get_state())==18);
% Both directions of the new physics switch work without stale state rows.
Q.flood.two_phase.enable=false;Q.flood.internal.enable=false;app.set_parameters(Q);assert(numel(app.get_state())==14);
Q.flood.internal.enable=true;app.set_parameters(Q);assert(numel(app.get_state())==18);
app.load_session(filename);
exportapp(app.figure,fullfile(out,'gui_cabin_momentum.png'));
report=struct('passed',true,'new_18_state_save_restore',true,'old_14_state_physics_preserved',true,...
 'reset_and_parameter_switches',true,'residual_19th_state',true,'live_monitor_and_history',true);
report.background_startup_s=startup_s;report.live_edit_callback_s=edit_s;
save(fullfile(out,'gui_checks.mat'),'report');disp(report);
end
function [tau,rate]=zero(~,~,~,~,z,~),tau=zeros(6,1);rate=-z;end
