function varargout=auv_gui_monitor(action,varargin)
% V15监测显示；沿用V12分组、单位与完整右端载荷定义，不参与模型计算。
switch action
 case 'init',varargout{1}=initialize(varargin{:});
 case 'update',update(varargin{:});
 otherwise,error('V15:MonitorAction','未知监测操作。');
end
end
function ui=initialize(parent,header)
titles={'仿真时间 [s]','前向速度 u [m/s]','参考点深度 z [m]','双尾推总推力 [N]','主翼垂向承载比 [%]'};
for k=1:5
 p=uipanel(header,'BorderType','none','BackgroundColor',[1 1 1]);
 g=uigridlayout(p,[2 1],'RowHeight',{18,'1x'},'Padding',[8 2 8 2],'RowSpacing',0);
 uilabel(g,'Text',titles{k},'FontSize',11,'FontColor',[.38 .45 .52]);
 ui.summary(k)=uilabel(g,'Text','—','FontSize',21,'FontWeight','bold','Tag',sprintf('summary_%d',k));
end
g=uigridlayout(parent,[4 1],'RowHeight',{24,172,22,'1x'},'Padding',[6 4 6 4],'RowSpacing',4);
ui.phase=uilabel(g,'Text','六自由度模型总载荷（含惯性等效项）','FontWeight','bold');
ui.loads=table_control(g,{'自由度','力 / 力矩','单位','瞬时加速度','单位'},...
 {95,115,45,110,70},'monitor_six_dof');
ui.loads.Tooltip='与V12同口径：模型总载荷=各机构外载荷+惯性等效右端，尚未减去科氏项；力矩关于艇体原点O。加速度为艇体系分量导数，不是欧拉角二阶导数。';
uilabel(g,'Text','艇体系：X 前 / Y 右 / Z 下；K 横滚 / M 俯仰 / N 偏航','FontSize',11);
ui.tabs=uitabgroup(g,'Tag','monitor_tabs');
tab=uitab(ui.tabs,'Title','运动状态');grid=uigridlayout(tab,[1 2],'Padding',[3 3 3 3]);
ui.state=table_control(grid,{'状态量','数值','单位'},{103,80,40},'monitor_state');
ui.velocity=table_control(grid,{'速度量','数值','单位'},{108,80,45},'monitor_velocity');
ui.state.Tooltip='位置为NED惯性系；姿态为3-2-1欧拉角，显示单位°。';
ui.velocity.Tooltip='u/v/w为艇体系速度，p/q/r显示为°/s；模型内部仍采用rad/s。';
tab=uitab(ui.tabs,'Title','受力分解');grid=uigridlayout(tab,[2 1],'RowHeight',{'1x',24},'Padding',[3 3 3 3]);
ui.forces=table_control(grid,{'受力来源','Fx [N]','Fy [N]','Fz [N]','K [N·m]','M [N·m]','N [N·m]'},...
 {126,68,68,68,68,68,68},'monitor_force_breakdown');
ui.balance=uilabel(grid,'Text','方程残差：等待计算','FontSize',11,'Tag','equation_residual');
tab=uitab(ui.tabs,'Title','重心与浮力');grid=uigridlayout(tab,[3 2],...
 'RowHeight',{'1x',46,44},'Padding',[3 3 3 3],'RowSpacing',3,'ColumnSpacing',3);
ui.centers=table_control(grid,{'艇体系位置 [m]','X','Y','Z'},{120,50,50,50},'monitor_centers');
ui.buoyancy=table_control(grid,{'质量 / 浸没 / 静水','数值','单位'},{125,75,42},'monitor_buoyancy');
ui.buoyancy_summary=uilabel(grid,'Text','','WordWrap','on','FontSize',10,'Tag','buoyancy_summary');
ui.buoyancy_summary.Layout.Row=2;ui.buoyancy_summary.Layout.Column=[1 2];
ui.buoyancy_summary.Tooltip='STL与含活塞为几何向上力；有效浮力=STL浮力−舱水重量，不含活塞。水重量作用于等效水重心，默认取当前干艇重心；几何总浮心不代替有效载荷的力矩。';
ui.piston_summary=uilabel(grid,'Text','','WordWrap','on','FontSize',10,'Tag','piston_loads');
ui.piston_summary.Layout.Row=3;ui.piston_summary.Layout.Column=[1 2];
ui.piston_summary.Tooltip='出水体积比例达到50%时活塞力归零，行程保留。';
tab=uitab(ui.tabs,'Title','推进与水翼');grid=uigridlayout(tab,[4 1],...
 'RowHeight',{56,56,'1x',30},'Padding',[3 3 3 3],'RowSpacing',3);
ui.lower=uilabel(grid,'Text','','WordWrap','on','Tag','lower_propeller_summary');
ui.upper=uilabel(grid,'Text','','WordWrap','on','Tag','upper_propeller_summary');
ui.lower.Tooltip='轴功率为推进器机械功率（非电池功率）；反扭矩为对转抵消后的艇体净反扭矩。经验曲线未经实测标定。';
ui.upper.Tooltip=ui.lower.Tooltip;
ui.foils=table_control(grid,{'水翼','设定角 [°]','有效攻角 [°]','升力 [N]','阻力 [N]','浸没 [%]'},...
 {110,85,95,85,85,85},'monitor_foils');
ui.wing_summary=uilabel(grid,'Text','','WordWrap','on','FontSize',10);
tab=uitab(ui.tabs,'Title','构型与边界');grid=uigridlayout(tab,[1 1],'Padding',[3 3 3 3]);
ui.actuators=table_control(grid,{'构型 / 边界','数值','单位'},{250,150,80},'monitor_actuators');
tab=uitab(ui.tabs,'Title','舱水与双泵');grid=uigridlayout(tab,[2 1],...
 'RowHeight',{92,'1x'},'Padding',[3 3 3 3]);
ui.flood_summary=uilabel(grid,'Text','','WordWrap','on','FontSize',11,'Tag','flood_summary');
ui.water=table_control(grid,{'舱水 / 通气 / 双泵','数值','单位'},{250,150,80},'monitor_water');
end
function update(ui,x,c,P,d,t,visible_only)
if nargin<7,visible_only=false;end
selected=ui.tabs.SelectedTab.Title;show=@(title)~visible_only || strcmp(selected,title);
terms=d.force_detail.terms;M=d.matrices;
if isfield(d,'flood'),f=d.flood;else,f=auv_flood_system(x,c,P,t);end
if ~isfield(M,'M')
 [~,rigid]=auv_rigid_body_matrix(auv_geometry(c,P),P,f.water);
 mass=P.dynamics.mass_matrix;if isempty(mass),mass=nan(6);end
 M=struct('M',mass,'CRB',zeros(6),'CA',zeros(6),'nu_r',x(7:12),'rigid',rigid);
end
external=d.total_wrench_b;inertia=d.inertial_wrench_b;total=external+inertia;
acc=d.body_acceleration;cor=M.CRB*x(7:12)+M.CA*M.nu_r;rhs=total-cor;res=M.M*acc-rhs;
ui.loads.Data=[{'X 纵向';'Y 横向';'Z 垂向';'K 横滚';'M 俯仰';'N 偏航'},fmt(total,3),...
 [repmat({'N'},3,1);repmat({'N·m'},3,1)],fmt(acc,4),[repmat({'m/s²'},3,1);repmat({'rad/s²'},3,1)]];
ui.loads.UserData=struct('wrench',total,'acceleration',acc,'external_wrench',external,'inertial_wrench',inertia);
if show('运动状态')
ui.state.Data=[{'位置 X';'位置 Y';'深度 Z';'横滚角';'俯仰角';'偏航角'},...
 fmt([x(1:3);rad2deg(x(4:6))],4),[repmat({'m'},3,1);repmat({'°'},3,1)]];
ui.state.UserData=[x(1:3);rad2deg(x(4:6))];
ui.velocity.Data=[{'纵向速度 u';'横向速度 v';'垂向速度 w';'横滚角速度 p';'俯仰角速度 q';'偏航角速度 r'},...
 fmt([x(7:9);rad2deg(x(10:12))],4),[repmat({'m/s'},3,1);repmat({'°/s'},3,1)]];
ui.velocity.UserData=[x(7:9);rad2deg(x(10:12))];
end
required={'buoyancy','gravity','pistons','propellers','side_wings','main_wings','rudders'};
if ~all(isfield(terms,required))
 ui.phase.Text='自定义载荷：基础六自由度显示';
 vals=[t,x(7),x(3),NaN,NaN];for k=1:5,ui.summary(k).Text=number(vals(k),2);end
 return;
end
b=terms.buoyancy.detail;
if show('受力分解')
names={P.dynamics.force_terms.name}';labels={'有效浮力（含舱水重量）','干艇重力','前后活塞',...
 '上下双尾推','艇体水阻','四杆水阻','左右侧翼','四片主水翼','双泵喷流',...
 '垂直舵与小尾舵','空气阻力','外部输入/垂向扰动','舱内残水动态'};
known={'buoyancy','gravity','pistons','propellers','hull_damping','struts','side_wings',...
 'main_wings','internal_pump','rudders','air_drag','external','cabin_retained'};
W=zeros(numel(names),6);source=names;
for k=1:numel(names)
 W(k,:)=terms.(names{k}).wrench_b';idx=find(strcmp(known,names{k}),1);if ~isempty(idx),source{k}=labels{idx};end
end
if isfield(d,'inertia_terms'),I=d.inertia_terms;
else,I=struct('added_mass_rate',zeros(6,1),'current_transport',zeros(6,1),'joint',zeros(6,1),'water_mass_rate',zeros(6,1));end
parts=[I.added_mass_rate,I.current_transport,I.joint,I.water_mass_rate]';
source=[source;{'变附加质量项';'海流输运项';'折叠机构反作用';'舱水构型惯性项';...
 '外载荷小计';'模型总载荷';'科氏修正';'惯性右端';'方程左端 M·ν̇'}];
W=[W;parts;external';total';-cor';rhs';(M.M*acc)'];
ui.forces.Data=[source,fmt(W,3)];ui.forces.UserData=struct('names',{source},'wrenches',W,...
 'model_total',total,'residual',res);
ui.forces.Tooltip='机构外载荷与4项惯性等效项各计一次；模型总载荷=外载荷小计+惯性等效项。惯性右端=模型总载荷−科氏项；小计/总计行不是新增载荷。';
ui.balance.Text=sprintf('方程残差：力 %.2e N | 力矩 %.2e N·m',norm(res(1:3),Inf),norm(res(4:6),Inf));
end
R=auv_force_context(x,c,P);wings=terms.main_wings.detail.wings;
pump_up=-R.R(3,:)*f.momentum_wrench_b(1:3);
ui.phase.Text=sprintf('六自由度总载荷（含惯性项） | 双泵向上 %.1f N',pump_up);
if P.test.vertical_disturbance.enable && isfield(terms,'external') && isfield(terms.external.detail,'vertical_force_n_N')
 ui.phase.Text=[ui.phase.Text,sprintf(' | 垂向扰动 %+.2f N',terms.external.detail.vertical_force_n_N)];
end
ui.phase.Tooltip='垂向扰动为惯性系竖直力，正值向下；受力分解中的“外部输入/垂向扰动”按艇体系显示。双泵向上为喷流合力在惯性系向上的投影；详细艇体系力和各泵运行状态见“舱水与双泵”。满舱水下循环时水量可以不变而推力不为零。';
wn={'front_port','front_starboard','rear_port','rear_starboard'};foil=zeros(6,5);wingF=zeros(3,1);
for k=1:4
 w=wings.(wn{k});foil(k,:)=[P.geom.main_wing_installation_deg(k),rad2deg(w.alpha_rad),w.lift_N,w.drag_N,100*w.wet_fraction];
 wingF=wingF+w.force_b;
end
side=terms.side_wings.detail;sn={'port','starboard'};
for k=1:2
 w=side.(sn{k});base=P.midwing.(['fixed_incidence_' sn{k}]);
 foil(k+4,:)=[rad2deg(base)+w.rotation_applied_deg,rad2deg(w.alpha_rad),w.lift_N,w.drag_N,100*w.wet_fraction];
end
vertical=-R.R(3,:)*wingF;support=100*vertical/(M.rigid.mass_total*P.env.g);
prop=terms.propellers.detail;values=[t,x(7),x(3),prop.fixed.thrust_N+prop.folding.thrust_N,support];
for k=1:5,ui.summary(k).Text=number(values(k),2);ui.summary(k).UserData=values(k);end
ui.summary(3).Tooltip=sprintf('NED Z向下；相对水面高度%.3f m。',P.buoy.waterline_depth-x(3));
ui.summary(5).Tooltip='主翼合力在惯性系向上的投影 / 当前整艇总重量（含舱水），与V12使用整艇重力作分母的口径一致。';
if show('推进与水翼')
ui.foils.Data=[{'前左';'前右';'后左';'后右';'左舷侧翼 Y−';'右舷侧翼 Y+'},fmt(foil,3)];ui.foils.UserData=foil;
ui.foils.Tooltip='主翼设定角为整翼安装角，不是襟翼角；有效攻角为湿区积分诊断。模型为零水动力时攻角可为0；此时不代表存在升力。';
ui.wing_summary.Text=sprintf('四翼局部升力 %.2f N | 主翼竖直向上合力 %.2f N',sum(foil(1:4,3)),vertical);
for k=1:2
 if k==1,w=prop.folding;label='下尾推';handle=ui.lower;else,w=prop.fixed;label='上尾推';handle=ui.upper;end
 if w.model_code==3,label=[label ' [L-model]'];end
 if w.model_code==5,label=[label ' [二次进速拟合]'];end
 handle.Text=sprintf('%s：%.0f rpm | 轴向来流 %.2f m/s | 推力 %.3f N | 反扭矩 %.3f N·m | 轴功率 %.1f W | 桨盘浸水 %.1f%% | 推力保留 %.1f%%',...
  label,w.rpm,w.axial_inflow_m_s,w.thrust_N,w.torque_Nm,w.shaft_power_W,100*w.disk_wet_fraction,100*w.beta_T);
end
end
if show('重心与浮力')
bu=d.force_detail.buoyancy;pi=terms.pistons.detail;
centers=[M.rigid.center_of_gravity_b,b.geometric_center_b,bu.center_of_total_buoyancy_b,...
 f.water.center_b,P.piston.front_position_b,P.piston.rear_position_b]';
ui.centers.Data=[{'整艇重心（含舱水）';'STL实际几何浮心';'含活塞几何总浮心';'舱水等效重心';'前活塞缸中心（暂定）';'后活塞缸中心（暂定）'},fmt(centers,4)];
ui.centers.UserData=centers;
v=[M.rigid.mass_total;M.rigid.dry_mass_kg;f.water.mass_kg;M.rigid.mass_total*P.env.g;...
 b.geometric_buoyancy_N;b.effective_buoyancy_N;bu.total_buoyancy_N;...
 100*[pi.front.stroke_m;pi.rear.stroke_m];pi.front.upward_force_N;pi.rear.upward_force_N;...
 1000*b.submerged_volume_m3;100*b.immersion;M.rigid.mass_total*P.env.g-bu.total_buoyancy_N];
ui.buoyancy.Data=[{'当前总质量';'干艇质量';'舱水质量';'当前总重量';'STL几何浮力';'有效浮力（不含活塞）';...
 '含活塞几何向上力';'前活塞行程';'后活塞行程';'前活塞向上力';'后活塞向上力';'实际浸水排水体积';'艇体浸没率';'静水净向下力 W−B（含活塞）'},...
 fmt(v,3),{'kg';'kg';'kg';'N';'N';'N';'N';'cm';'cm';'N';'N';'L';'%';'N'}];ui.buoyancy.UserData=v;
cb=bu.base_center_b;ct=bu.center_of_total_buoyancy_b;
ui.buoyancy_summary.Text=sprintf('STL/含活塞/有效浮力 %.2f / %.2f / %.2f N | 浸没 %.1f%% | 浮心 [%.3f %.3f %.3f] | 几何总浮心 [%.3f %.3f %.3f] m | 静水净向下 %.2f N',...
 bu.base_buoyancy_N,bu.total_buoyancy_N,bu.effective_base_buoyancy_N,100*bu.immersion,cb,ct,...
 M.rigid.mass_total*P.env.g-bu.total_buoyancy_N);
pw=terms.pistons.wrench_b;
ui.piston_summary.Text=sprintf('活塞向上力：前 %.2f / 后 %.2f N | F_b=[%.2f %.2f %.2f] N | M_O=[%.2f %.2f %.2f] N·m',...
 pi.front.upward_force_N,pi.rear.upward_force_N,pw);
end
if show('构型与边界')
rud=terms.rudders.detail;
v=[c.fold_front_deg;c.fold_rear_deg;c.rudder_deg;c.glide_rudder_deg;rad2deg(rud.glide.delta_rad);...
 rud.glide_allowed;100*rud.vertical.immersion;100*rud.glide.immersion;...
 100*prop.fixed.disk_wet_fraction;100*prop.folding.disk_wet_fraction;100*prop.fixed.beta_T;100*prop.folding.beta_T;...
 c.main_flap_deg(:);P.cabin_retained.enable;P.flood.preserve_dry_cg;...
 P.flood.enable && P.flood.internal.enable && P.flood.internal.slosh_enable;...
 P.flood.enable && P.flood.internal.enable && P.flood.internal.flow_enable];
ui.actuators.Data=[{'前折叠角';'后折叠角';'垂直尾舵指令';'小尾舵指令';'小尾舵实际偏角';'小尾舵操舵允许';...
 '垂直尾舵浸没率';'小尾舵浸没率';'上桨盘浸水率';'下桨盘浸水率';'上尾推推力保留';'下尾推推力保留';...
 '前左襟翼指令/均值';'前右襟翼指令/均值';'后左襟翼指令/均值';'后右襟翼指令/均值';'CFD剩余动态接口启用';'舱水不改变干艇重心';...
 '纵向舱水动态启用';'泵流量惯性启用'},...
 fmt(v,3),{'°';'°';'°';'°';'°';'0/1';'%';'%';'%';'%';'%';'%';'°';'°';'°';'°';'0/1';'0/1';'0/1';'0/1'}];
ui.actuators.UserData=v;
end
if show('舱水与双泵')
status=pump_status(f,c,P);
ui.flood_summary.Text=sprintf(['舱水 %.2f kg | 总重 %.2f kg | 上口浸水 %.0f%% | 前/后排水 %.1f / %.1f L/min | 吸口可用 %d/%d\n' ...
 '喷流反力：前 %.2f / 后 %.2f N | 合计惯性系向上 %.2f N | 上口离水高度 %+.1f cm\n前泵：%s | 后泵：%s'],...
 f.water.mass_kg,M.rigid.mass_total,100*f.vent_wet_fraction,60000*f.pump_flows_m3_s,f.pump_available,...
 norm(f.pump_wrenches_b(1:3,1)),norm(f.pump_wrenches_b(1:3,2)),pump_up,-100*f.vent_depth_m,status{1},status{2});
ui.flood_summary.Tooltip='额定有效流量和出口直径在总参数P.flood.pumps中设置，当前默认为待实测暂定值。满舱水下循环补水时，舱水净变化为0仍有出口喷流反力。';
air=max(P.flood.capacity_m3-f.water.volume_m3,0);
v=[1000*f.water.volume_m3;f.water.mass_kg;1000*air;f.air_pressure_Pa;100*f.vent_wet_fraction;...
 100*f.vent_air_fraction;60000*f.pump_flows_m3_s;double(f.pump_enabled);double(f.pump_available);...
 60000*f.volume_rate_m3_s;60000*f.top_flow_m3_s;...
 f.pump_wrenches_b(3,:)';pump_up;f.momentum_wrench_b(5);60000*P.flood.pumps.rated_flow_m3_s];
ui.water.Data=[{'舱水体积';'舱水质量';'舱内空气空间';'舱内气压';'顶部口浸水率';'顶部口空气接触率';...
 '前泵实际流量';'后泵实际流量';'前泵启停';'后泵启停';'前吸口有水';'后吸口有水';'舱水净变化率';'顶部口水流（入为正）';...
 '前泵艇体Z力（负向上）';'后泵艇体Z力（负向上）';'双泵惯性系向上合力';'双泵俯仰力矩';'前泵额定有效流量';'后泵额定有效流量'},...
 fmt(v,4),{'L';'kg';'L';'Pa';'%';'%';'L/min';'L/min';'0/1';'0/1';'0/1';'0/1';'L/min';'L/min';...
 'N';'N';'N';'N·m';'L/min';'L/min'};{'顶部口离水高度',sprintf('%+.4f',-f.vent_depth_m),'m'};...
 {'前泵状态',status{1},'';'后泵状态',status{2},''}];ui.water.UserData=v;
if P.flood.internal.enable && isfield(d,'cabin_longitudinal')
 s=d.cabin_longitudinal;
 extra=[s.displacement_m;s.relative_velocity_m_s;s.mass_kg;f.water.center_b;...
     s.reaction_wrench_b(1);s.reaction_wrench_b(5);60000*f.pump_flow_rates_m3_s2];
 labels={'舱水等效质量实际偏移';'舱水等效质量实际相对速度';'舱水纵向模态质量（原水量内）';...
     '水重心 X';'水重心 Y';'水重心 Z';'内部运动耦合X力';'内部运动耦合俯仰力矩';'前泵流量变化率';'后泵流量变化率'};
 units={'m';'m/s';'kg';'m';'m';'m';'N';'N·m';'L/min/s';'L/min/s'};
 ui.water.Data=[ui.water.Data;labels,fmt(extra,4),units];ui.water.UserData=[v;extra];
end
if P.flood.two_phase.enable
 extra=[100*f.pump_air_fraction;100*f.pump_gas_memory;100*f.pump_priming;...
  f.pump_head_multiplier;60000*f.pump_air_flows_m3_s;sum(f.pump_gas_wrenches_b(3,:))];
 labels={'前泵入口含气率';'后泵入口含气率';'前泵吸气影响记忆';'后泵吸气影响记忆';...
  '前泵引水程度';'后泵引水程度';'前泵有效压升倍率';'后泵有效压升倍率';...
  '前泵排气流量（出口压强）';'后泵排气流量（出口压强）';'气相喷流艇体Z力'};
 units={'%';'%';'%';'%';'%';'%';'-';'-';'L/min';'L/min';'N'};
 ui.water.Data=[ui.water.Data;labels,fmt(extra,4),units];
 ui.water.UserData=[ui.water.UserData;extra];
end
end
end
function status=pump_status(f,c,P)
status=cell(2,1);request=[c.pump_front;c.pump_rear];
for k=1:2
 if ~P.flood.enable,status{k}='灌排水模型关闭';
 elseif ~f.pump_enabled(k) && f.pump_running(k),status{k}='关闭后惯性余流';
 elseif ~f.pump_enabled(k),status{k}='开关关闭';
 elseif request(k)==0 && f.pump_running(k),status{k}='零指令，流量衰减中';
 elseif request(k)==0,status{k}='流量指令为0';
 elseif P.flood.two_phase.enable && f.pickup_wet_fraction(k)==0 && f.pump_air_flows_m3_s(k)>0,status{k}='吸空，排气中';
 elseif P.flood.two_phase.enable && f.pump_gas_locked(k),status{k}='气塞/失去引水';
 elseif P.flood.two_phase.enable && f.pump_priming(k)<.99,status{k}='排气后重新引水中';
 elseif ~f.water_available,status{k}='空舱，无水可抽';
 elseif ~f.pump_available(k),status{k}='吸口未浸水';
 elseif ~f.pump_running(k),status{k}='实际流量为0';
 elseif strcmp(f.status,'flooded_circulation'),status{k}='水下循环，有推力';
 else,status{k}='运行，有推力';end
end
end
function t=table_control(parent,names,widths,tag)
t=uitable(parent,'ColumnName',names,'ColumnWidth',widths,'RowName',{},'ColumnEditable',false(1,numel(names)),...
 'FontSize',11,'Tag',tag,'BackgroundColor',[1 1 1;.96 .975 .985]);
end
function result=fmt(v,n)
result=cell(size(v));for k=1:numel(v),result{k}=number(v(k),n);end
end
function s=number(v,n)
if ~isfinite(v),s='—';else,if abs(v)<.5*10^-n,v=0;end,s=sprintf('%.*f',n,v);end
end
