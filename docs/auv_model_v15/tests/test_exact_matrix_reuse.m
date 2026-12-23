function report=test_exact_matrix_reuse()
% 与本轮修改前的独立源码逐值对照，覆盖缓存命中、失效、湿区和MATLAB/MEX切换。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
addpath(fullfile(root,'tests','reference'));P=auv_parameters();cases=0;
% The independent historical source implements the original clipped KT(J).
P.prop.empirical_enable=false;P.fixed_prop.empirical_enable=false;
for group=1:12
 Q=P;Q.model.exact_acceleration_enable=mod(group,2)==0;
 Q.added_mass.strip_count=[1 7 8 16 32 64 1 7 8 16 32 64];Q.added_mass.strip_count=Q.added_mass.strip_count(group);
 Q.env.rho=990+group*5;Q.geom.front.wing.chord=.18+group*.004;
 Q.added_mass.surface_smoothing=.01+.003*group;Q.added_mass.component_scale(6)=.6+.02*group;
 Q.main_wings.flap_chord_ratio(1)=.15+.005*group;Q.main_wings.lift_slope_scale(3)=.9+.01*group;
 Q.surface.foil_quadrature_subdivisions=1+mod(group,3);
 Q.prop.direct_thrust_enable=group==3;Q.prop.direct_thrust_N=7.2;
 Q.buoy.waterline_depth=.03*(group-6);Q=auv_parameters(Q);
 c=auv_command();c.fold_front_deg=mod(group,3)*27.5;c.fold_rear_deg=c.fold_front_deg;
 c.foil_incidence_deg=[1;-2;3;-1];c.side_wing_rotation_deg=[group/2;-group/3];
 c.main_flap_deg=[2;1;-2;-1];g=auv_geometry(c,Q);
 c.fixed_prop_rpm=1200;c.folding_prop_rpm=(-1)^group*900;
 c.rudder_deg=5;c.glide_rudder_deg=-4;c.glide_deploy=1;
 depths=[5,4,0,-5,-4,.01];
 for j=1:6
  x=auv_flood_initialize(zeros(12,1),Q);x(3)=Q.buoy.waterline_depth+depths(j);
  x(4:6)=[.17*j;(-1)^j*.21*j;.31*j];x(7:12)=[.8;.07;.03;.02;-.03;.01];
  x(13)=Q.flood.capacity_m3*mod(j,3)/2;x(14)=Q.flood.capacity_m3-x(13);
  [a,b,w]=auv_added_mass(x(1:6),g,Q);[ar,br,wr]=auv_added_mass_before_reuse(x(1:6),g,Q);
  assert(isequaln(a,ar) && isequaln(b,br) && isequaln(w,wr),'附加质量缓存改变原值。');
  water=auv_flood_mass_properties(x,Q,[],[],c);
  [m,d]=auv_rigid_body_matrix(g,Q,water);[mr,dr]=auv_rigid_body_before_reuse(g,Q,water);
  assert(isequaln(m,mr) && isequaln(d,dr),'水量变化不能使用陈旧惯量。');
  [m,d]=auv_rigid_body_matrix(g,Q);[mr,dr]=auv_rigid_body_before_reuse(g,Q);
  assert(isequaln(m,mr) && isequaln(d,dr));
  [f,d]=auv_force_main_wings(x,c,Q,j*.12);[fr,dr]=auv_main_wings_before_reuse(x,c,Q,j*.12);
  assert(isequaln(f,fr) && isequaln(d,dr),'主翼面元或诊断改变。');
  [f,d]=auv_force_side_wings(x,c,Q,j*.12);[fr,dr]=auv_side_wings_before_reuse(x,c,Q,j*.12);
  assert(isequaln(f,fr) && isequaln(d,dr),'侧翼积分点或权重改变。');cases=cases+1;
  [f,d]=auv_force_propellers(x,c,Q,j*.12);[fr,dr]=auv_force_propellers_before_reuse(x,c,Q,j*.12);
  dr.source=d.source; % Ignore the frozen reference's V13 release label.
  for prop_name={'folding','fixed'}
   d.(prop_name{1})=rmfield(d.(prop_name{1}),{'axial_inflow_m_s','KQ','advance_angle_rad','shaft_torque_Nm','shaft_power_W','model_code'});
  end
  assert(isequaln(f,fr) && isequaln(d,dr) && isequaln(f,auv_force_propellers(x,c,Q,j*.12)));
  [f,d]=auv_force_rudders(x,c,Q,j*.12);[fr,dr]=auv_force_rudders_before_reuse(x,c,Q,j*.12);
  assert(isequaln(f,fr) && isequaln(d,dr) && isequaln(f,auv_force_rudders(x,c,Q,j*.12)));
 end
 % 尺寸改变但安装构型不变：必须同时刷新全湿缓存和包围半径。
 R=Q;R.geom.front.wing.chord=10;R.geom.rear.wing.span=8;
 for depth=[5 4 0]
  eta=[0;0;depth+R.buoy.waterline_depth;0;1.4;0];
  [a,b,w]=auv_added_mass(eta,g,R);[ar,br,wr]=auv_added_mass_before_reuse(eta,g,R);
  assert(isequaln(a,ar) && isequaln(b,br) && isequaln(w,wr));
 end
end
% 同一安装几何下改变质量/惯量，及静止-运动-静止切换，不得命中陈旧结果。
c=auv_command();g=auv_geometry(c,P);
for k=1:6
 Q=P;
 if mod(k,2)==0,Q.transition.fold_rate_f=.1;Q.transition.fold_rate_r=.1;end
 Q.mass.hull=Q.mass.hull+k;Q.mass.inertia_body(1,1)=Q.mass.inertia_body(1,1)+k;
 Q.fixed_prop.mass_kg=Q.fixed_prop.mass_kg+k/10;
 [m,d]=auv_rigid_body_matrix(g,Q);[mr,dr]=auv_rigid_body_before_reuse(g,Q);
 assert(isequaln(m,mr) && isequaln(d,dr));
 eta=[0;0;4;.2*k;.1*k;0];
 [a,b,w]=auv_added_mass(eta,g,Q);[ar,br,wr]=auv_added_mass_before_reuse(eta,g,Q);
 assert(isequaln(a,ar) && isequaln(b,br) && isequaln(w,wr));
end
for k=1:12
 Q=P;Q.transition.fold_trajectory_time=.13*k;Q.transition.fold_rate_f=.01*k;
 Q.transition.fold_rate_r=-.02*k;Q.transition.fold_accel_f=.003*k;Q.transition.fold_accel_r=-.002*k;
 assert(isequaln(auv_prepare_step_parameters(Q),auv_parameters(Q)));
end
Q.transition.fold_rate_f=NaN;failed=false;try,auv_prepare_step_parameters(Q);catch,failed=true;end;assert(failed);
report=struct('passed',true,'exact_cases',cases,'parameter_motion_cases',12,'includes_matlab_and_mex',true);
save(fullfile(root,'output','performance','matrix_reuse_equivalence.mat'),'report');disp(report);
end
