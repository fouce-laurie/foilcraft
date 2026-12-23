function [tau,detail]=auv_force_rudders_before_reuse(state,command,P,time) %#ok<INUSD>
% 代表的力：垂直尾舵与滑行小尾舵的侧向升力、阻力及力矩。
% 包含内容：两个舵面的局部来流升阻力，以及各自作用点相对固定原点O产生的力矩。
% 调用状态：两舵分别计算；垂直舵按自身湿比例经验折减，小尾舵主动操舵仅在同步展开、水面滑翔请求下使用。
% 策略不允许操舵时小尾舵指令回中；实际仍浸水的实体保留零偏角被动水动力，不做权重互补。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.rudder.*、P.glide_tail.*：enable、area [m^2]、chord/span [m]、CL_alpha [1/rad]、CD0、CY_max、induced_drag_factor、delta_limit [rad]、axis_b/chord0_b。
% 所需参数：P.rudder.position_b [m]；P.glide_tail.offset_rear_tip_local [m]；P.geom.rear.*。
% 所需参数：两舵wet_lift_exponent/wet_drag_exponent [-，待标定]；P.glide_tail.fold_tolerance_rad/sync_tolerance_rad [rad]、P.fold.delta_max [rad]。
% 所需参数：P.hydro.min_speed、glide_KL_min/glide_KD_surface、glide_KL_depth/glide_KD_depth。
% 所需参数：P.env.rho/current_n；P.surface.enable、P.buoy.waterline_depth；P.transition.fold_rate_f/r、P.fold.*。
% 输入：state位姿/速度；command.rudder_deg/glide_rudder_deg [deg]、glide_deploy [0,1]、收放角。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

a=auv_force_context(state,command,P);g=a.geometry;
delta=[min(max(deg2rad(command.rudder_deg),-P.rudder.delta_limit),P.rudder.delta_limit),...
 min(max(deg2rad(command.glide_rudder_deg),-P.glide_tail.delta_limit),P.glide_tail.delta_limit)];
q=deg2rad([command.fold_front_deg;command.fold_rear_deg]);
full=all(abs(q-P.fold.delta_max)<=P.glide_tail.fold_tolerance_rad);
synchronized=abs(q(1)-q(2))<=P.glide_tail.sync_tolerance_rad;
[~,body]=auv_force_buoyancy(state,command,P,time);
surface=body.immersion>0 && body.immersion<1;
allowed=command.glide_deploy>0 && full && synchronized && surface;
requested_delta=delta;if ~allowed,delta(2)=0;end
glide=P.glide_tail;glide.axis_b=g.R_r_arm*glide.axis_b;glide.chord0_b=g.R_r_arm*glide.chord0_b;
rglide=P.geom.rear.hinge_b+g.R_r_arm*([P.geom.rear.arm.L;0;0]+P.glide_tail.offset_rear_tip_local);
% 小尾舵相对速度通过后杆刚体转动计算，与V12几何一致。
dr=deg2rad(command.fold_rear_deg)+P.geom.rear.arm.zero_angle;
rate=min(max(P.transition.fold_rate_r,-P.transition.fold_rate_limit),P.transition.fold_rate_limit);
if (deg2rad(command.fold_rear_deg)<=P.fold.delta_min && rate<0) || (deg2rad(command.fold_rear_deg)>=P.fold.delta_max && rate>0),rate=0;end
dR=[-sin(dr) 0 cos(dr);0 0 0;-cos(dr) 0 -sin(dr)]*rate*diag([-1 1 -1]);
velocity=dR*([P.geom.rear.arm.L;0;0]+P.glide_tail.offset_rear_tip_local);
positions=[g.r_rudder,rglide];speeds=[zeros(3,1),velocity];ruds={P.rudder,glide};names={'vertical','glide'};
tau=zeros(6,1);detail=struct('source','independent_rudder_boundaries',...
    'glide_allowed',allowed,'fully_deployed',full,'synchronized',synchronized,'hull_surface',surface);
for j=1:2
 rud=ruds{j};r=positions(:,j);axis=normalize3(rud.axis_b);
 chord=normalize3(rud.chord0_b-dot(rud.chord0_b,axis)*axis);normal=normalize3(cross(axis,chord));
 chord=cos(delta(j))*chord+sin(delta(j))*normal;normal=normalize3(cross(axis,chord));
 span=rud.area/max(rud.chord,1e-6);if isfield(rud,'span'),span=rud.span;end
 wet=auv_component_immersion(state,r,[chord,normal,axis],[rud.chord;0;span],P);
 H=state(3)+a.normal'*r-P.buoy.waterline_depth;
 beta=[wet^rud.wet_lift_exponent,wet^rud.wet_drag_exponent];
 part=rudder_wrench(a.nu_r(1:3),a.nu(4:6),r,delta(j),rud,beta,P,H,speeds(:,j));
 half=.5*sum(abs(a.normal'*[chord,normal,axis]).*[rud.chord,0,span]);
 tau=tau+part;detail.(names{j})=struct('enabled',rud.enable,'delta_rad',delta(j),...
 'requested_delta_rad',requested_delta(j),'immersion',wet,'activation',double(j==1 || allowed),...
 'lift_weight',beta(1),'drag_weight',beta(2),'position_b',r,...
 'shallowest_depth_m',H-half,'deepest_depth_m',H+half,'wrench_b',part);
end
end
function tau=rudder_wrench(v_origin,omega,r_cp,delta,rud,imm,P,H,rdot_cp)
% RUDDER_WRENCH 计算垂直尾舵或水面小尾舵的侧向水动力。
% 先去掉沿舵轴的速度分量，再在舵弦向/法向平面内计算有效攻角。
% 舵面只使用垂直于转轴的有效来流，避免把沿转轴的速度错误地计入
% 侧向升力；最终仍按作用点位置生成完整六维广义力。
if nargin < 8, H=[]; end
if nargin < 9 || isempty(rdot_cp), rdot_cp=zeros(3,1); end
tau=zeros(6,1); if ~rud.enable || all(imm<=0), return; end
axis=normalize3(rud.axis_b); chord=normalize3(rud.chord0_b-dot(rud.chord0_b,axis)*axis); normal=normalize3(cross(axis,chord)); v=v_origin+cross(omega,r_cp)+rdot_cp; vp=v-dot(v,axis)*axis; V=norm(vp); if V<P.hydro.min_speed, return; end
alpha=wrap_half_pi(delta-atan2(dot(vp,normal),dot(vp,chord))); CY=clip(rud.CL_alpha*alpha,-rud.CY_max,rud.CY_max); q=.5*P.env.rho*V^2;
if ~P.surface.enable,H=[];end
if ~isempty(H)
    mu=max(H,0)/max(rud.chord,1e-6); KL=near_surface_factor(mu,P.hydro.glide_KL_min,P.hydro.glide_KL_depth); KD=near_surface_drag_factor(mu,P.hydro.glide_KD_surface,P.hydro.glide_KD_depth);
else
    KL=1; KD=1;
end
L=q*rud.area*imm(1)*CY*KL; D=q*rud.area*imm(2)*(rud.CD0+rud.induced_drag_factor*CY^2)*KD; edir=-vp/V; elift=normalize3(-cross(axis,edir)); F=D*edir+L*elift; tau=[F;cross(r_cp,F)];
end
function y=clip(x,a,b), y=min(max(x,a),b); end

function y=normalize3(x), n=norm(x); if n<1e-12, y=[1;0;0]; else, y=x/n; end, end

function y=smoothstep01(x)
% SMOOTHSTEP01 将任意标量平滑限制到 [0,1]，端点一阶导数为零。
x=clip(x,0,1);
y=x.^2.*(3-2*x);
end

function a=wrap_half_pi(a)
% WRAP_HALF_PI 将翼面相对来流的有效攻角折算到 [-pi/2,pi/2]。
% atan2(sin(a),abs(cos(a))) 保留攻角符号，并使前向/反向来流都使用
% 同一套升力系数曲线；真实流向仍单独用于升力和阻力方向计算。
a=atan2(sin(a),abs(cos(a)));
end

function y=near_surface_factor(mu,min_factor,depth_scale)
% NEAR_SURFACE_FACTOR 近自由面修正 KL/KD 的指数型暂定曲线。
% mu=H/c；mu 越小越接近自由面，升力保留 min_factor，阻力系数按
% 同一接口传入的 min_factor 使用倒数形式。最终应替换为 CFD/水池数据。
mu=max(mu,0); y=1-(1-min_factor)*exp(-mu/max(depth_scale,1e-6)); y=clip(y,min_factor,1);
end

function y=near_surface_drag_factor(mu,surface_factor,depth_scale)
% NEAR_SURFACE_DRAG_FACTOR 文档 3.2 的近自由面阻力修正 K_D(mu)。
% 自由面附近阻力通常增加；surface_factor 为 mu=0 时的暂定倍率。
mu=max(mu,0); y=1+(surface_factor-1)*exp(-mu/max(depth_scale,1e-6));
end
