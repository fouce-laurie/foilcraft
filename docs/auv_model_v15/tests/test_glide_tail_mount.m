function report=test_glide_tail_mount()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();P=auv_parameters();c=auv_command();
assert(P.glide_tail.mount_fraction==.75);h=1e-6;
for angle=[0,15,35,50]
 c.fold_front_deg=angle;c.fold_rear_deg=angle;Q=P;
 if angle>0 && angle<50,Q.transition.fold_rate_r=.12;else,Q.transition.fold_rate_r=0;end
 g=auv_geometry(c,Q);m=auv_glide_tail_geometry(c,Q,g);
 expected=[.75*Q.geom.rear.arm.L;0;0]+Q.glide_tail.mount_offset_local;
 assert(norm(g.R_r_arm'*(m.position_b-Q.geom.rear.hinge_b)-expected)<1e-12);
 cp=c;cm=c;cp.fold_rear_deg=angle+rad2deg(h*Q.transition.fold_rate_r);cm.fold_rear_deg=angle-rad2deg(h*Q.transition.fold_rate_r);
 mp=auv_glide_tail_geometry(cp,Q,auv_geometry(cp,Q));mm=auv_glide_tail_geometry(cm,Q,auv_geometry(cm,Q));
 assert(norm((mp.position_b-mm.position_b)/(2*h)-m.velocity_b)<1e-8);
 x=auv_flood_initialize(zeros(12,1),Q);x(3)=3;x(7)=1;
 [~,r]=auv_force_rudders(x,c,Q,0);assert(norm(r.glide.position_b-m.position_b)<1e-12);
end
app=launch_v15_gui();cleanup=onCleanup(@()app.close());app.figure.Visible='off';
app.set_command(c);patch=findall(app.figure,'Tag','rear_rod_glide_rudder');
assert(~isempty(patch) && norm(mean(patch.Vertices,1)'-m.position_b)<1e-12 && strcmp(patch.Visible,'on'));
c.fold_front_deg=0;c.fold_rear_deg=0;app.set_command(c);assert(strcmp(patch.Visible,'off'));
% Old beyond-tip parameter is retired, including complete saved parameters.
old=P;old.glide_tail.offset_rear_tip_local=[.12;0;.055];fixed=auv_parameters(old);
assert(~isfield(fixed.glide_tail,'offset_rear_tip_local') && fixed.glide_tail.mount_fraction==.75);
report=struct('passed',true,'station_fraction',.75,'mount_and_force_and_display_agree',true,'velocity_finite_difference',true);disp(report);
save(fullfile(root,'output','lateral_onset_v14','mount_checks.mat'),'report');
end
