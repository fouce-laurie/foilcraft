function validate_original_native()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
report=struct('passed',true,'buoyancy','user_supplied_v8_table_with_original_stl_fallback','cases',[],'binary_sha256',binary_hash(which('v14_native_rhs')),'reference_sha256',binary_hash(which('v14_phase2_reference_rhs')));
for j=1:4
 Q=P;u=c;y=x;
 switch j
 case 1,y(3)=4;
 case 2,y(3)=4;y(7)=1.5;u.folding_prop_rpm=2000;u.fixed_prop_rpm=1500;u.main_flap_deg=[2;-1;-3;1];u.pump_front=1;u.pump_rear=.5;
 case 3,y(3)=.1;y(4:6)=[.1;-.12;.4];y(7:12)=[1;.03;-.04;.05;.06;-.07];y(13:14)=P.flood.capacity_m3*.5;u.fold_front_deg=30;u.fold_rear_deg=30;u.side_wing_rotation_deg=[2;-3];
 case 4,y(3)=2;u.fold_front_deg=50;u.fold_rear_deg=50;Q.transition.fold_rate_f=.03;Q.transition.fold_rate_r=.03;
 end
 Q=auv_parameters(Q);packed=auv_rhs_pack_parameters(auv_rhs_numeric_parameters(Q));values=auv_rhs_pack_command(u,Q.transition);e=auv_rhs_geometric_environment(y,Q);
 [f,d]=auv_dynamics_rhs(y,u,Q,.1);
 [native,tau,M]=v14_native_rhs(y,values,packed,.1,e);
 [strict,st,sm]=v14_phase2_reference_rhs(y,values,packed,.1,e);
 assert(all(isfinite(f)) && all(isfinite(native)));
 row=struct('index',j,'derivative_error',max(abs(native-f)),'wrench_error',max(abs(tau-d.total_wrench_b)),'matrix_error',max(abs(M(:)-d.matrices.M(:))),...
 'strict_bitwise_equal',isequal(typecast(native(:),'uint64'),typecast(strict(:),'uint64')) && isequal(typecast(tau(:),'uint64'),typecast(st(:),'uint64')) && isequal(typecast(M(:),'uint64'),typecast(sm(:),'uint64')));
 disp(row);assert(row.derivative_error<1e-8 && row.wrench_error<1e-7 && row.matrix_error<1e-7 && row.strict_bitwise_equal);
 report.cases=[report.cases;row];
end
fid=fopen(fullfile(deploy,'results/original_native_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end

function value=binary_hash(path)
fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);value=hash('sha256',char(bytes'));
end
