function result=auv_identify_cabin_residual(state,command,P,time,body_velocity_derivative)
% 按用户文档完整基线反求额外载荷：tau_extra=M0*nudot_CFD-R0。
% 输入为艇体系速度分量导数，非直接旋转后的惯性加速度；参考点统一为O。
% 必须先核验CFD/试验中其他载荷及流量与本基线一致，残差不自动等于纯晃荡。
validateattributes(body_velocity_derivative,{'numeric'},{'real','finite','numel',6});
Q=P;Q.cabin_retained.enable=false;offset=14+4*double(P.flood.internal.enable)+4*double(P.flood.two_phase.enable);state=state(1:min(offset,numel(state)));
[~,base]=auv_dynamics_rhs(state,command,Q,time);
assert(isfield(base.matrices,'M'),'V14:CabinIdentification','反求需要标准基本矩阵。');
M=base.matrices.M;
if Q.flood.internal.enable && isfield(base,'cabin_longitudinal')
 s=base.cabin_longitudinal;M=M-s.mass_kg*(s.coupling_axis*s.coupling_axis');
end
R=M*base.body_acceleration;
tau=M*body_velocity_derivative(:)-R;
result=struct('tau_extra_b',tau,'Dw_extra_b',-tau,'baseline_rhs_b',R,'baseline_M',M);
end
