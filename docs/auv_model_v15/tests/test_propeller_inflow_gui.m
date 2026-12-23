function report=test_propeller_inflow_gui()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
out=fullfile(root,'output','propeller_inflow');if ~exist(out,'dir'),mkdir(out);end
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();assert(P.prop.empirical_enable && P.fixed_prop.empirical_enable);
assert(P.prop.lmodel.enable && P.fixed_prop.lmodel.enable);
assert(P.prop.advance_fit.enable && P.fixed_prop.advance_fit.enable);
assert(contains(app.figure.Name,'V15'));
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=2;app.set_state(x);
c=auv_command();c.folding_prop_rpm=2000;c.fixed_prop_rpm=2500;app.set_command(c);
tabs=findall(app.figure,'Tag','monitor_tabs');
for k=1:numel(tabs.Children),if strcmp(tabs.Children(k).Title,'推进与水翼'),tabs.SelectedTab=tabs.Children(k);end;end
app.step();h=findall(app.figure,'Tag','lower_propeller_summary');
assert(contains(h.Text,'轴向来流') && contains(h.Text,'轴功率') && contains(h.Text,'二次进速拟合'));
filename=fullfile(out,'gui_session.mat');app.save_session(filename);app.load_session(filename);
Q=app.get_parameters();assert(Q.prop.empirical_enable && Q.fixed_prop.empirical_enable);
assert(Q.prop.lmodel.enable && Q.fixed_prop.lmodel.enable);
assert(Q.prop.advance_fit.enable && Q.fixed_prop.advance_fit.enable);
data=load(filename,'session');session=data.session;
assert(strcmp(session.format,'auv_v15_framework'));
for name={'prop','fixed_prop'},session.parameters.(name{1})=rmfield(session.parameters.(name{1}),'advance_fit');end
previous=fullfile(out,'previous_lmodel_session.mat');save(previous,'session');app.load_session(previous);
Q=app.get_parameters();assert(Q.prop.lmodel.enable && Q.fixed_prop.lmodel.enable);
assert(~Q.prop.advance_fit.enable && ~Q.fixed_prop.advance_fit.enable);app.step();
assert(contains(h.Text,'L-model'));
for name={'prop','fixed_prop'},session.parameters.(name{1})=rmfield(session.parameters.(name{1}),'lmodel');end
simple=fullfile(out,'previous_empirical_session.mat');save(simple,'session');app.load_session(simple);
Q=app.get_parameters();assert(Q.prop.empirical_enable && ~Q.prop.lmodel.enable && ~Q.fixed_prop.lmodel.enable);app.step();
fields={'empirical_enable','empirical_pitch_deg','empirical_drag_floor_fraction','wake_fraction'};
for name={'prop','fixed_prop'},session.parameters.(name{1})=rmfield(session.parameters.(name{1}),fields);end
legacy=fullfile(out,'legacy_session.mat');save(legacy,'session');app.load_session(legacy);
Q=app.get_parameters();assert(~Q.prop.empirical_enable && ~Q.fixed_prop.empirical_enable);app.step();
app.load_session(filename);app.step();drawnow;exportapp(app.figure,fullfile(out,'gui.png'));
report=struct('passed',true,'lmodel_monitor',true,'inflow_and_shaft_power_monitor',true,'new_session_roundtrip',true,'previous_empirical_preserved',true,'legacy_physics_preserved',true);
save(fullfile(out,'gui_checks.mat'),'report');disp(report);
end
