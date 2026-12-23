function report=test_equivalent_execution()
% 缓存失效、单/双输出受力及RHS等价，防止加速改变运动/边界。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();rng(29);
for k=1:8
 Q=P;Q.transition.fold_trajectory_time=.13*k;
 switch k
  case 2,Q.env.rho=998;
  case 3,Q.mass.hull=Q.mass.hull+1;
  case 4,Q.geom.front.wing.chord=.21;
  case 5,Q.buoy.waterline_depth=.05;
  case 6,Q.main_wings.CD0=Q.main_wings.CD0*1.2;
  case 7,Q.dynamics.force_terms=Q.dynamics.force_terms(1:4);
 end
 expected=auv_parameters(Q);actual=auv_prepare_step_parameters(Q);assert(isequaln(actual,expected));
 Q.transition.fold_trajectory_time=Q.transition.fold_trajectory_time+.02;
 assert(isequaln(auv_prepare_step_parameters(Q),auv_parameters(Q)));
end
for k=1:24
 Q=P;Q.flood.preserve_dry_cg=mod(k,2)==0;
 c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=c.fold_front_deg;
 c.foil_incidence_deg=6*(rand(4,1)-.5);c.side_wing_rotation_deg=8*(rand(2,1)-.5);
 c.fixed_prop_rpm=1200;c.folding_prop_rpm=900;c.pump_front=.4;c.pump_rear=.7;
 if mod(k,4)==0,Q.transition.fold_rate_f=.1;Q.transition.fold_rate_r=.1;end
 x=auv_flood_initialize(zeros(12,1),Q);x(3)=3*(mod(k,3)-1);
 x(4:6)=[.3;.3;2].*(rand(3,1)-.5);x(7:12)=[.6;.05;.1;.03;.04;.02].*randn(6,1);
 x(13)=Q.flood.capacity_m3*mod(k,3)/2;x(14)=Q.flood.capacity_m3-x(13);
 for j=1:numel(Q.dynamics.force_terms)
  h=Q.dynamics.force_terms(j).model;single=h(x,c,Q,k*.1);[dual,~]=h(x,c,Q,k*.1);assert(isequaln(single,dual));
 end
 one=auv_dynamics_rhs(x,c,Q,k*.1);[two,~]=auv_dynamics_rhs(x,c,Q,k*.1);assert(isequaln(one,two));
end
% 非法受力登记不能污染上一次已验证登记的字段名。
Q=P;Q.dynamics.force_terms(1).name='bad name';failed=false;
try,auv_force_moment(x,c,Q,0);catch ex,failed=strcmp(ex.identifier,'V14:ForceName');end
assert(failed);[~,d]=auv_force_moment(x,c,P,0);assert(isfield(d.terms,'buoyancy'));
report=struct('passed',true,'parameter_cases',8,'force_and_rhs_cases',24);disp(report);
end
