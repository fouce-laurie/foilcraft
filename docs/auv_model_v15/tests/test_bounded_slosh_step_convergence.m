function report=test_bounded_slosh_step_convergence()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=1;
z=auv_flood_initialize(zeros(12,1),P);z(3)=P.model.initial_depth_m;coarse=z;fine=z;Q=P;F=P;F.model.maximum_rk4_step=.0025;
max_position=0;max_angle=0;max_water=0;max_coordinate=0;
for k=1:200
 [coarse,d]=auv_step(coarse,c,.1,Q,(k-1)*.1);Q.transition=d.transition_next;
 [fine,d]=auv_step(fine,c,.1,F,(k-1)*.1);F.transition=d.transition_next;
 max_position=max(max_position,norm(coarse(1:3)-fine(1:3),Inf));
 max_angle=max(max_angle,norm(coarse(4:6)-fine(4:6),Inf));
 max_water=max(max_water,abs(coarse(13)-fine(13)));
 max_coordinate=max(max_coordinate,abs(coarse(15)-fine(15)));
end
report=struct('duration_s',20,'max_position_difference_m',max_position,...
 'max_angle_difference_deg',rad2deg(max_angle),'max_water_difference_L',1000*max_water,'max_modal_coordinate_difference_m',max_coordinate);
disp(report);assert(max_position<.01 && rad2deg(max_angle)<.5 && 1000*max_water<1,...
 'V15:BoundedSloshConvergence','Halving the integrator step changed the drain trajectory excessively.');
report.passed=true;out=fullfile(root,'output','bounded_slosh_vent80');save(fullfile(out,'step_convergence.mat'),'report');
end
