function report=test_pump_air_gui()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','pump_air_model');if ~exist(out,'dir'),mkdir(out);end
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(3)=.1;
x(13)=.45*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
x(19:22)=[.3;.05;.1;.6];app.set_state(x);
c=auv_command();c.pump_front=1;c.pump_rear=1;app.set_command(c);
tabs=findall(app.figure,'Tag','monitor_tabs');
for k=1:numel(tabs.Children),if strcmp(tabs.Children(k).Title,'舱水与双泵'),tabs.SelectedTab=tabs.Children(k);end;end
app.step();assert(numel(app.get_state())==22);
table=findall(app.figure,'Tag','monitor_water');assert(any(contains(string(table.Data(:,1)),'引水程度')));
states=findall(app.figure,'Tag','current_state');assert(numel(states.Data)==21 && any(contains(string(states.RowName),'吸气影响')));
filename=fullfile(out,'gui_session.mat');app.save_session(filename);original=app.get_state();
app.load_session(filename);assert(isequal(app.get_state(),original));
data=load(filename,'session');session=data.session;
session.parameters.flood=rmfield(session.parameters.flood,'two_phase');
session.state=session.state(1:18);session.initial_state=session.initial_state(1:18);
session.applied_initial_state=session.applied_initial_state(1:18);session.history.state=session.history.state(1:18,:);
legacy18=fullfile(out,'legacy18.mat');save(legacy18,'session');
app.load_session(legacy18);Q=app.get_parameters();assert(~Q.flood.two_phase.enable && numel(app.get_state())==18);app.step();
session.parameters.flood.internal.enable=false;
session.state=session.state(1:14);session.initial_state=session.initial_state(1:14);
session.applied_initial_state=session.applied_initial_state(1:14);session.history.state=session.history.state(1:14,:);
legacy14=fullfile(out,'legacy14.mat');save(legacy14,'session');
app.load_session(legacy14);assert(numel(app.get_state())==14);app.step();
app.load_session(filename);Q=app.get_parameters();Q.flood.two_phase.enable=false;app.set_parameters(Q);assert(numel(app.get_state())==18);
Q.flood.two_phase.enable=true;app.set_parameters(Q);assert(numel(app.get_state())==22);
app.load_session(filename);before=app.get_time();app.start();started=tic;
while app.get_time()<before+.3 && toc(started)<90,pause(.02);end
assert(app.get_time()>=before+.3,'V14:PumpAirGUI','Background model did not advance.');
c=app.get_command();c.pump_front=.4;app.set_command(c);before=app.get_time();
while app.get_time()<before+.15 && toc(started)<95,pause(.02);end
app.pause();H=app.get_history();assert(size(H.state,1)==22 && all(isfinite(H.state),'all'));
assert(size(H.pump_gas_memory,2)==numel(H.time) && all(H.state(19:22,:)>=0 & H.state(19:22,:)<=1,'all'));
drawnow;exportapp(app.figure,fullfile(out,'gui.png'));
report=struct('passed',true,'state22_monitor',true,'old14_and18_sessions',true,...
 'mode_switches',true,'live_stream_and_commands',true,'all_history_recorded',true);disp(report);
save(fullfile(out,'gui_checks.mat'),'report');
end
