function ui=v14_dashboard(x,c,P,d,t)
% Display-only adapter matching gui/auv_gui_monitor.m and auv_gui_history.m.
% No forces, state derivatives or commands are changed here.
T=d.force_detail.terms;M=d.matrices;f=d.flood;b=T.buoyancy.detail;bu=d.force_detail.buoyancy;
external=d.total_wrench_b;total=external+d.inertial_wrench_b;acc=d.body_acceleration;
cor=M.CRB*x(7:12)+M.CA*M.nu_r;rhs=total-cor;lhs=M.M*acc;res=lhs-rhs;
ctx=auv_force_context(x,c,P);prop=T.propellers.detail;wings=T.main_wings.detail.wings;
wn={'front_port','front_starboard','rear_port','rear_starboard'};foil=zeros(6,5);wingF=zeros(3,1);
for k=1:4,w=wings.(wn{k});foil(k,:)=[P.geom.main_wing_installation_deg(k),rad2deg(w.alpha_rad),w.lift_N,w.drag_N,100*w.wet_fraction];wingF=wingF+w.force_b;end
for k=1:2
 sn={'port','starboard'};w=T.side_wings.detail.(sn{k});foil(k+4,:)=[rad2deg(P.midwing.(['fixed_incidence_' sn{k}]))+w.rotation_applied_deg,rad2deg(w.alpha_rad),w.lift_N,w.drag_N,100*w.wet_fraction];
end
vertical=-ctx.R(3,:)*wingF;pumpup=-ctx.R(3,:)*f.momentum_wrench_b(1:3);
ui.summary=[t;x(7);x(3);prop.fixed.thrust_N+prop.folding.thrust_N;100*vertical/(M.rigid.mass_total*P.env.g)];
ui.six_dof=[{'X 纵向';'Y 横向';'Z 垂向';'K 横滚';'M 俯仰';'N 偏航'},num2cell(total),[repmat({'N'},3,1);repmat({'N·m'},3,1)],num2cell(acc),[repmat({'m/s²'},3,1);repmat({'rad/s²'},3,1)]];
ui.motion=[{'位置 X';'位置 Y';'深度 Z';'横滚角';'俯仰角';'偏航角'},num2cell([x(1:3);rad2deg(x(4:6))]),[repmat({'m'},3,1);repmat({'°'},3,1)]];
ui.velocity=[{'纵向速度 u';'横向速度 v';'垂向速度 w';'横滚角速度 p';'俯仰角速度 q';'偏航角速度 r'},num2cell([x(7:9);rad2deg(x(10:12))]),[repmat({'m/s'},3,1);repmat({'°/s'},3,1)]];
labels={'有效浮力（含舱水重量）';'干艇重力';'前后活塞';'上下双尾推';'艇体水阻';'四杆水阻';'左右侧翼';'四片主水翼';'双泵喷流';'垂直舵与小尾舵';'空气阻力';'外部输入';'舱内残水动态'};
names={P.dynamics.force_terms.name};W=zeros(numel(names),6);for k=1:numel(names),W(k,:)=T.(names{k}).wrench_b';end
I=d.inertia_terms;parts=[I.added_mass_rate,I.current_transport,I.joint,I.water_mass_rate]';
ui.forces=[[labels;{'变附加质量项';'海流输运项';'折叠机构反作用';'舱水构型惯性项';'外载荷小计';'模型总载荷';'科氏修正';'惯性右端';'方程左端 M·ν̇'}],num2cell([W;parts;external';total';-cor';rhs';lhs'])];
ui.residual=[norm(res(1:3),Inf);norm(res(4:6),Inf)];
centers=[M.rigid.center_of_gravity_b,b.geometric_center_b,bu.center_of_total_buoyancy_b,f.water.center_b,P.piston.front_position_b,P.piston.rear_position_b]';
ui.centers=[{'整艇重心（含舱水）';'STL实际几何浮心';'含活塞几何总浮心';'舱水等效重心';'前活塞缸中心';'后活塞缸中心'},num2cell(centers)];
p=T.pistons.detail;v=[M.rigid.mass_total;M.rigid.dry_mass_kg;f.water.mass_kg;M.rigid.mass_total*P.env.g;b.geometric_buoyancy_N;b.effective_buoyancy_N;bu.total_buoyancy_N;100*[p.front.stroke_m;p.rear.stroke_m];p.front.upward_force_N;p.rear.upward_force_N;1000*b.submerged_volume_m3;100*b.immersion;M.rigid.mass_total*P.env.g-bu.total_buoyancy_N];
ui.buoyancy=[{'当前总质量';'干艇质量';'舱水质量';'当前总重量';'STL几何浮力';'有效浮力（不含活塞）';'含活塞几何向上力';'前活塞行程';'后活塞行程';'前活塞向上力';'后活塞向上力';'实际浸水排水体积';'艇体浸没率';'静水净向下力 W−B（含活塞）'},num2cell(v),{'kg';'kg';'kg';'N';'N';'N';'N';'cm';'cm';'N';'N';'L';'%';'N'}];
ui.propellers={};for k=1:2
 if k==1,w=prop.folding;name='下尾推';else,w=prop.fixed;name='上尾推';end
 ui.propellers=[ui.propellers;{name,w.rpm,w.thrust_N,w.torque_Nm,100*w.disk_wet_fraction,100*w.beta_T}];
end
ui.foils=[{'前左';'前右';'后左';'后右';'左舷侧翼 Y−';'右舷侧翼 Y+'},num2cell(foil)];ui.wing_support=[sum(foil(1:4,3));vertical];
rud=T.rudders.detail;v=[c.fold_front_deg;c.fold_rear_deg;c.rudder_deg;c.glide_rudder_deg;rad2deg(rud.glide.delta_rad);rud.glide_allowed;100*rud.vertical.immersion;100*rud.glide.immersion;100*prop.fixed.disk_wet_fraction;100*prop.folding.disk_wet_fraction;100*prop.fixed.beta_T;100*prop.folding.beta_T;c.main_flap_deg(:);P.cabin_retained.enable;P.flood.preserve_dry_cg];
ui.configuration=[{'前折叠角';'后折叠角';'垂直尾舵指令';'小尾舵指令';'小尾舵实际偏角';'小尾舵操舵允许';'垂直尾舵浸没率';'小尾舵浸没率';'上桨盘浸水率';'下桨盘浸水率';'上尾推推力保留';'下尾推推力保留';'前左襟翼指令/均值';'前右襟翼指令/均值';'后左襟翼指令/均值';'后右襟翼指令/均值';'舱内动态接口启用';'舱水不改变干艇重心'},num2cell(v),{'°';'°';'°';'°';'°';'0/1';'%';'%';'%';'%';'%';'%';'°';'°';'°';'°';'0/1';'0/1'}];
air=max(P.flood.capacity_m3-f.water.volume_m3,0);v=[1000*f.water.volume_m3;f.water.mass_kg;1000*air;f.air_pressure_Pa;100*f.vent_wet_fraction;100*f.vent_air_fraction;60000*f.pump_flows_m3_s;double(f.pump_enabled);double(f.pump_available);60000*f.volume_rate_m3_s;60000*f.top_flow_m3_s;f.pump_wrenches_b(3,:)';pumpup;f.momentum_wrench_b(5);60000*P.flood.pumps.rated_flow_m3_s];
ui.water=[{'舱水体积';'舱水质量';'舱内空气空间';'舱内气压';'顶部口浸水率';'顶部口空气接触率';'前泵实际流量';'后泵实际流量';'前泵启停';'后泵启停';'前吸口有水';'后吸口有水';'舱水净变化率';'顶部口水流（入为正）';'前泵艇体Z力（负向上）';'后泵艇体Z力（负向上）';'双泵惯性系向上合力';'双泵俯仰力矩';'前泵额定有效流量';'后泵额定有效流量'},num2cell(v),{'L';'kg';'L';'Pa';'%';'%';'L/min';'L/min';'0/1';'0/1';'0/1';'0/1';'L/min';'L/min';'N';'N';'N';'N·m';'L/min';'L/min'}];
request=[c.pump_front;c.pump_rear];for k=1:2
 if ~P.flood.enable,status='灌排水模型关闭';elseif ~f.pump_enabled(k),status='开关关闭';elseif request(k)==0,status='流量指令为0';elseif ~f.water_available,status='空舱，无水可抽';elseif ~f.pump_available(k),status='吸口未浸水';elseif ~f.pump_running(k),status='实际流量为0';elseif strcmp(f.status,'flooded_circulation'),status='水下循环，有推力';else,status='运行，有推力';end
 name={'前泵状态','后泵状态'};ui.water=[ui.water;{name{k},status,''}];
end
ui.pump_up=pumpup;ui.fold_synchronized=P.fold.synchronized;
end
