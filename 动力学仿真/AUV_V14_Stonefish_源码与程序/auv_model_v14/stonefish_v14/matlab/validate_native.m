function validate_native()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();cases={};
x=auv_flood_initialize(zeros(12,1),P);cases{end+1}=struct('x',x,'c',c,'P',P);
x(3)=4;x(7)=1.5;c.folding_prop_rpm=2000;c.fixed_prop_rpm=1500;c.main_flap_deg=[2;-1;-3;1];c.pump_front=1;c.pump_rear=.5;cases{end+1}=struct('x',x,'c',c,'P',P);
x(3)=.1;x(4:6)=[.1;-.12;.4];x(7:12)=[1;.03;-.04;.05;.06;-.07];x(13)=P.flood.capacity_m3*.5;x(14)=P.flood.capacity_m3*.5;c.fold_front_deg=30;c.fold_rear_deg=30;c.side_wing_rotation_deg=[2;-3];cases{end+1}=struct('x',x,'c',c,'P',P);
x(3)=2;c.fold_front_deg=55;c.fold_rear_deg=55;Q=P;Q.geom.main_wing_installation_deg=[2;3;-2;-3];Q.transition.fold_rate_f=.03;Q.transition.fold_rate_r=.03;Q=auv_parameters(Q);cases{end+1}=struct('x',x,'c',c,'P',Q);
fid=fopen(which('v14_native_rhs'),'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
report=struct('passed',true,'cases',[],'binary_sha256',hash('sha256',char(bytes')));
for j=1:numel(cases)
 s=cases{j};K=auv_rhs_numeric_parameters(s.P);packed=auv_rhs_pack_parameters(K);assert(numel(packed)==1728);
 values=auv_rhs_pack_command(s.c,s.P.transition);e=auv_rhs_geometric_environment(s.x,s.P);
 [f,d]=auv_dynamics_rhs(s.x,s.c,s.P,.1);
 [native,tau,M]=v14_native_rhs(s.x,values,packed,.1,e);
 diff=abs(native-f);diff(~isfinite(diff))=0;relative=max(diff./max(1,abs(f)));
 row=struct('index',j,'f_max_abs',max(diff),'f_max_relative',relative,...
  'tau_max_abs',max(abs(tau-d.total_wrench_b)),'M_max_abs',max(abs(M(:)-d.matrices.M(:))));
 disp(row);assert(relative<1e-9 && row.tau_max_abs<1e-7 && row.M_max_abs<1e-7);
 report.cases=[report.cases;row];
end
fid=fopen(fullfile(deploy,'results','native_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
