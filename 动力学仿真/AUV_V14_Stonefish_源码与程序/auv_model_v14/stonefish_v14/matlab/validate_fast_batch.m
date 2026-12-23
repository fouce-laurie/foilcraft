function validate_fast_batch()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=4;c.folding_prop_rpm=2000;c.fixed_prop_rpm=1500;c.pump_front=1;c.pump_rear=.5;
report=struct('passed',true,'max_state_error',0,'max_curve_error',0,'reference_wall_s',0,'fast_wall_s',0);
for scenario=1:3
 if scenario==2,x(3)=.05;x(4:6)=[.12;-.1;.2];x(13:14)=P.flood.capacity_m3*.5;end
 if scenario==3,P.transition.fold_rate_f=.03;P.transition.fold_rate_r=.03;c.fold_front_deg=30;c.fold_rear_deg=30;end
 xr=x;cr=c;Pr=P;xf=x;cf=c;Pf=P;
 tic;for k=1:8,[xr,dr]=auv_step(xr,cr,.02,Pr,.02*(k-1));cr=dr.command;Pr.transition=dr.transition_next;states(:,k)=xr;loads(:,k)=dr.total_wrench_b+dr.inertial_wrench_b;external(:,k)=dr.total_wrench_b;acc(:,k)=dr.body_acceleration;water(k)=dr.flood.water.mass_kg;flows(:,k)=dr.flood.pump_flows_m3_s;end
 report.reference_wall_s=report.reference_wall_s+toc;
 tic;for k=1:8,[xf,df,s]=v14_fast_step(xf,cf,.02,Pf,.02*(k-1),k==8);cf=df.command;Pf.transition=df.transition_next;
 report.max_state_error=max(report.max_state_error,max(abs(xf-states(:,k))));curve=[s.model_wrench;s.wrench;s.acceleration;s.water_mass_kg;s.pump_flows_m3_s];ref=[loads(:,k);external(:,k);acc(:,k);water(k);flows(:,k)];report.max_curve_error=max(report.max_curve_error,max(abs(curve-ref)));
 end
 report.fast_wall_s=report.fast_wall_s+toc;
end
disp(report);assert(report.max_state_error<1e-8&&report.max_curve_error<1e-6);report.speedup=report.reference_wall_s/report.fast_wall_s;disp(report);
fid=fopen(fullfile(deploy,'results','fast_batch_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
