function verify_v15_kernel(repository)
% Full V15 reference equation path vs the native kernel used at RK4 stages.
deploy=fullfile(repository,'sim_ws/native/auv_model_v14/stonefish_v14');
source=fullfile(repository,'docs/auv_model_v15');addpath(source,fullfile(deploy,'compat'));
auv_v15_prepare_paths();
addpath(fileparts(mfilename('fullpath')),fullfile(deploy,'compat/v15'),'-begin');
P=auv_parameters();
K=v15_kernel_parameters(P);
assert(auv_rhs_kernel_compatible(K) && numel(auv_rhs_pack_parameters(K))==1821);
custom=P;custom.main_wings.polar.CL_coeff(1,1)+=.01;
assert(~auv_rhs_kernel_compatible(v15_kernel_parameters(custom)),...
       'A custom polar must fall back to the reference equations');
assert(P.geom.front.wing.chord==.14 && P.geom.rear.wing.chord==.20);
assert(all(P.flood.pumps.rated_flow_m3_s==.005) && all(P.flood.pumps.outlet_diameters_m==.025));
scenarios={
 'full_depth', [1 0 0 0 1 0 0], 0, 0, [0 0 0 0 0 0 1 1];
 'reentry_open', [0 0 0 5.5 .01 3200 3200], 50, 0, [0 0 0 0 0 0 1 1];
 'reentry_isolated', [0 0 0 5.5 .01 3200 3200], 50, 0, [0 0 0 0 0 0 1 1];
 'moving_fold', [.3 .05 .08 2 .75 2800 1800], 19, .3, [.01 .02 .003 .002 .01 .03 1 .9];
 'pumping_near_surface', [.12 -.1 -.07 2 .37 2300 2900], 9, .75, [-.025 .1 .004 .004 .1 .4 .7 .1];
 'foil', [-.68 .04 -.04 6.8 .02 5200 5400], 50, 0, [0 0 0 0 .8 .3 .02 .7];
 'foil_trim', [-.7262355 0 .0100561 5.5 0 3161 3161], 50, 0, zeros(1,8);
 'high_angle', [1 .1 -.08 .5 .8 900 1100], 50, 0, zeros(1,8);
 'inverted', [.03 2.2 .55 -1 .5 -3000 -1700], 47, .02, [.04 .05 .004 .001 .2 .04 .5 .99];
 'euler_equivalent', [.05 .2 2.1 1.7 .3 1800 0], 12, 1, [0 0 .001 .001 0 .05 1 .97];
};
for j=1:rows(scenarios)
 label=scenarios{j,1};v=scenarios{j,2};angle=scenarios{j,3};pump=scenarios{j,4};
 x=auv_flood_initialize([0;0;v(1:3)';0;v(4);.2;.1;.02;.03;.04],P);
 x(13:14)=P.flood.capacity_m3*[v(5);1-v(5)];
 x(15:22)=scenarios{j,5}';
 if strcmp(label,'high_angle'),x(9)=-1.8;end
 c=auv_command(struct('fold_front_deg',angle,'fold_rear_deg',angle,...
  'fixed_prop_rpm',v(6),'folding_prop_rpm',v(7),'rudder_deg',2,...
  'main_flap_deg',[1;-2;2;-1],'pump_front',pump,'pump_rear',pump));
 if strcmp(label,'reentry_open'),c.pump_front_enable=0;c.pump_rear_enable=0;end
 Q=P;Q.transition.fold_rate_f=.07*(angle>0 && angle<50);Q.transition.fold_accel_r=-.06*(angle>0 && angle<50);
 Q.env.current_n=[.1;-.08;.03];Q.test.external_wrench_b=[2;0;1;0;-.5;0];
 [reference,d]=auv_dynamics_rhs(x,c,Q,.35);
 if strcmp(label,'reentry_open'),assert(all(d.flood.lower_inlet_flows_m3_s>0));end
 if strcmp(label,'reentry_isolated'),assert(all(d.flood.lower_inlet_flows_m3_s==0));end
 [kernel,tau,M]=v15_native_mex(x,auv_rhs_pack_command(c,Q.transition),...
    auv_rhs_pack_parameters(v15_kernel_parameters(Q)),.35,auv_rhs_geometric_environment(x,Q));
 e=[norm(kernel-reference,inf),norm(tau-d.total_wrench_b,inf),max(abs(M(:)-d.matrices.M(:)))];
 fprintf('%s: RHS %.5g, wrench %.5g, mass matrix %.5g\n',label,e);
 packed=auv_rhs_pack_parameters(v15_kernel_parameters(Q));
 original=auv_integrate_rk4(x,.02,Q.model.maximum_rk4_step,@(z,t) stage_rhs(z,t,c,Q,packed));
 fast=v15_rk4(x,c,Q,.35,.02,packed);
 fprintf('RK4 %s: %.6g\n',label,norm(fast-original,inf));
 assert(norm(fast-original,inf)<1e-9);
 assert(all(e<[1e-7 1e-6 1e-6]),'Native V15 parity failed: %s',label);
end
verify_full_table(P);
end

function verify_full_table(P)
% Independent reference interpolation on the original published grid.
% Octave's HDF5 loader reads the dense MATLAB arrays directly. The selected
% points require the base grid only and the separate periodic mapping check.
raw=builtin('load','-hdf5',P.buoy.lookup_path,'lookup');T=raw.lookup;
points=[0 0 .02;5.15 -10.17 .03;-13.82 16.36 .07;34.7 41.2 .04;-43.6 -61.7 .02];
errors=zeros(size(points,1),1);
for j=1:size(points,1)
 pitch=points(j,1);roll=points(j,2);depth=points(j,3);
 if abs(pitch)<=20 && abs(roll)<=20
  h=depth+interpn(T.pitch_axis,T.roll_axis,T.contact_max_body,pitch,roll,'linear');
  V=interpn(T.pitch_axis,T.roll_axis,T.height_axis,T.volume_grid,pitch,roll,h,'linear');
  moment=zeros(3,1);
  for k=1:3
   moment(k)=interpn(T.pitch_axis,T.roll_axis,T.height_axis,T.moment_body_grid(:,:,:,k),pitch,roll,h,'linear');
  end
 else
  [V,moment]=auv_lookup_cubic_height(T,pitch,roll,depth);
 end
 pose=[0;0;depth;deg2rad(roll);deg2rad(pitch);0];
 actual=v15_native_mex(P.buoy.lookup_path,pose,0,P.buoy.lookup_boundary_blend_deg,false);
 errors(j)=norm([actual(1);actual(1)*actual(2:4)]-[V;moment],inf);
 alternate=pose;alternate(4)=pose(4)+pi;alternate(5)=pi-pose(5);alternate(6)=pi;
 equivalent=v15_native_mex(P.buoy.lookup_path,alternate,0,P.buoy.lookup_boundary_blend_deg,false);
 assert(norm(equivalent(1:5)-actual(1:5),inf)<1e-12);
end
fprintf('full-attitude table: volume/first moment maximum error %.5g\n',max(errors));
assert(max(errors)<1e-12);
end

function f=stage_rhs(z,t,c,Q,packed)
[actual,stage]=auv_fold_motion(c,Q,t);
f=v15_native_mex(z,auv_rhs_pack_command(actual,stage.transition),packed,.35+t,auv_rhs_geometric_environment(z,stage));
end
