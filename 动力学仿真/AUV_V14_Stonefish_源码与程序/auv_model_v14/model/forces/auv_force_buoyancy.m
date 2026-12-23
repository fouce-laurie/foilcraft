function [tau,detail]=auv_force_buoyancy(state,command,P,time) %#ok<INUSD>
% 代表的力：STL几何浮力减去舱水重量后的有效浮力及其力矩。
% 包含内容：STL浮力作用于几何浮心，舱水重量作用于等效水重心，分别计算关于O的力矩。
% P.flood.preserve_dry_cg=true时，等效水重心取当前构型干艇重心，不改变STL浮心。
% 调用状态：已接入外部载荷汇总；活塞调节力在活塞机构脚本计算。
% 所需参数：P.env.rho [kg/m^3]、g [m/s^2]；不以重量覆盖浮力。
% 所需参数：P.buoy.mesh_path、mesh_length_scale、body_origin_mesh [m]、waterline_depth [m]。
% 所需参数：P.buoy.lookup_enable/lookup_path/lookup_outside_policy/lookup_boundary_blend_deg。
% 所需参数：P.geom.lateral_symmetry_enable；P.flood.*，state(13)舱水体积[m^3]；不按mode启停。
% 默认按已有切片表插值V及V*rB，表外姿态回退STL；不覆盖为强制中性浮力。
% 固定排水网格不随机构收放角变形，不重复叠加构件排水体积。
% 同一RHS内多个机构查询同一静水状态，复用完整结果；参数改变即失效。
persistent last_key last_tau last_detail
if isfield(P,'evaluation')
 if isfield(P.evaluation,'buoyancy_tau')
  tau=P.evaluation.buoyancy_tau;detail=P.evaluation.buoyancy_detail;return;
 end
 key={}; % 局部调用域共享由RHS管理，不持久保存evaluation结构。
else
 key={state,command,P};
 if isequaln(key,last_key),tau=last_tau;detail=last_detail;return;end
end
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
if P.buoy.lookup_enable
 [V,cb,immersion,lookup]=auv_lookup_buoyancy(state(1:6),P);source=lookup.source;
else
 [V,cb,immersion,mesh]=auv_mesh_buoyancy(state(1:6),P);
 lookup=struct('source','stl_submerged_volume_centroid','mesh_blend_weight',1);source=lookup.source;
end
geometric_force=P.env.rho*P.env.g*V;
phi=state(4);theta=state(5);
normal=[-sin(theta);cos(theta)*sin(phi);cos(theta)*cos(phi)];
position=cb;geometric_wrench=zeros(6,1);
if geometric_force>1e-12
    F=-geometric_force*normal;geometric_wrench=[F;cross(cb,F)];
end
if isfield(P,'evaluation') && isfield(P.evaluation,'water'),water=P.evaluation.water;
else,water=auv_flood_mass_properties(state,P,[],[],command);end
water_weight=water.mass_kg*P.env.g;
Fw=water_weight*normal;water_wrench=[Fw;cross(water.center_b,Fw)];
tau=geometric_wrench+water_wrench;force=geometric_force-water_weight;F_b=tau(1:3);
% 每个唯一网格顶点只投影一次，避免拼接三个全尺寸三角面数组及小矩阵BLAS调度。
v=mesh.vertices_b;depths=v(:,1)*normal(1)+v(:,2)*normal(2)+v(:,3)*normal(3)+state(3)-P.buoy.waterline_depth;
if immersion<=0,wet_state='离水';elseif immersion>=1,wet_state='全浸';else,wet_state='部分浸没';end
detail=struct('source',source,'lookup',lookup,...
    'underwater_reference_neutral',false,'submerged_volume_m3',V,...
    'geometric_center_b',cb,'immersion',immersion,...
    'full_volume_m3',mesh.full_volume,'full_center_b',mesh.full_center_b,...
    'geometric_buoyancy_N',geometric_force,'upward_force_N',force,...
    'water_weight_N',water_weight,'water_center_b',water.center_b,...
    'geometric_wrench_b',geometric_wrench,'water_weight_wrench_b',water_wrench,...
    'effective_buoyancy_N',force,'center_valid',V>1e-12,...
    'wet_state',wet_state,'shallowest_depth_m',min(depths),'deepest_depth_m',max(depths),...
    'position_b',position,'force_n',[0;0;-force],'force_b',F_b,...
    'moment_b',tau(4:6),'neutral_reference_scale',1,...
    'surface_boundary_reached',immersion<1);
if ~isempty(key),last_key=key;last_tau=tau;last_detail=detail;end
end

