function validate_fast_step()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
assert(exist('v14_native_step','file')==3);[~,valid]=v14_performance_entries();assert(valid || strcmp(getenv('V14_VALIDATE_FAST_STEP'),'1'));P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
cases={};cases{end+1}={x,c,P};x(3)=4;x(7)=1.5;c.folding_prop_rpm=2000;c.fixed_prop_rpm=1500;c.main_flap_deg=[2;-1;-3;1];c.pump_front=1;c.pump_rear=.5;cases{end+1}={x,c,P};
x(3)=.1;x(4:6)=[.1;-.12;.4];x(7:12)=[1;.03;-.04;.05;.06;-.07];x(13:14)=P.flood.capacity_m3*.5;c.fold_front_deg=30;c.fold_rear_deg=30;c.side_wing_rotation_deg=[2;-3];cases{end+1}={x,c,P};
Q=P;Q.transition.fold_rate_f=.03;Q.transition.fold_rate_r=.03;Q.geom.main_wing_installation_deg=[2;3;-2;-3];Q=auv_parameters(Q);x(3)=2;c.fold_front_deg=55;c.fold_rear_deg=55;cases{end+1}={x,c,Q};
for angles=[.6,1.4,pi/2,2.0,-2.5]
 y=x;y(3)=.05;y(4)=angles;y(5)=angles/2;cases{end+1}={y,c,P};
end
Q=P;Q.transition.fold_rate_f=1;Q.transition.fold_accel_f=2;Q.transition.fold_rate_limit=1.01;c.fold_front_deg=54.95;cases{end+1}={x,c,Q};
Q=P;Q.transition.fold_trajectory_enable=true;Q.transition.fold_trajectory_duration=1;Q.transition.fold_trajectory_time=.45;Q.transition.fold_trajectory_coeff=[0 0 0 10 -15 6;0 0 0 10 -15 6]*.5;cases{end+1}={x,c,Q};
y=x;y(3)=-2;y(13)=0;y(14)=P.flood.capacity_m3;cases{end+1}={y,c,P};
rows=[];times=zeros(numel(cases),2);
for j=1:numel(cases)
 v=cases{j};tic;[ref,dr]=auv_step(v{1},v{2},.02,v{3},.1);times(j,1)=toc;
 tic;[fast,df]=v14_fast_step(v{1},v{2},.02,v{3},.1);times(j,2)=toc;
 delta=max(abs(ref-fast));row=struct('case',j,'max_state_error',delta,'force_error',max(abs(dr.total_wrench_b-df.total_wrench_b)),'matrix_error',max(abs(dr.matrices.M(:)-df.matrices.M(:))),'reference_s',times(j,1),'fast_s',times(j,2));disp(row);
 assert(delta<1e-8 && row.force_error<1e-6 && row.matrix_error<1e-7);rows=[rows;row];
end
report=struct('passed',true,'cases',rows,'median_reference_s',median(times(:,1)),'median_fast_s',median(times(:,2)));
fid=fopen(fullfile(deploy,'results','fast_step_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
