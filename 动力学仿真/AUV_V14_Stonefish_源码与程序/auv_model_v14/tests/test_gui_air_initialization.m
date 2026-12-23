function report=test_gui_air_initialization()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
app=launch_v14_gui();cleanup=onCleanup(@()app.close());app.figure.Visible='off';P=app.get_parameters();
initial=findall(app.figure,'Tag','initial_state');current=findall(app.figure,'Tag','current_state');
assert(numel(initial.Data)==13 && numel(current.Data)==13);
assert(~any(contains(initial.RowName,'气量')) && ~any(contains(current.RowName,'气量')));
for fraction=[0,.4,1]
 initial.Data(13)=fraction*P.flood.capacity_m3;app.apply_initial();x=app.get_state();
 assert(abs(x(13)-fraction*P.flood.capacity_m3)<1e-12);
 assert(abs(x(14)-(1-fraction)*P.flood.capacity_m3)<1e-12);
 if fraction<1,f=auv_flood_system(x,app.get_command(),P,0);assert(abs(f.air_pressure_Pa-P.flood.atmosphere_pressure_Pa)<1e-7);end
end
x=zeros(14,1);app.set_state(x);fixed=app.get_state();assert(fixed(14)==P.flood.capacity_m3);
app.set_state(zeros(13,1));assert(isequal(app.get_state(),fixed));
% A valid compressed state survives session restoration; initialization input
% alone is hidden. Gas pressure is never reset at every RK4 evaluation.
x(13)=.5*P.flood.capacity_m3;x(14)=P.flood.capacity_m3;app.set_state(x);
file=[tempname '.mat'];remove=onCleanup(@()delete(file));app.save_session(file); %#ok<NASGU>
app.set_state(zeros(12,1));app.load_session(file);assert(isequal(app.get_state(),x));
saved=load(file,'session');session=saved.session;session.state(13:14)=0;session.initial_state(13:14)=0;
save(file,'session');app.load_session(file);fixed=app.get_state();assert(fixed(13)==0 && fixed(14)==P.flood.capacity_m3);
H=app.get_history();assert(isequal(H.state(:,end),fixed));
app.step();assert(all(isfinite(app.get_state())));
report=struct('passed',true,'user_state_rows',13,'empty_partial_full_atmospheric',true,...
 'legacy_zero_air_repaired',true,'compressed_running_session_preserved',true);disp(report);
out=fullfile(root,'output','lateral_onset_v14');save(fullfile(out,'gui_air_checks.mat'),'report');
end
