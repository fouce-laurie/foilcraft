function validate_surface_rate()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
p=auv_parameters();a=auv_command();b=a;a.main_flap_deg=[-20;20;-5;5];a.rudder_deg=-20;a.glide_rudder_deg=20;
b.main_flap_deg=-a.main_flap_deg;b.rudder_deg=20;b.glide_rudder_deg=-20;b.fold_front_deg=50;b.fold_rear_deg=50;
[n,q]=v14_ros_command(a,b,p,.02);
assert(max(abs(n.main_flap_deg-a.main_flap_deg))<=1.8+1e-12);
assert(abs(n.rudder_deg-a.rudder_deg-1.8)<1e-12);
assert(abs(n.glide_rudder_deg-a.glide_rudder_deg+1.8)<1e-12);
assert(n.fold_front_deg==a.fold_front_deg && q.transition.fold_rate_limit==p.transition.fold_rate_limit);
assert(abs(q.transition.fold_accel_f)<=p.transition.fold_accel_limit);
b=a;b.main_flap_deg=a.main_flap_deg+[.1;-.1;.2;-.2];
[n,~]=v14_ros_command(a,b,p,.02);assert(max(abs(n.main_flap_deg-b.main_flap_deg))<1e-12);
report=struct('passed',true,'surface_rate_deg_s',90,'sample_s',.02,'maximum_surface_increment_deg',1.8,'fold_rate_unchanged',true);
fid=fopen(fullfile(deploy,'results/surface_rate_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
