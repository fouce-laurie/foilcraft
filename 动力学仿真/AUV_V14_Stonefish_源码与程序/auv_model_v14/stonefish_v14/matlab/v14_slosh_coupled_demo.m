function [tau,zdot,row]=v14_slosh_coupled_demo(state,command,P,time,z,water) %#ok<INUSD>
% Source-owned, uncalibrated extension for the existing residual callback.
% The native integrator evaluates the same coupling without duplicate RHS work.
Q=v14_slosh_base_parameters(P);[~,base]=auv_dynamics_rhs(state(1:14),command,Q,time);
x=[state(1:14);z(:)];
[tau,zdot,row]=v14_slosh_couple(x,v14_slosh_config(P),water.center_b,base.matrices.M,base.body_acceleration);
end
