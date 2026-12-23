function report=test_dry_cg_tuning()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();target=[-.35;.012;-.025];
for angle=[0 23 50]
 c.fold_front_deg=angle;c.fold_rear_deg=angle;
 [Q,info]=auv_set_dry_cg(P,c,target);
 assert(norm(info.center_of_gravity_b-target)<1e-12);
 unchanged=Q;unchanged.mass.hull_cg_b=P.mass.hull_cg_b;
 assert(isequaln(unchanged,P),'Only the hull CG may change.');
 for volume=[0 P.flood.capacity_m3/2 P.flood.capacity_m3]
  x=auv_flood_initialize(zeros(12,1),Q);x(13)=volume;x(4:5)=[.2;-.1];
  water=auv_flood_mass_properties(x,Q,[],[],c);
  [~,wet]=auv_rigid_body_matrix(auv_geometry(c,Q),Q,water);
  expected=(info.dry_mass_kg*target+water.mass_kg*water.center_b)/wet.mass_total;
  assert(norm(wet.center_of_gravity_b-expected)<1e-12);
 end
end
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
app.figure.Position=[35 40 1700 960];
tabs=findall(app.figure,'Tag','monitor_tabs');tabs.SelectedTab=findall(app.figure,'Tag','cg_tuning_tab');drawnow;
P=app.get_parameters();c=app.get_command();[~,base]=auv_rigid_body_matrix(auv_geometry(c,P),P);
target=base.center_of_gravity_b+[.015;-.004;-.008];app.set_dry_cg(target);
Q=app.get_parameters();[~,dry]=auv_rigid_body_matrix(auv_geometry(c,Q),Q);assert(norm(dry.center_of_gravity_b-target)<1e-12);
edit=findall(app.figure,'Tag','dry_cg_x');edit.Value=target(1)+.01;feval(edit.ValueChangedFcn,edit,[]);
slider=findall(app.figure,'Tag','dry_cg_z_slider');feval(slider.ValueChangingFcn,slider,struct('Value',target(3)-.005));
feval(slider.ValueChangedFcn,slider,struct('Value',target(3)-.005));
before=app.get_history();app.start();wait_until(.2,90);
P=app.get_parameters();[~,dry]=auv_rigid_body_matrix(auv_geometry(app.get_command(),P),P);
target=dry.center_of_gravity_b+[.02;.003;-.002];
for axis_index=1:3
 axis_name={'x','y','z'};edit=findall(app.figure,'Tag',['dry_cg_' axis_name{axis_index}]);
 edit.Value=target(axis_index);feval(edit.ValueChangedFcn,edit,[]);
end
started=tic;ack=false;
while toc(started)<20
 pause(.02);H=app.get_history();Q=app.get_parameters();
 [~,dry]=auv_rigid_body_matrix(auv_geometry(app.get_command(),Q),Q);
 ack=norm(dry.center_of_gravity_b-target)<1e-12 && any(vecnorm(H.hull_cg_b-Q.mass.hull_cg_b)<1e-12);
 feedback=findall(app.figure,'Tag','cg_tuning_feedback');
 if ack && ~contains(feedback.Text,'等待'),break;end
end
assert(ack && strcmp(app.timer.Running,'on'));t=app.get_time();wait_until(t+.15,20);app.pause();
H=app.get_history();assert(isequaln(H.state(:,1:size(before.state,2)),before.state));
assert(max(abs(diff(H.time)-.02))<1e-9 && all(isfinite(H.state),'all'));
out=fullfile(root,'output','dry_cg_tuning');if ~exist(out,'dir'),mkdir(out);end
session=fullfile(out,'session.mat');app.save_session(session);saved=app.get_parameters();
app.set_dry_cg(target+[.01;0;0]);app.load_session(session);Q=app.get_parameters();
assert(isequal(saved.mass.hull_cg_b,Q.mass.hull_cg_b));
drawnow;exportapp(app.figure,fullfile(out,'gui.png'));
report=struct('passed',true,'all_fold_angles',true,'water_excluded',true,'only_hull_cg_changed',true,...
 'live_update',true,'history_preserved',true,'session_round_trip',true);disp(report);
save(fullfile(out,'checks.mat'),'report');
 function wait_until(target_time,timeout)
  started_wait=tic;while app.get_time()<target_time && toc(started_wait)<timeout,pause(.02);end
  assert(app.get_time()>=target_time,'V14:CGProgress','GUI did not advance.');
 end
end
