function [f,diagnostics]=auv_dynamics_rhs(state,command,P,time)
state=auv_flood_initialize(state,P);
if nargout<2 && isfield(P,'execution') && isfield(P.execution,'rhs_parameters') && ...
 ~isempty(P.execution.rhs_parameters)
 values=auv_rhs_pack_command(command,P.transition);
 e=auv_rhs_geometric_environment(state,P);
 f=auv_rhs_numeric_v14_mex(state,values,P.execution.rhs_parameters,time,e);
 return;
end
if isequal(P.dynamics.force_model,@auv_force_moment) && isequal(P.dynamics.matrix_model,@auv_6dof_matrices)
 % 仅在此一次RHS调用内共享计算结果，局部P不会返回或写入总参数。
 % 每个新状态/控制/参数均重建，避免全参数结构逐次深比较和跨步失效问题。
 P.evaluation=struct();P.evaluation.context=auv_force_context(state,command,P);
 P.evaluation.command=command;
 P.evaluation.water=auv_flood_mass_properties(state,P,[],[],command);
 [b,bd]=auv_force_buoyancy(state,command,P,time);
 P.evaluation.buoyancy_tau=b;P.evaluation.buoyancy_detail=bd;
 P.evaluation.flood=auv_flood_system(state,command,P,time);
end
if nargout>=2,[tau,detail]=P.dynamics.force_model(state,command,P,time);
else,tau=P.dynamics.force_model(state,command,P,time);end
validateattributes(tau,{'numeric'},{'real','finite','numel',6});tau=tau(:);
M=P.dynamics.mass_matrix;
matrices=struct();tau_inertia=zeros(6,1);water_rate=zeros(6,1);
if isempty(M) && ~isempty(P.dynamics.matrix_model)
    if isequal(P.dynamics.matrix_model,@auv_6dof_matrices)
        matrices=auv_6dof_matrices(state,command,P,time);
    else
        assert(~P.flood.enable,'V14:FloodInertia','灌排水启用时需使用含舱水的标准基本矩阵入口。');
        matrices=P.dynamics.matrix_model(state,command,P);
    end
    M=matrices.M;
    [~,flag]=chol(M);assert(flag==0,'V14:Inertia','V12总质量矩阵必须正定。');
    added_rate=auv_force_added_mass_rate(matrices);
    transport=auv_force_current_transport(state,matrices);
    if isfield(matrices,'water_mass_configuration_rate')
        % 简化灌排水仅保留固定水量下的姿态水形变化；不将水量减少单独解释为推进力。
        water_rate=-matrices.water_mass_configuration_rate*state(7:12);
    elseif isfield(matrices,'water_mass_matrix_rate')
        water_rate=-matrices.water_mass_matrix_rate*state(7:12);
    end
    tau_inertia=matrices.tau_joint+added_rate+transport+water_rate;
    rhs=tau+tau_inertia-matrices.CRB*state(7:12)-matrices.CA*matrices.nu_r;
    mode_rate=zeros(2,1);modal_extra=zeros(6,1);
    if P.flood.enable && P.flood.internal.enable
        [nu_dot,mode_rate,modal_extra,mode_detail]=auv_cabin_coupled_solve(state,P,M,rhs,...
            matrices.flood.water.normal_b,matrices.flood.volume_rate_m3_s);
        tau_inertia=tau_inertia+modal_extra;
    else
        nu_dot=M\rhs;
    end
    status='v12_configuration_dynamics';
elseif isempty(M)
    assert(all(tau==0),'V14:MissingInertia','已有载荷，请先填写P.dynamics.mass_matrix。');
    nu_dot=zeros(6,1);status='kinematics_only';
else
    assert(~P.flood.enable,'V14:FloodInertia','固定质量矩阵覆盖不能同时启用变质量灌排水。');
    validateattributes(M,{'numeric'},{'real','finite','size',[6 6]});
    assert(norm(M-M','fro')<=1e-10*max(1,norm(M,'fro')),'V14:Inertia','质量矩阵必须对称。');
    [~,flag]=chol(M);assert(flag==0,'V14:Inertia','质量矩阵必须正定。');
    C=zeros(6);
    if ~isempty(P.dynamics.coriolis_model)
        C=P.dynamics.coriolis_model(state,command,P,time);
        validateattributes(C,{'numeric'},{'real','finite','size',[6 6]});
    end
    nu_dot=M\(tau-C*state(7:12));status='user_dynamics';
end
[eta_dot,~]=auv_kinematics(state);f=[eta_dot;nu_dot];
if P.flood.enable
    flood=auv_flood_system(state,command,P,time);
    f=[f;flood.volume_rate_m3_s;flood.air_content_rate_m3_s];
    if P.flood.internal.enable
        f=[f;mode_rate;flood.pump_flow_rates_m3_s2];
    end
    if P.flood.two_phase.enable,f=[f;flood.pump_two_phase_rate];end
    if P.cabin_retained.enable
        [~,internal_rate,internal_detail]=auv_cabin_retained_model(state,command,P,time);
        f=[f;internal_rate];
    end
end
if nargout<2,return;end % RK4中间级只要导数，不创建GUI/历史诊断副本。
diagnostics=struct('model_version','V14','dynamics_status',status,...
    'total_wrench_b',tau,'force_detail',detail,'body_acceleration',nu_dot,...
    'geometry',auv_geometry(command,P),'command',command);
diagnostics.matrices=matrices;
diagnostics.inertial_wrench_b=tau_inertia;
if isfield(matrices,'M')
    diagnostics.inertia_terms=struct('joint',matrices.tau_joint,...
        'added_mass_rate',added_rate,'current_transport',transport,'water_mass_rate',water_rate);
    diagnostics.geometry=matrices.geometry;
    diagnostics.command=matrices.command;
end
if P.flood.enable,diagnostics.flood=flood;end
if P.flood.enable && P.flood.internal.enable
 diagnostics.cabin_longitudinal=mode_detail;
 diagnostics.inertia_terms.cabin_relative_motion=modal_extra;
end
if P.cabin_retained.enable,diagnostics.cabin_retained=internal_detail;end
if isfield(detail,'buoyancy'),diagnostics.buoyancy=detail.buoyancy;end
end

function [eta_dot,R]=auv_kinematics(state)
phi=state(4);theta=state(5);psi=state(6);
R=[cos(psi)*cos(theta),cos(psi)*sin(theta)*sin(phi)-sin(psi)*cos(phi),cos(psi)*sin(theta)*cos(phi)+sin(psi)*sin(phi);...
   sin(psi)*cos(theta),sin(psi)*sin(theta)*sin(phi)+cos(psi)*cos(phi),sin(psi)*sin(theta)*cos(phi)-cos(psi)*sin(phi);...
   -sin(theta),cos(theta)*sin(phi),cos(theta)*cos(phi)];
% Quaternion integration remains well defined at Euler singularities.
if abs(cos(theta))<1e-10,euler_rate=nan(3,1);
else
    E=[1 sin(phi)*tan(theta) cos(phi)*tan(theta);0 cos(phi) -sin(phi);0 sin(phi)/cos(theta) cos(phi)/cos(theta)];
    euler_rate=E*state(10:12);
end
eta_dot=[R*state(7:9);euler_rate];
end
