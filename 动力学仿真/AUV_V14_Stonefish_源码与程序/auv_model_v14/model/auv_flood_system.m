function f=auv_flood_system(state,command,P,time)
% 同一灌排水机构的流量/边界/动量闭合，不依赖整艇mode标签。
% 参数：P.flood.*（总参数4.3节），P.env.rho/rho_air/g，P.wave.*，P.buoy.waterline_depth。
% 水下满舱无气：不可压缩补水Qtop=sum(Qpump)，不因开泵而凭空产生空腔。
% 上口露出后可补气；再次浸没时用等温困气+孔口进水/排水/冒泡的低阶近似。
% 泵采用暂定有效流量，尚无扬程曲线、汽蚀、两相阻塞和吸水管路模型。
% 仅上口自身动量暂忽略；两泵实际排水即计喷流，不乘顶部口空气接触比例。
% 通气气量连续推进，压力由当前气量和气相容积计算，不因露出而重置。
% 吸口含水只用准静态液面，不读取动态晃荡状态。
% 质量随水量更新；惯性导数保留固定水量下的水形及等效中心构型变化，不再单独保留M_V*Vdot*nu。
if isfield(P,'evaluation') && isfield(P.evaluation,'flood'),f=P.evaluation.flood;return;end
state=auv_flood_initialize(state,P);settings=P.flood;
persistent oldkey oldvalue
if isfield(P,'evaluation')
 % 本RHS中第一个调用后由evaluation.flood共享；该局部调用域无需跨状态大结构缓存。
 key={};
else
 Q=P;key={state,command,Q,time}; % 独立调用保留完整参数失效检查。
 if isequaln(key,oldkey),f=oldvalue;return;end
end
if isfield(P,'evaluation') && isfield(P.evaluation,'water'),w=P.evaluation.water;
else,w=auv_flood_mass_properties(state,P,[],[],command);end
f=struct('water',w,'volume_rate_m3_s',0,'air_content_rate_m3_s',0,'top_flow_m3_s',0,...
    'pump_flows_m3_s',zeros(2,1),'pump_wrenches_b',zeros(6,2),'top_wrench_b',zeros(6,1),...
    'momentum_wrench_b',zeros(6,1),'water_mass_matrix_rate',zeros(6),...
    'water_mass_configuration_rate',zeros(6),...
    'water_available',false,'pump_available',false(2,1),'pump_running',false(2,1),...
    'pump_enabled',logical([command.pump_front_enable;command.pump_rear_enable]),...
    'vent_air_fraction',0,'pump_jet_weight',0,'top_momentum_ignored',true,...
    'air_pressure_Pa',settings.atmosphere_pressure_Pa,'vent_wet_fraction',0,...
    'pickup_wet_fraction',zeros(2,1),'vent_depth_m',0,'status','disabled');
if ~settings.enable
 if ~isempty(key),oldkey=key;oldvalue=f;end
 return;
end
a=auv_force_context(state,command,P);normal=a.normal;V=w.volume_m3;capacity=settings.capacity_m3;
air_void=capacity-V;A=max(state(14),0);p0=settings.atmosphere_pressure_Pa;tol=settings.volume_tolerance_m3;
r=settings.vent.position_b;wave=auv_wave_environment(state(1:3)+a.R*r,time,P);
depth=state(3)+normal'*r-wave.surface_z_n;
projection=settings.vent.diameter_m*sqrt(max(0,1-(normal'*settings.vent.outward_normal_b)^2));
width=max(projection,settings.vent.boundary_width_m);
wet=min(max(.5+depth/width,0),1);air_access=1-wet;
inside_head=normal'*r-w.surface_level_b;
inside_wet=min(max(.5+inside_head/width,0),1);
area=pi*(settings.vent.diameter_m/2)^2;Cd=settings.vent.discharge_coefficient;
no_air=air_void<=tol && A<=tol;
% 露出前后均由同一气量求压；满舱无气相单独处理，避免除零。
if no_air,pair=p0;else,pair=p0*A/max(air_void,tol);end
pair=max(pair,0);p_external=p0+P.env.rho*P.env.g*max(depth,0);
pin=pair+P.env.rho*P.env.g*max(inside_head,0);
delta_p=p_external-pin;
if abs(delta_p)<settings.pressure_tolerance_Pa,delta_p=0;end
if delta_p>=0
    top=Cd*area*wet*sqrt(2*delta_p/P.env.rho);
else
    top=-Cd*area*inside_wet*sqrt(-2*delta_p/P.env.rho);
end
% 上口内部连通气相时，保留水入/气出逆向交换的经验闭合；否则单压差孔口会人为困住顶端空气。
exchange=settings.vent.counterflow_scale*Cd*area*wet*(1-inside_wet)*sqrt(2*P.env.g*max(-inside_head,0));
top=top+exchange;
controls=[command.pump_front;command.pump_rear];
enabled=logical([command.pump_front_enable;command.pump_rear_enable]);
Q=zeros(2,1);pickup_wet=zeros(2,1);
for j=1:2
    h=normal'*settings.pumps.pickup_positions_b(:,j)-w.surface_level_b;
    pickup_wet(j)=min(max(.5+h/settings.pumps.pickup_diameters_m(j),0),1);
    Q(j)=double(enabled(j))*controls(j)*settings.pumps.rated_flow_m3_s(j)*pickup_wet(j);
end
if V<=tol,Q(:)=0;end
guard=settings.flow_guard_s;
% 上口完全浸没且满水时，泵抽多少水就补多少；压力亏损由泵/开口承担。
% 有效流量已假定泵能克服所需压头；实际泵选型必须以扬程曲线校核。
if no_air && wet>=1
    top=sum(Q);v_rate=0;air_rate=0;
    pair=p_external-P.env.rho/2*(top/max(Cd*area,eps))^2;
    status='flooded_circulation';
else
    % 用户边界：上口全浸时只能补水/循环，不能靠泵净排空；部分露出时净排水最多为空气接触比例*泵流量。
    % 这是小阶边界闭合，不表示已辨识泵扬程或两相交换压损。
    if wet>0,top=max(top,wet*sum(Q));end
    top=min(top,sum(Q)+(capacity-V)/guard);
    total_out=sum(Q)+max(-top,0);available=V/guard+max(top,0);
    if total_out>available
        scale=available/total_out;Q=Q*scale;if top<0,top=top*scale;end
    end
    v_rate=top-sum(Q);
    if air_access>0
        % 连续低阶通气：有限排水补气+气量松弛，不瞬时重写A或压力。
        air_rate=-v_rate+air_access*(air_void-A)/settings.air_relaxation_s;
    else
        gas_dp=max(pair-p_external-settings.pressure_tolerance_Pa,0);
        gas_out=Cd*area*wet*(1-inside_wet)*sqrt(2*gas_dp/P.env.rho_air);
        air_rate=-min((gas_out+exchange)*pair/p0,A/guard);
    end
    air_rate=max(air_rate,-A/guard);
    if air_access>0,status='ventilated_drain_or_exchange';else,status='submerged_water_air_exchange';end
end
% 只保留双泵出口的相对水射流反作用；上口仅参与水量/气量，外载荷恒为0。
% 不按mode、外部排口湿度关泵；无水/吸口干燥只抑制实际Q，不重写启停指令。
top_wrench=zeros(6,1);
for j=1:2
    port=settings.pumps.outlet_positions_b(:,j);area_out=pi*(settings.pumps.outlet_diameters_m(j)/2)^2;
    c_out=settings.pumps.outlet_directions_b(:,j)*Q(j)/area_out;
    force=-P.env.rho*Q(j)*c_out;
    f.pump_wrenches_b(:,j)=[force;cross(port,force)];
end
% 水形随水量和艇体姿态变化的全导数；转动使艇体系重力方向变化。
dt=settings.mass_rate_fd_s;ndot=-cross(a.nu(4:6),normal);
cp=command;cm=command;
cp.fold_front_deg=cp.fold_front_deg+rad2deg(dt*a.fold_rates(1));
cp.fold_rear_deg=cp.fold_rear_deg+rad2deg(dt*a.fold_rates(2));
cm.fold_front_deg=cm.fold_front_deg-rad2deg(dt*a.fold_rates(1));
cm.fold_rear_deg=cm.fold_rear_deg-rad2deg(dt*a.fold_rates(2));
vp=V+dt*v_rate;vm=V-dt*v_rate;
% 满/空舱的水形惯量与重力方向无关；水量及等效中心均不变时，原差分严格为零。
constant_matrix=(V==0 || V==capacity) && v_rate==0 && ...
 (~w.preserve_dry_cg || all(a.fold_rates==0));
if constant_matrix
 Mdot=zeros(6);configuration_rate=zeros(6);
else
plus=auv_flood_mass_properties(state,P,min(max(vp,0),capacity),normal+dt*ndot,cp);
minus=auv_flood_mass_properties(state,P,min(max(vm,0),capacity),normal-dt*ndot,cm);
if vm<0 || vm>capacity,Mdot=(plus.M-w.M)/dt;
elseif vp<0 || vp>capacity,Mdot=(w.M-minus.M)/dt;
else,Mdot=(plus.M-minus.M)/(2*dt);end
% 完整导数仍供诊断；简化动力学使用固定V下姿态水形及收放等效中心变化的导数。
configuration_rate=zeros(6);
if norm(ndot)>0 || (w.preserve_dry_cg && any(a.fold_rates~=0))
    if v_rate==0
        % Same V, normals and commands as plus/minus above: reuse exact result.
        configuration_rate=Mdot;
    else
        shape_plus=auv_flood_mass_properties(state,P,V,normal+dt*ndot,cp);
        shape_minus=auv_flood_mass_properties(state,P,V,normal-dt*ndot,cm);
        configuration_rate=(shape_plus.M-shape_minus.M)/(2*dt);
    end
end
end
f.volume_rate_m3_s=v_rate;f.air_content_rate_m3_s=air_rate;f.top_flow_m3_s=top;
f.pump_flows_m3_s=Q;f.top_wrench_b=top_wrench;f.momentum_wrench_b=sum(f.pump_wrenches_b,2)+top_wrench;
f.water_mass_matrix_rate=Mdot;f.water_mass_configuration_rate=configuration_rate;
f.air_pressure_Pa=pair;f.vent_wet_fraction=wet;
f.vent_air_fraction=air_access;f.pump_jet_weight=1;
f.pickup_wet_fraction=pickup_wet;f.vent_depth_m=depth;f.status=status;
f.water_available=V>tol;f.pump_available=(V>tol) & pickup_wet>0;
f.pump_running=Q>0;
if ~isempty(key),oldkey=key;oldvalue=f;end
end
