function report=analyze_lateral_stability(state,command,P,time)
% Instantaneous open-loop phi/v/p/r Jacobian; no controller or symmetry clamp.
% Example: use a saved state/command/P to diagnose a specific GUI session.
if nargin<4,time=0;end
indices=[4 8 10 12];state=auv_flood_initialize(state,P);h=1e-6;
A=zeros(4);C_added=zeros(4);C_rigid=zeros(4);
[~,base]=auv_dynamics_rhs(state,command,P,time);
for k=1:4
 plus=state;minus=state;plus(indices(k))=plus(indices(k))+h;minus(indices(k))=minus(indices(k))-h;
 [fp,dp]=auv_dynamics_rhs(plus,command,P,time);[fm,dm]=auv_dynamics_rhs(minus,command,P,time);
 A(:,k)=(fp(indices)-fm(indices))/(2*h);
 ap=dp.matrices.M\(-dp.matrices.CA*dp.matrices.nu_r);
 am=dm.matrices.M\(-dm.matrices.CA*dm.matrices.nu_r);
 C_added(2:4,k)=(ap([2 4 6])-am([2 4 6]))/(2*h);
 ap=dp.matrices.M\(-dp.matrices.CRB*plus(7:12));
 am=dm.matrices.M\(-dm.matrices.CRB*minus(7:12));
 C_rigid(2:4,k)=(ap([2 4 6])-am([2 4 6]))/(2*h);
end
r=base.force_detail.terms.rudders.detail;
report=struct('state',state,'linearized_states',{{'phi_rad','v_m_s','p_rad_s','r_rad_s'}},...
 'jacobian',A,'eigenvalues_per_s',eig(A),'added_coriolis_jacobian',C_added,...
 'rigid_coriolis_jacobian',C_rigid,'vertical_rudder_immersion',r.vertical.immersion,...
 'glide_rudder_immersion',r.glide.immersion,'glide_allowed',r.glide_allowed);
disp(report);
end
