% Generated diagnostic assembly; reuse the same-state water observation.
function [tau,detail]=v14_retained_diagnostics(state,command,P,time,water) %#ok<INUSD>
% 代表的力：舱内滞留水的CFD剩余动态载荷；另保留独立外部附水原型接口。
% 包含内容：各区携水量衰减、合成质量属性及配套惯性耦合；舱内出水残水只引用原状态，不重复加重。
% 调用状态：舱内剩余载荷已登记，动态模型未标定前默认关闭；外部附水仍需独立状态及矩阵配套。
% 所需参数：P.cabin_retained.*，state(13)原水量及state(15:end)模型历史；仅补未包含的晃荡/内壁冲击。
% 必须将mass_matrix和rhs_correction_b同时接入方程；不能只登记本函数tau而漏掉携水惯性。
% 所需参数：P.retained_water.enable/names、capacity_m3/initial_volume_m3 [m³]、drain_time_s [s]。
% 所需参数：同上positions_b [m]、inflow/outflow_relative_velocity_b [m/s]、flow_guard_s [s]、volume_tolerance_m3 [m³]。
% 所需参数：P.env.rho [kg/m³]、g [m/s²]；P.flood.*用于读取已计入的舱水质量。
% 输入：state位姿/速度及原舱水状态；water由auv_retained_water_initialize创建并跨步保存。
% 输入：water.cabin_after_exit由未来边界显式给定，不能从mode字符串猜测，亦不改变原舱水。
% 输出：tau为物理外载[重力+动量通量]；detail含dV/dt、M、Mdot、相对动量及完整右侧修正。
% 点质量近似；区域内部自转惯量、膜内流动、表面张力和水桥等额外CFD剩余载荷尚未标定。
% 约定：世界NED、艇体系前右下，所有力矩关于固定原点O；力N、力矩N*m。
if nargin<5
 assert(~P.retained_water.enable,'V14:RetainedWaterState','启用滞留水时必须显式传入独立water状态。');
 water=auv_retained_water_initialize(P);
else
 water=auv_retained_water_initialize(P,water);
end
N=numel(P.retained_water.names);nu=state(7:12);nu=nu(:);v=nu(1:3);omega=nu(4:6);
phi=state(4);theta=state(5);normal=[-sin(theta);cos(theta)*sin(phi);cos(theta)*cos(phi)];
if isfield(P,'evaluation') && isfield(P.evaluation,'water'),cabin=P.evaluation.water;
else,cabin=auv_flood_mass_properties(state,P,[],[],command);end
detail=struct('enabled',logical(P.retained_water.enable),'names',{P.retained_water.names},...
    'volume_rate_m3_s',zeros(N,1),'inflow_m3_s',zeros(N,1),'outflow_m3_s',zeros(N,1),...
    'mass_kg',0,'center_b',nan(3,1),'inertia_O',zeros(3),'mass_matrix',zeros(6),...
    'mass_matrix_rate',zeros(6),'relative_momentum',zeros(6,1),'relative_momentum_rate',zeros(6,1),...
    'gravity_wrench_b',zeros(6,1),'momentum_wrench_b',zeros(6,1),'coriolis_wrench_b',zeros(6,1),...
    'inertia_wrench_b',zeros(6,1),'rhs_correction_b',zeros(6,1),'component_wrenches_b',zeros(6,N),...
    'cabin_after_exit',logical(water.cabin_after_exit),'cabin_retained_mass_kg',0,...
    'cabin_mass_already_counted_kg',cabin.mass_kg,'cabin_added_mass_kg',0,'boundary_applied',false);
if water.cabin_after_exit,detail.cabin_retained_mass_kg=cabin.mass_kg;end
[extra,~,cabin_detail]=v14_cabin_retained_diagnostics(state,command,P,time);
detail.cabin_dynamic=cabin_detail;detail.cabin_extra_wrench_b=extra;
tau=extra;if ~P.retained_water.enable,return;end
s=P.retained_water;V=water.volume_m3;
outflow=V./s.drain_time_s;
% 外部补水来源由后续边界给定；容量限制只保护数值，不自动产生水。
inflow=min(water.inflow_m3_s,outflow+(s.capacity_m3-V)/s.flow_guard_s);
rate=inflow-outflow;m=P.env.rho*V;mdot=P.env.rho*rate;
M=zeros(6);Mdot=zeros(6);h=zeros(6,1);hdot=zeros(6,1);
gravity=zeros(6,1);flux=zeros(6,1);inertia=zeros(3);
for i=1:N
 r=water.positions_b(:,i);rd=water.velocity_b(:,i);rdd=water.acceleration_b(:,i);
 G=(r'*r)*eye(3)-r*r';Gdot=2*dot(r,rd)*eye(3)-rd*r'-r*rd';
 S=skew3(m(i)*r);Sd=skew3(mdot(i)*r+m(i)*rd);
 M=M+[m(i)*eye(3),-S;S,m(i)*G];
 Mdot=Mdot+[mdot(i)*eye(3),-Sd;Sd,mdot(i)*G+m(i)*Gdot];
 inertia=inertia+m(i)*G;
 p=m(i)*rd;pdot=mdot(i)*rd+m(i)*rdd;
 h=h+[p;cross(r,p)];hdot=hdot+[pdot;cross(rd,p)+cross(r,pdot)];
 Fg=m(i)*P.env.g*normal;grav=[Fg;cross(r,Fg)];
 point_velocity=v+cross(omega,r)+rd;
 vi=point_velocity+water.inflow_relative_velocity_b(:,i);
 vo=point_velocity+water.outflow_relative_velocity_b(:,i);
 exchange=P.env.rho*(inflow(i)*[vi;cross(r,vi)]-outflow(i)*[vo;cross(r,vo)]);
 gravity=gravity+grav;flux=flux+exchange;detail.component_wrenches_b(:,i)=grav+exchange;
end
% 开系统空间动量方程：M*nudot+ad_nu^*(M*nu+h)+Mdot*nu+hdot=重力+动量通量。
momentum=M*nu;
coriolis=transport(nu,momentum);joint_transport=transport(nu,h);
coupling=-Mdot*nu-hdot-joint_transport;
tau=gravity+flux+extra;
detail.volume_rate_m3_s=rate;detail.inflow_m3_s=inflow;detail.outflow_m3_s=outflow;
detail.mass_kg=sum(m);if sum(m)>0,detail.center_b=water.positions_b*m/sum(m);end
detail.inertia_O=inertia;detail.mass_matrix=M;detail.mass_matrix_rate=Mdot;
detail.relative_momentum=h;detail.relative_momentum_rate=hdot;
detail.gravity_wrench_b=gravity;detail.momentum_wrench_b=flux;detail.coriolis_wrench_b=coriolis;
detail.inertia_wrench_b=coupling;detail.rhs_correction_b=tau+coupling-coriolis;
end
function out=transport(nu,p)
out=[cross(nu(4:6),p(1:3));cross(nu(1:3),p(1:3))+cross(nu(4:6),p(4:6))];
end
function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
