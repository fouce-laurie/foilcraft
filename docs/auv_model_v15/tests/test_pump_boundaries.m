function report=test_pump_boundaries()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=.7;
x=zeros(12,1);x(3)=3;x=auv_flood_initialize(x,P);
% 全浸时保留循环流量与出口喷流，且不能净排空部分满舱。
for fraction=[1 .6]
    y=x;y(13)=fraction*P.flood.capacity_m3;y(14)=P.flood.capacity_m3-y(13);y(7)=2;
    f=auv_flood_system(y,c,P,0);
    assert(f.volume_rate_m3_s>=0 && all(f.pump_flows_m3_s>0));
    assert(norm(f.momentum_wrench_b)>0 && all(f.top_wrench_b==0));
    assert(f.pump_jet_weight==1 && all(f.pump_running));
end
% 上口露出而排口仍可浸水：泵允许排水；喷流方向固定在艇体系，随姿态转换。
y=x;y(4:5)=[.1;.18];a=auv_force_context(y,c,P);
y(3)=P.buoy.waterline_depth-a.normal'*P.flood.vent.position_b-.3;
f=auv_flood_system(y,c,P,0);assert(f.vent_wet_fraction==0 && f.volume_rate_m3_s<0);
for k=1:2
    area=pi*(P.flood.pumps.outlet_diameters_m(k)/2)^2;
    force=-P.env.rho*f.pump_flows_m3_s(k)^2/area*P.flood.pumps.outlet_directions_b(:,k);
    assert(norm(f.pump_wrenches_b(:,k)-[force;cross(P.flood.pumps.outlet_positions_b(:,k),force)])<1e-12);
end
assert(norm(a.R*f.momentum_wrench_b(1:3)-[0;0;norm(f.momentum_wrench_b(1:3))*-1])>.01);
% 独立开关进入缓存键，改变开关后不能沿用旧流量。
c.pump_front_enable=0;off=auv_flood_system(y,c,P,0);
assert(off.pump_flows_m3_s(1)==0 && off.pump_flows_m3_s(2)>0 && ~off.pump_running(1));
c.pump_front_enable=1;c.pump_rear_enable=0;off=auv_flood_system(y,c,P,0);
assert(off.pump_flows_m3_s(1)>0 && off.pump_flows_m3_s(2)==0);
% 空舱保护不修改请求；补水后在原请求下恢复。
y(13)=0;y(14)=P.flood.capacity_m3;
dry=auv_flood_system(y,c,P,0);
assert(~dry.water_available && ~any(dry.pump_available) && ~any(dry.pump_running));
assert(all(dry.pump_flows_m3_s==0) && all(dry.momentum_wrench_b==0));
assert(c.pump_front_enable==1 && c.pump_front==1);
y(13)=P.flood.capacity_m3;y(14)=0;wet=auv_flood_system(y,c,P,0);
assert(wet.pump_flows_m3_s(1)>0);
% 俯仰时共享水域的前后吸口可用性不同。
y=x;y(5)=.2;y(13)=P.flood.capacity_m3/2;y(14)=P.flood.capacity_m3/2;
c.pump_rear_enable=1;f=auv_flood_system(y,c,P,0);
assert(f.pickup_wet_fraction(1)==0 && f.pickup_wet_fraction(2)>0);
assert(f.pump_flows_m3_s(1)==0 && f.pump_flows_m3_s(2)>0);
% 水面附近仅通气比例过渡；给定实际流量的喷流不再乘该比例。
y=x;width=P.flood.vent.boundary_width_m;
for ratio=[-.6 -.25 0 .25 .6]
    y(3)=-P.flood.vent.position_b(3)+ratio*width;
    f=auv_flood_system(y,c,P,0);
    expected=min(max(.5-ratio,0),1);
    assert(abs(f.vent_air_fraction-expected)<1e-12 && f.pump_jet_weight==1 && all(f.top_wrench_b==0));
    area=pi*(P.flood.pumps.outlet_diameters_m(1)/2)^2;
    assert(abs(norm(f.pump_wrenches_b(1:3,1))-P.env.rho*f.pump_flows_m3_s(1)^2/area)<1e-12);
    assert(abs(f.volume_rate_m3_s-f.top_flow_m3_s+sum(f.pump_flows_m3_s))<1e-12);
    if expected==0,assert(f.volume_rate_m3_s>=0);end
end
% 压缩空气重新通气时不得瞬时取大气压或修改输入气量。
y=x;y(3)=-P.flood.vent.position_b(3)-.2;y(13)=.5*P.flood.capacity_m3;
y(14)=1.2*(P.flood.capacity_m3-y(13));before=y(14);
f=auv_flood_system(y,c,P,0);
assert(abs(f.air_pressure_Pa-1.2*P.flood.atmosphere_pressure_Pa)<1e-7 && y(14)==before);
assert(isfinite(f.air_content_rate_m3_s) && f.air_content_rate_m3_s<0);
% 只保留泵力时，匀速排水不凭空产生轴向减重加速度。
Q=P;Q.dynamics.force_terms=Q.dynamics.force_terms(strcmp({Q.dynamics.force_terms.name},'internal_pump'));
y=x;y(3)=-P.flood.vent.position_b(3)-.2;y(7)=2;
[~,d]=auv_dynamics_rhs(y,c,Q,0);
assert(all(d.inertia_terms.water_mass_rate==0));
assert(d.total_wrench_b(1)==0 && all(d.flood.top_wrench_b==0));
% 旧输入自动补启停接口，新接口接受逻辑值，拒绝非二值。
old=auv_command(struct('pump_front',1));assert(old.pump_front_enable==1 && old.pump_rear_enable==1);
enabled=auv_command(struct('pump_front_enable',false));assert(enabled.pump_front_enable==0);
failed=false;try,auv_command(struct('pump_rear_enable',.5));catch ex,failed=strcmp(ex.identifier,'V14:PumpEnable');end
assert(failed);
report='PASS: independent pump switches, dry protection, vent boundary, zero upper-port momentum and relative jets.';disp(report);
end
