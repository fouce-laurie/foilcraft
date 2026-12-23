function report=test_prop_pair_lowering()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();Q=P;Q.layout.prop_pair_lowered_enable=true;Q=auv_parameters(Q);
shift=[0;0;.18];c=auv_command();
for angle=[0 23 50]
 c.fold_front_deg=angle;c.fold_rear_deg=angle;
 for rate=[0 .04]
  A=P;B=Q;A.transition.fold_rate_r=rate;B.transition.fold_rate_r=rate;
  a=auv_geometry(c,A);b=auv_geometry(c,B);
  assert(norm(b.r_prop-a.r_prop-shift)<1e-12);
  assert(norm(b.r_fixed_prop-a.r_prop)<1e-12);
  assert(norm((b.r_fixed_prop-b.r_prop)-(a.r_fixed_prop-a.r_prop))<1e-12);
  assert(isequal(a.r_rw,b.r_rw) && isequal(a.R_prop,b.R_prop) && isequal(a.rdot_prop,b.rdot_prop));
  B.model.geometry_acceleration_enable=false;plain=auv_geometry(c,B);
  assert(norm(plain.r_prop-b.r_prop)<1e-12);
 end
end
for j=1:20
 Q=auv_parameters(Q);assert(norm(Q.geom.prop.offset_rear_tip_b-P.geom.prop.offset_rear_tip_b-shift)<1e-12);
 Q.layout.prop_pair_lowered_enable=false;Q=auv_parameters(Q);
 assert(norm(Q.geom.prop.offset_rear_tip_b-P.geom.prop.offset_rear_tip_b)<1e-12);
 Q.layout.prop_pair_lowered_enable=true;Q=auv_parameters(Q);
end
c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=10;
A=P;A.prop.direct_thrust_enable=true;A.prop.direct_thrust_N=100;
A.fixed_prop.direct_thrust_enable=true;A.fixed_prop.direct_thrust_N=120;A=auv_parameters(A);
B=A;B.layout.prop_pair_lowered_enable=true;B=auv_parameters(B);
[ta,da]=auv_force_propellers(x,c,A,0);[tb,db]=auv_force_propellers(x,c,B,0);
assert(norm(tb(1:3)-ta(1:3))<1e-10);
assert(norm(tb(4:6)-ta(4:6)-cross(shift,ta(1:3)))<1e-10);
assert(norm(db.fixed.position_b-da.folding.position_b)<1e-12);
% The numeric RHS must still agree with its MATLAB reference after the move.
[fast,df]=auv_dynamics_rhs(x,c,B,0);B.model.exact_acceleration_enable=false;
[slow,ds]=auv_dynamics_rhs(x,c,B,0);
assert_model_equivalent(fast,slow,1e-7,1e-9,'lowered_rhs');
assert_model_equivalent(df.total_wrench_b,ds.total_wrench_b,1e-7,1e-9,'lowered_wrench');
app=auv_maneuvering_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
switch_handle=findall(app.figure,'Tag','prop_pair_lowered_enable');
switch_handle.Value=true;feval(switch_handle.ValueChangedFcn,switch_handle,[]);
Q=app.get_parameters();assert(Q.layout.prop_pair_lowered_enable);
g=auv_geometry(app.get_command(),Q);upper=findall(app.figure,'Tag','fixed_tail_propeller');
assert(norm([upper.XData;upper.YData;upper.ZData]-g.r_fixed_prop)<1e-12);
out=fullfile(root,'output','prop_pair_lowering');if ~exist(out,'dir'),mkdir(out);end
session=fullfile(out,'session.mat');app.save_session(session);app.set_prop_pair_lowered(false);app.load_session(session);
Q=app.get_parameters();assert(Q.layout.prop_pair_lowered_enable && switch_handle.Value);
saved=load(session,'session');old=saved.session;
old.parameters.fold.delta_max=deg2rad(55);old.command.fold_front_deg=55;old.command.fold_rear_deg=55;
legacy=fullfile(out,'legacy_55_degree_session.mat');legacy_data=struct('session',old);
save(legacy,'-struct','legacy_data');
app.load_session(legacy);Q=app.get_parameters();cc=app.get_command();
assert(abs(rad2deg(Q.fold.delta_max)-50)<1e-12 && cc.fold_front_deg==50 && cc.fold_rear_deg==50);
front=findall(app.figure,'Tag','fold_front_deg');front_slider=findall(app.figure,'Tag','fold_front_deg_slider');
assert(front.Limits(2)==50 && front_slider.Limits(2)==50);
app.load_session(session);
before=app.get_history();app.start();wait_until(.2,90);
app.set_prop_pair_lowered(false);wait_layout(false);
app.set_prop_pair_lowered(true);wait_layout(true);
app.pause();after=app.get_history();assert(isequaln(before.state,after.state(:,1:size(before.state,2))));
assert(max(abs(diff(after.time)-.02))<1e-9 && all(isfinite(after.state),'all'));
drawnow;exportapp(app.figure,fullfile(out,'gui.png'));
report=struct('passed',true,'body_z_shift_m',.18,'relative_position_preserved',true,...
 'all_fold_angles',true,'no_accumulation',true,'force_moment_consistent',true,...
 'compiled_rhs_equivalent',true,'gui_live_toggle',true,'session_round_trip',true);disp(report);
save(fullfile(out,'checks.mat'),'report');
 function wait_until(target,timeout)
  started=tic;while app.get_time()<target && toc(started)<timeout,pause(.02);end
  assert(app.get_time()>=target,'V14:LayoutProgress','GUI did not advance.');
 end
 function wait_layout(value)
  started=tic;n=numel(app.get_history().time);found=false;
  while toc(started)<20
   pause(.02);h=app.get_history();
   found=numel(h.time)>n && any(h.prop_pair_lowered_enable(n+1:end)==value);
   if found,break;end
  end
  assert(found && strcmp(app.timer.Running,'on'),'V14:LayoutLive','Live layout change was not applied.');
 end
end
