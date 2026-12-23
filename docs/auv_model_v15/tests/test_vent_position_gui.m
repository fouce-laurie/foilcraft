function report=test_vent_position_gui()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','vent_surfacing');if ~exist(out,'dir'),mkdir(out);end
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();assert(P.flood.vent.hull_top_enable);
initial=app.get_state();assert(initial(3)==P.model.initial_depth_m && initial(3)==1);
x=auv_flood_initialize(zeros(12,1),P);x(3)=-P.flood.vent.position_b(3)-.02;app.set_state(x);
c=auv_command();c.pump_front=1;c.pump_rear=1;app.set_command(c);
tabs=findall(app.figure,'Tag','monitor_tabs');
for k=1:numel(tabs.Children),if strcmp(tabs.Children(k).Title,'舱水与双泵'),tabs.SelectedTab=tabs.Children(k);end;end
drawnow;
h=findall(app.figure,'Tag','top_vent_position');assert(isscalar(h) && abs(h.ZData-P.flood.vent.position_b(3))<1e-12);
table=findall(app.figure,'Tag','monitor_water');index=find(strcmp(table.Data(:,1),'顶部口离水高度'));
assert(isscalar(index) && abs(str2double(table.Data{index,2})-.02)<1e-10);
summary=findall(app.figure,'Tag','flood_summary');assert(contains(summary.Text,'离水高度 +2.0 cm'));
filename=fullfile(out,'new_session.mat');app.save_session(filename);app.load_session(filename);
Q=app.get_parameters();assert(Q.flood.vent.hull_top_enable && isequal(Q.flood.vent.position_b,P.flood.vent.position_b));
data=load(filename,'session');session=data.session;session.parameters.flood.vent=rmfield(session.parameters.flood.vent,'hull_top_enable');
legacy=fullfile(out,'legacy_vent_session.mat');save(legacy,'session');app.load_session(legacy);
Q=app.get_parameters();assert(~Q.flood.vent.hull_top_enable);
expected=Q.flood.geometry.center_b+[0;0;-Q.flood.geometry.dimensions_m(3)/2];
assert(norm(Q.flood.vent.position_b-expected)<1e-12);app.step();
app.load_session(filename);app.step();drawnow;exportapp(app.figure,fullfile(out,'gui.png'));
report=struct('passed',true,'opening_marker_matches_physics',true,'signed_water_clearance',true,...
 'new_session_roundtrip',true,'old_session_keeps_previous_geometry',true);disp(report);
save(fullfile(out,'gui_checks.mat'),'report');
end
