function [tau,d]=rhs_buoyancy(~,~,P,~)
tau=P.evaluation.environment.buoyancy_tau;d=struct('immersion',P.evaluation.environment.immersion);
end
