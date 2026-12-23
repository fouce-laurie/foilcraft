function validate_original_trajectory()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=2;
c.folding_prop_rpm=2000;c.fixed_prop_rpm=1500;c.pump_front=1;c.pump_rear=.5;
assert(P.buoy.lookup_enable && auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex'));
Q=P;Q.model.compiled_kernels_enable=false;native=x;reference=x;maxerr=0;
for k=1:10
 [native,nd]=auv_step(native,c,.02,P,(k-1)*.02);
 [reference,rd]=auv_step(reference,c,.02,Q,(k-1)*.02);
 assert(all(isfinite(native)) && all(isfinite(reference)));
 maxerr=max(maxerr,max(abs(native-reference)));
 c=nd.command;P.transition=nd.transition_next;Q.transition=rd.transition_next;
end
assert(maxerr<1e-8);
angles=[0,19.9,20.5,22,89];sources={};
for angle=angles
 eta=zeros(6,1);eta(3)=.1;eta(5)=deg2rad(angle);
 [V,cb,imm,meta]=auv_lookup_buoyancy(eta,P);
 assert(isfinite(V) && V>=0 && imm>=0 && imm<=1 && all(isfinite(cb)));
 sources{end+1}=meta.source;
end
report=struct('passed',true,'samples',10,'dt',.02,'max_state_error',maxerr,'compiled_rhs_active',true,'buoyancy_angles_degrees',angles,'buoyancy_sources',{sources});
fid=fopen(fullfile(deploy,'results/original_trajectory_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);disp(report);
end
