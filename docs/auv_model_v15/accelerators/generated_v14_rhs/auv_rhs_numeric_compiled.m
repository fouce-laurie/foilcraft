function [f,tau,M]=auv_rhs_numeric_compiled(state,values,parameters,time,geometric)
P=auv_rhs_unpack_parameters(parameters);command=auv_rhs_unpack_command(values);
P.transition.fold_rate_f=values(24);P.transition.fold_rate_r=values(25);
P.transition.fold_accel_f=values(26);P.transition.fold_accel_r=values(27);
a=rhs_make_context(state,command,P);e=P.evaluation.environment;
e.geometric_wrench_b=geometric(1:6);e.immersion=geometric(7);
P.evaluation=struct('context',a,'environment',e);
w=rhs_flood_mass_properties(state,P,state(13),a.normal,command);
flow=rhs_flood_system(state,command,P,time,w);
Fw=(w.mass_kg*P.env.g)*a.normal;e.buoyancy_tau=e.geometric_wrench_b+[Fw;cross(w.center_b,Fw)];
e.water=struct('mass_kg',w.mass_kg,'center_b',w.center_b,'inertia_O',w.inertia_O);
e.momentum_wrench_b=flow.momentum_wrench_b;e.water_mass_matrix_rate=flow.water_mass_matrix_rate;
e.water_mass_configuration_rate=flow.water_mass_configuration_rate;
e.volume_rate_m3_s=flow.volume_rate_m3_s;e.air_content_rate_m3_s=flow.air_content_rate_m3_s;
P.evaluation.environment=e;tau=zeros(6,1);
tau=tau+e.buoyancy_tau;
tau=tau+rhs_force_gravity(state,command,P,time);
tau=tau+rhs_force_pistons(state,command,P,time);
tau=tau+rhs_force_propellers(state,command,P,time);
tau=tau+rhs_force_hull_damping(state,command,P,time);
tau=tau+auv_struts_compiled(state(1:12),P.main_parameters,a);
tau=tau+rhs_force_side_wings(state,command,P,time);
tau=tau+auv_main_force_compiled(state(1:12),command,P.main_parameters,time,a);
tau=tau+e.momentum_wrench_b;
tau=tau+rhs_force_rudders(state,command,P,time);
tau=tau+rhs_force_air_drag(state,command,P,time);
tau=tau+rhs_force_external(state,command,P,time);
tau=tau+zeros(6,1);
m=rhs_6dof_matrices(state,command,P,time);M=m.M;[~,flag]=chol(M);assert(flag==0);
added=-m.MA_dot*m.nu_r;transport=m.MA*[-cross(state(10:12),m.current_b);zeros(3,1)];
water=-e.water_mass_configuration_rate*state(7:12);inertia=m.tau_joint+added+transport+water;
right=tau+inertia-m.CRB*state(7:12)-m.CA*m.nu_r;mode_rate=zeros(2,1);
if P.flood.internal.enable,[nd,mode_rate]=rhs_cabin_coupled_solve(state,P,M,right,a.normal,flow.volume_rate_m3_s);else,nd=M\right;end
eta_dot=kinematics(state);f=[eta_dot;nd];
if P.flood.enable,f=[f;e.volume_rate_m3_s;e.air_content_rate_m3_s];end
if P.flood.internal.enable,f=[f;mode_rate;flow.pump_flow_rates_m3_s2];end
if P.flood.two_phase.enable,f=[f;flow.pump_two_phase_rate];end
end
function [eta_dot,R]=kinematics(state)
phi=state(4);theta=state(5);psi=state(6);
R=[cos(psi)*cos(theta),cos(psi)*sin(theta)*sin(phi)-sin(psi)*cos(phi),cos(psi)*sin(theta)*cos(phi)+sin(psi)*sin(phi);...
   sin(psi)*cos(theta),sin(psi)*sin(theta)*sin(phi)+cos(psi)*cos(phi),sin(psi)*sin(theta)*cos(phi)-cos(psi)*sin(phi);...
   -sin(theta),cos(theta)*sin(phi),cos(theta)*cos(phi)];
% Quaternion integration remains well defined at Euler singularities.
if abs(cos(theta))<1e-10,euler_rate=nan(3,1);
else
    E=[1 sin(phi)*tan(theta) cos(phi)*tan(theta);0 cos(phi) -sin(phi);0 sin(phi)/cos(theta) cos(phi)/cos(theta)];
    euler_rate=E*state(10:12);
end
eta_dot=[R*state(7:9);euler_rate];
end
