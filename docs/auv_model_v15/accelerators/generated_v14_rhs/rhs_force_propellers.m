function [tau,detail]=rhs_force_propellers(state,command,P,time)
% 代表的力：上下双尾推的轴向推力、旋转反扭矩、安装点力矩及推进舱水阻。
% 包含内容：两台尾推随同一后折叠机构移动，共用转速/直接推力与Minsaas损失逻辑。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% P.prop / P.fixed_prop configure RPM, mounting, housing and hull torque reaction.
% 所需参数：P.geom.prop.diameter/length/housing_diameter [m]；P.fixed_prop对应尺寸、offset_from_folding_b [m]。
% 所需参数：P.prop_loss.coefficient/depth_coefficient/exponent/zero_depth_ratio/full_depth_ratio/torque_exponent [-]。
% 所需参数：P.transition.prop_immersion_enable、motor_drag_enable、motor_CD、motor_CD_cross、motor_area [m^2]。
% 所需参数：P.fixed_prop.drag_enable、CD_axial/CD_cross；P.env.rho [kg/m^3]、current_n [m/s]。
% 所需参数：P.geom.*、P.transition.fold_rate_f/r [rad/s]、P.fold.*；P.surface.enable、P.wave.*、P.buoy.waterline_depth [m]。
% 输入：state位姿/速度；folding_prop_rpm为下尾推、fixed_prop_rpm为上尾推[rpm]，保留兼容字段名。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
% Minsaas损失由实际位置/姿态/当地水面决定，不按整艇mode标签启停，不再乘旧舱体浸没倍率。

a=rhs_context(state,command,P);g=a.geometry;nu=a.nu;nr=a.nu_r;
names={'folding','fixed'};tau=zeros(6,1);detail=struct('source','V14_dual_moving_Minsaas');
for j=coder.unroll(1:2)
 Q=P;gg=g;
 if j==1
  pod=struct('diameter',P.geom.prop.diameter,'length',P.geom.prop.length,'housing_diameter',P.geom.prop.housing_diameter);rpm=command.folding_prop_rpm;
 else
  pod=struct('diameter',P.fixed_prop.diameter,'length',P.fixed_prop.length,'housing_diameter',P.fixed_prop.housing_diameter);Q.prop=P.fixed_prop;Q.geom.prop.diameter=P.fixed_prop.diameter;
  gg.r_prop=g.r_fixed_prop;gg.rdot_prop=g.rdot_fixed_prop;gg.R_prop=g.R_fixed_prop;rpm=command.fixed_prop_rpm;
 end
 axis=normalize3(gg.R_prop*Q.prop.axis_b);
 position_n=state(1:3)+a.R*gg.r_prop;
 loss=rhs_propeller_submergence(position_n,a.R*axis,pod.diameter,P,time);
 % 舱体湿比例只用于舱体阻力；桨力单独使用Minsaas桨轴浸深比。
 Q.buoy.waterline_depth=loss.surface_z_n;
 wet=rhs_component_immersion(state,gg.r_prop,gg.R_prop,[pod.length;pod.housing_diameter;pod.housing_diameter],Q);
 cmd=struct('rpm',min(max(rpm,Q.prop.rpm_min),Q.prop.rpm_max));
 % Only housing drag uses the local relative water velocity.
 local_velocity=nr(1:3)+cross(nu(4:6),gg.r_prop)+gg.rdot_prop;
 [thrust,aux]=propeller_wrench(state(7),axis,gg,cmd,Q,loss);
 drag=zeros(6,1);
 if j==1 && P.transition.motor_drag_enable
  drag=pod_drag(P.env.rho,P.transition.motor_CD,P.transition.motor_CD_cross,...
      P.transition.motor_area,pod,axis,wet,local_velocity,gg);
 elseif j==2 && P.fixed_prop.drag_enable
  drag=pod_drag(P.env.rho,P.fixed_prop.CD_axial,P.fixed_prop.CD_cross,...
      pi*(pod.housing_diameter/2)^2,pod,axis,wet,local_velocity,gg);
 end
 part=thrust+drag;tau=tau+part;
 if nargout<2,continue;end
 d=loss;d.rpm=cmd.rpm;d.position_b=gg.r_prop;d.position_n=position_n;d.axis_b=axis;
 d.relative_velocity_b=local_velocity;
 d.immersion=wet;d.thrust_N=aux(1);d.torque_Nm=aux(2);d.advance_ratio=aux(3);d.KT=aux(4);
 d.unreduced_thrust_N=aux(5);d.unreduced_torque_Nm=aux(6);
 d.axial_inflow_m_s=aux(7);d.KQ=aux(8);d.advance_angle_rad=aux(9);
 d.shaft_torque_Nm=aux(10);d.shaft_power_W=aux(11);
 d.model_code=aux(12); % 0 off, 4 direct thrust, 5 quadratic KT/KQ.
 d.thrust_wrench_b=thrust;d.drag_wrench_b=drag;d.wrench_b=part;
 detail.(names{j})=d;
end
end
function [tau,aux]=propeller_wrench(u,axis,geom,cmd,P,loss)
% Fit K_T and K_Q against body-forward boat speed and signed rev/s.
n=cmd.rpm/60;
T0=0;shaft0=0;J=0;KT=0.326122;KQ=0.08549;model_code=0;
if P.prop.enable && P.prop.direct_thrust_enable
    validateattributes(P.prop.direct_thrust_N,{'numeric'},{'real','finite','scalar'});
    T0=double(P.prop.direct_thrust_N);J=NaN;KT=NaN;KQ=NaN;
    model_code=4;
elseif P.prop.enable && n~=0
    D=P.geom.prop.diameter;
    J=u/(n*D);
    KT=0.326122+(-0.199098-0.0108505*J)*J;
    KQ=0.08549+(-0.00446-0.01534*J)*J;
    % Retain the existing direction convention for a negative RPM command.
    T0=P.env.rho*D^4*KT*n*abs(n);
    shaft0=P.env.rho*D^5*KQ*n*abs(n);
    model_code=5;
end
T=loss.beta_T*T0;
shaft=loss.beta_Q*shaft0;
% Apply the mounted pair's torque cancellation only to the hull reaction.
Q0=shaft0;
if P.prop.counter_rotating_enable,Q0=P.prop.residual_torque_fraction*Q0;end
Q=loss.beta_Q*Q0;
F=T*axis;tau=[F;cross(geom.r_prop,F)-Q*axis];
aux=[T;Q;J;KT;T0;Q0;u;KQ;0;shaft;shaft*2*pi*n;model_code];
end
function tau=pod_drag(rho,CDa,CDc,area,pod,axis,imm,local,geom)
% 舱体阻力与推进损失分别计算；包含上/下尾推随机构移动的局部速度。
va=dot(local,axis)*axis;vc=local-va;
Aa=area*clip(imm,0,1);Ac=pod.length*pod.housing_diameter*clip(imm,0,1);
F=-.5*rho*(CDa*Aa*norm(va)*va+CDc*Ac*norm(vc)*vc);
tau=[F;cross(geom.r_prop,F)];
end
function y=clip(x,a,b),y=min(max(x,a),b);end
function y=normalize3(x),y=x/norm(x);end
