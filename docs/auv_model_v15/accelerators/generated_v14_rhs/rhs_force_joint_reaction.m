function [tau,Mdot,h]=rhs_force_joint_reaction(nu,cmd,P,incidence)
% 代表的力：机构收放运动产生的惯性反作用等效力与力矩。
% 包含内容：刚体质量矩阵变化、机构相对动量变化及其输运所对应的等效广义力。
% 调用状态：由基本矩阵装配调用一次，属于惯性耦合项；不作为驱动电机输出力矩，也不重复登记为外载荷。
% 所需参数：P.mass.* 质量/重心/惯量、P.geom.* 几何、P.midwing.*、P.fixed_prop.*、P.piston.*。
% 所需参数：P.transition.fold_accel_f/r [rad/s^2]、fold_rate_f/r [rad/s]；P.fold.delta_min/max [rad]。
% 所需参数：输入nu [m/s;rad/s]、cmd收放角[rad]/速率、incidence四翼角[rad]；由基本矩阵调用一次。
% Spatial momentum at O: p=MRB(q)*nu+h(q,qdot).
% Its inertial derivative in body coordinates is p_dot+ad_nu^*p.
% The fixed-configuration CRB already supplies ad_nu^*(MRB*nu).
tau=zeros(6,1);Mdot=zeros(6);h=zeros(6,1);
q=[cmd.fold_f;cmd.fold_r];v=[cmd.fold_rate_f;cmd.fold_rate_r];
a=[P.transition.fold_accel_f;P.transition.fold_accel_r];
for k=1:2
    if (q(k)<=P.fold.delta_min && a(k)<0) || (q(k)>=P.fold.delta_max && a(k)>0),a(k)=0;end
end
if norm(v)==0 && norm(a)==0,return;end
dt=1e-5;
g=geometry_state(q(1),q(2),v(1),v(2),P);
h=relative_joint_momentum(g,v,P);
qp=q+dt*v+.5*dt^2*a;qm=q-dt*v+.5*dt^2*a;
vp=v+dt*a;vm=v-dt*a;
gp=geometry_state(qp(1),qp(2),vp(1),vp(2),P);
gm=geometry_state(qm(1),qm(2),vm(1),vm(2),P);
Mp=rhs_rigid_body_matrix(gp,P);Mm=rhs_rigid_body_matrix(gm,P);
Mdot=(Mp-Mm)/(2*dt);
hdot=(relative_joint_momentum(gp,vp,P)-relative_joint_momentum(gm,vm,P))/(2*dt);
transport=[cross(nu(4:6),h(1:3));cross(nu(1:3),h(1:3))+cross(nu(4:6),h(4:6))];
tau=-Mdot*nu-hdot-transport;
end

function h=relative_joint_momentum(g,v,P)
r=[g.r_fa,g.r_fw,g.r_ra,g.r_rw,g.r_prop,g.r_fixed_prop];
d=[g.rdot_fa,.5*(g.rdot_fwl+g.rdot_fwr),g.rdot_ra,...
    .5*(g.rdot_rwl+g.rdot_rwr),g.rdot_prop,g.rdot_fixed_prop];
m=[P.mass.front_arm;P.mass.front_wing;P.mass.rear_arm;P.mass.rear_wing;P.mass.prop;P.fixed_prop.mass_kg];
axes=[0 0 0 0 0 0;-v(1) -v(1)*double(P.geom.front.wing.chord_follows_arm) ...
    v(2) v(2)*double(P.geom.rear.wing.chord_follows_arm) 0 0;0 0 0 0 0 0];
I=zeros(3,3,6);
I(:,:,1)=g.R_f_arm*P.mass.inertia_front_arm*g.R_f_arm';
I(:,:,2)=.5*(g.R_wfl*P.mass.inertia_front_wing*g.R_wfl'+g.R_wfr*P.mass.inertia_front_wing*g.R_wfr');
I(:,:,3)=g.R_r_arm*P.mass.inertia_rear_arm*g.R_r_arm';
I(:,:,4)=.5*(g.R_wrl*P.mass.inertia_rear_wing*g.R_wrl'+g.R_wrr*P.mass.inertia_rear_wing*g.R_wrr');
I(:,:,5)=P.mass.inertia_prop;
I(:,:,6)=g.R_fixed_prop*P.fixed_prop.inertia_b*g.R_fixed_prop';
h=zeros(6,1);
for k=1:6
    p=m(k)*d(:,k);h=h+[p;cross(r(:,k),p)+I(:,:,k)*axes(:,k)];
end
end


function g=geometry_state(df,dr,vf,vr,P)
c=struct('fold_front_deg',0,'fold_rear_deg',0,'foil_incidence_deg',zeros(4,1),'side_wing_rotation_deg',zeros(2,1));c.fold_front_deg=rad2deg(df);c.fold_rear_deg=rad2deg(dr);
P.transition.fold_rate_f=vf;P.transition.fold_rate_r=vr;g=auv_geometry_compiled(c,P);
end
function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
