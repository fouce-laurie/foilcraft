function K=v15_kernel_parameters(P)
% The ROS library compiles the default polar from auv_parameters.m.
% Custom polars must retain their fields so the fixed ABI rejects them.
persistent polar
if isempty(polar)
 standard=auv_parameters();polar=standard.main_wings.polar;
end
K=auv_rhs_numeric_parameters(P);
if isequaln(P.main_wings.polar,polar)
 K.main_parameters.main_wings=rmfield(K.main_parameters.main_wings,'polar');
 K.main_wings=rmfield(K.main_wings,'polar');
end
end
