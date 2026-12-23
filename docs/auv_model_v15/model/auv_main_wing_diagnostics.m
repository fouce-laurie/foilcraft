function [tau,detail]=auv_main_wing_diagnostics(state,command,P,time)
% Same registered wing model, with its complete diagnostic output compiled.
a=auv_force_context(state,command,P);K=P.execution.main_parameters;
[tau,detail]=auv_main_diagnostics_v14_mex(state(1:12),...
 struct('main_flap_deg',command.main_flap_deg(:)),K,time,a);
end
