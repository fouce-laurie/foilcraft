function [tau,detail]=auv_force_main_wings(state,command,P,time)
% 代表的力：前左、前右、后左、后右四片主水翼（含后缘襟翼）的水动力与力矩。
% 包含内容：湿区局部攻角分段极曲线、展向阻力、分布力矩和四分之一弦处独立力偶。
% 升阻力系数按 docs/水翼升阻力调整 的多项式分段值计算，湿区各积分点分别求值。
% 参数汇总：model/auv_parameters.m；本文件不保存可调物理默认值。
% 所需参数：P.geom.front/rear.wing 的span/chord/thickness/area_each/chord_follows_arm [m,m²,-]。
% 所需参数：P.main_wings.enable、reference_speed_m_s [m/s或空]、min_speed_m_s [m/s]。
% 所需参数：P.main_wings.alpha_zero_rad [rad]、polar系数断点与多项式、span_drag_coefficient [-]。
% 所需参数：P.main_wings.lift_slope_scale/oswald_efficiency、flap_chord_ratio/flap_span_ratio/flap_efficiency [-]。
% 所需参数：P.main_wings.quarter_chord_offset_c [-]、CM0 [-]、CM_delta_per_rad [1/rad]。
% 所需参数：P.main_wings.flap.input_mode、amplitude_deg [deg]、frequency_hz [Hz]、phase_deg [deg]、time_origin_s [s]、limit_deg [deg]。
% 所需参数：P.env.rho/current_n；P.buoy.waterline_depth；P.surface.enable（仅判湿区）。
% 输入：state为12维NED位姿/艇体速度；command.main_flap_deg为四翼襟翼偏角或谐波均值 [deg]；time绝对时间 [s]。
% 顺序统一为前左/前右/后左/后右；襟翼向下为正。foil_incidence_deg仍为整翼安装角，不是襟翼角。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系关于O，N和N*m；detail.wings为逐翼诊断。
% 襟翼质量/惯量变化暂忽略；右侧载荷按旋转翼面湿区积分，暂不表示通气/砰击。
% 所需参数：P.main_wings.integration.chord_subdivisions/span_subdivisions；局部系数仍使用整翼AR。
% 空间载荷采用匹配原四分之一弦作用点的非负弦向分布，非已标定压力场。


if nargout<2 && isfield(P.model,'compiled_kernels_enable') && P.model.compiled_kernels_enable && ...
        auv_compiled_kernels_ready('auv_main_wings_v14_mex')
    context=auv_force_context(state,command,P);
    if isfield(P,'execution') && isfield(P.execution,'main_parameters')
        K=P.execution.main_parameters;
    else
        K=auv_compiled_force_parameters(P);
    end
    tau=auv_main_wings_v14_mex(state(1:12),struct('main_flap_deg',command.main_flap_deg(:)),K,time,context);
    return;
end
a=auv_force_context(state,command,P);g=a.geometry;m=P.main_wings;n=m.near;
positions=[g.r_fwl,g.r_fwr,g.r_rwl,g.r_rwr];
rates=[g.rdot_fwl,g.rdot_fwr,g.rdot_rwl,g.rdot_rwr];
rotations={g.R_wfl,g.R_wfr,g.R_wrl,g.R_wrr};
names={'front_port','front_starboard','rear_port','rear_starboard'};
tau=zeros(6,1);detail=struct('status','provisional_unvalidated','integration','distributed_wet_area','wings',struct());
for j=1:4
    if j<=2,side='front';fold_rate=-a.fold_rates(1);
    else,side='rear';fold_rate=a.fold_rates(2);end
    foil=P.geom.(side).wing;Q=rotations{j};center=positions(:,j);
    c=foil.chord;S=foil.area_each;b=foil.span/2;
    r=center+Q*[m.quarter_chord_offset_c(j)*c;0;0];
    % Resolve strong local-flow gradients with the original dense rule.
    quadratureP=P;
    center_velocity=a.nu_r(1:3)+cross(a.nu(4:6),center)+rates(:,j);
    relative_rotation=a.nu(4:6);
    if foil.chord_follows_arm,relative_rotation=relative_rotation+[0;fold_rate;0];end
    variation=norm(relative_rotation)*hypot(c,b)/2;
    local_center=Q'*center_velocity;plane_speed=hypot(local_center(1),local_center(3));
    angle_bound=asin(min(variation/max(plane_speed,eps),1));
    flap_bound=deg2rad(abs(command.main_flap_deg(j)));
    if strcmp(m.flap.input_mode,'harmonic'),flap_bound=flap_bound+deg2rad(m.flap.amplitude_deg(j));end
    branch_margin=abs(abs(atan2(local_center(3),local_center(1))-m.alpha_zero_rad(j))-m.alpha_limit_rad(j));
    crosses_branch=variation>0 && (branch_margin<=angle_bound+flap_bound || ...
        local_center(1)<=variation || abs(plane_speed-m.min_speed_m_s)<=variation);
    if variation>m.integration.velocity_variation_limit*max(norm(center_velocity),m.min_speed_m_s) || crosses_branch
        quadratureP.main_wings.integration.strip_enable=false;
    end
    [local,area_weights,load_weights,geometry]=auv_main_wing_quadrature(...
        foil,Q,center,state,quadratureP,time,m.quarter_chord_offset_c(j));
    point_count=size(local,1);
    if point_count==0
        local=zeros(1,2);area_weights=0;load_weights=0; % 仅供离水诊断，不产生载荷。
    end
    weights=load_weights(:)';count=size(local,1);
    offsets=Q*[local';zeros(1,count)];points_b=center+offsets;
    rdot=repmat(rates(:,j),1,count);
    if foil.chord_follows_arm
        rdot=rdot+cross(repmat([0;fold_rate;0],1,count),offsets,1);
    end
    velocity=a.nu_r(1:3)+cross(repmat(a.nu(4:6),1,count),points_b,1)+rdot;
    vl=Q'*velocity;U=hypot(vl(1,:),vl(3,:));alpha=atan2(vl(3,:),vl(1,:));
    points_n=state(1:3)+a.R*points_b;reference_n=state(1:3)+a.R*r;
    wave=struct('active',false,'phase_rad',0,'wavevector_n',[0;0;0],'height_m',0,'absolute_omega_rad_s',0,'amplitude_m',0);
    depth=points_n(3,:)-P.buoy.waterline_depth;hc=depth/c;
    reference_depth=reference_n(3)-P.buoy.waterline_depth;
    phase=wave.phase_rad-wave.wavevector_n'*(points_n-reference_n);
    wd=ones(size(hc));wn=zeros(size(hc));
    delta0=deg2rad(command.main_flap_deg(j));delta_a=0;theta_f=0;
    if strcmp(m.flap.input_mode,'harmonic')
        delta_a=deg2rad(m.flap.amplitude_deg(j));
        theta_f=2*pi*m.flap.frequency_hz(j)*(time-m.flap.time_origin_s)+deg2rad(m.flap.phase_deg(j));
    end
    assert(abs(rad2deg(delta0))+rad2deg(delta_a)<=m.flap.limit_deg(j),...
        'V14:MainFlapRange','第%d片襟翼的均值/幅值超过暂定机械限位。',j);
    delta=delta0+delta_a*sin(theta_f);
    % 每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
    AR=b^2/S;slope=m.lift_slope_scale(j)*2*pi*AR/(2+sqrt(4+AR^2));
    hinge_theta=acos(2*m.flap_chord_ratio(j)-1);
    effectiveness=(1-(hinge_theta-sin(hinge_theta))/pi)*m.flap_span_ratio(j)*m.flap_efficiency(j);
    Ldelta=slope*effectiveness;K=1/(pi*m.oswald_efficiency(j)*AR);
    alpha0=alpha-m.alpha_zero_rad(j);
    theta=alpha0+effectiveness*delta;
    alpha_polar=rad2deg(atan2(sin(theta),abs(cos(theta))));
    [CLdeep,CDdeep]=main_wing_polar(alpha_polar,m.polar);
    CLmean=CLdeep;CDmean=CDdeep;
    outside=false(size(alpha));
    flap_response=zeros(2,count);near_wave=zeros(2,count);deep_wave=zeros(2,count);
    encounter=zeros(1,count);
    CLnear=CLdeep;CDnear=CDdeep;
    active=weights>0 & U>m.min_speed_m_s & m.enable(j);
    Uref=U;
    qnear=.5*P.env.rho*U.^2;qdeep=qnear;
    Cmoment=m.CM0(j)+m.CM_delta_per_rad(j)*delta;
    near_force=zeros(3,count);deep_force=near_force;forces=near_force;couples=near_force;
    if any(active)
        mask=active;
        drag_direction=-Q*[vl(1,mask);zeros(1,sum(mask));vl(3,mask)]./U(mask);
        lift_direction=Q*[vl(3,mask);zeros(1,sum(mask));-vl(1,mask)]./U(mask);
        horizontal=Q*[vl(1,mask);zeros(1,sum(mask));vl(3,mask)];
        horizontal=horizontal-a.normal*(a.normal'*horizontal);
        horizontal=horizontal./max(vecnorm(horizontal),eps);
        near_force(:,mask)=S*qnear(mask).*(-a.normal*CLnear(mask)-horizontal.*CDnear(mask));
        deep_force(:,mask)=S*qdeep(mask).*(lift_direction.*CLdeep(mask)+drag_direction.*CDdeep(mask));
        near_force(:,outside)=deep_force(:,outside);
        forces(:,mask)=weights(mask).*(wn(mask).*near_force(:,mask)+wd(mask).*deep_force(:,mask));
        couples(:,mask)=Q(:,2)*(weights(mask).*(wn(mask).*qnear(mask)+wd(mask).*qdeep(mask))*S*c*Cmoment);
    end
    if m.enable(j)
        forces=forces-Q(:,2)*(weights*.5*P.env.rho*m.span_drag_coefficient(j)*c*foil.thickness.*vl(2,:).*abs(vl(2,:)));
    end
    force=sum(forces,2);couple=sum(couples,2);
    force_moment=sum(cross(points_b,forces,1),2);
    distributed=force_moment-cross(r,force);
    part=[force;force_moment+couple];tau=tau+part;
    if nargout<2,continue;end % 中间RK4级仍逐面元算力，仅不构建未请求的诊断数组。
    wet=geometry.wet_fraction;
    % 显示诊断沿用同一面元载荷权重和近/深水分支，不用合力模长冒充升阻力。
    local_lift=S*qnear.*CLnear;local_drag=S*qnear.*CDnear;
    local_lift(outside)=S*qdeep(outside).*CLdeep(outside);
    local_drag(outside)=S*qdeep(outside).*CDdeep(outside);
    local_lift=weights.*(wn.*local_lift+wd.*S.*qdeep.*CLdeep);
    local_drag=weights.*(wn.*local_drag+wd.*S.*qdeep.*CDdeep);
    local_lift(~active)=0;local_drag(~active)=0;
    info=struct('wrench_b',part,'force_b',force,'intrinsic_moment_b',couple,'position_b',r,...
        'lift_N',sum(local_lift),'drag_N',sum(local_drag),...
        'force_moment_b',force_moment,'distributed_moment_b',distributed,...
        'depth_m',reference_depth,'h_over_c',reference_depth/c,'wet_fraction',wet,...
        'wet_area_m2',S*wet,'wet_load_fraction',geometry.wet_load_fraction,...
        'near_weight',average(wn,weights),'deep_weight',average(wd,weights),...
        'speed_m_s',average(U,weights),'alpha_rad',average(alpha,weights),...
        'delta_rad',delta,'delta_mean_rad',delta0,'delta_amplitude_rad',delta_a,...
        'aspect_ratio',AR,'lift_slope_per_rad',slope,'flap_effectiveness',effectiveness,...
        'CL_mean_near',average(CLmean,weights),'CD_mean_near',average(CDmean,weights),...
        'near_flap_response',average(flap_response,weights),...
        'near_wave_response',average(near_wave,weights),'deep_wave_response',average(deep_wave,weights),...
        'CL_near',average(CLnear,weights),'CD_near',average(CDnear,weights),...
        'CL_deep',average(CLdeep,weights),'CD_deep',average(CDdeep,weights),...
        'wave_phase_rad',wave.phase_rad,'encounter_omega_rad_s',average(encounter,weights),...
        'near_force_b',sum(near_force.*weights,2),'deep_force_b',sum(deep_force.*weights,2),...
        'empirical_fallback',any(outside & weights>0),...
        'partial_immersion_unvalidated',wet>0 && wet<1,...
        'outside_report_depth',any((hc<m.report_hc_range(1) | hc>m.report_hc_range(2)) & weights>0),...
        'provisional_parameters',true,'near_data_marked_calibrated',n.calibrated,...
        'reference_speed_m_s',average(Uref,weights),'integration_points',point_count,...
        'load_evaluation_points',nnz(weights>0),...
        'wet_geometry',geometry,...
        'quadrature',struct('positions_b',points_b,'area_weights',area_weights(:)',...
        'load_weights',weights,'forces_b',forces,'intrinsic_moments_b',couples,...
        'depth_m',depth,'h_over_c',hc,'near_weight',wn,'deep_weight',wd,...
        'speed_m_s',U,'alpha_rad',alpha,'wave_phase_rad',phase,...
        'CL_near',CLnear,'CD_near',CDnear,'CL_deep',CLdeep,'CD_deep',CDdeep,...
        'near_wave_response',near_wave,'deep_wave_response',deep_wave));
    detail.wings.(names{j})=info;
end
end
function value=average(values,weights)
if all(all(values==values(:,1))),value=values(:,1);return;end
if sum(weights)>0,value=values*weights(:)/sum(weights);else,value=values(:,1);end
end
function value=limit(value,bound)
value=min(max(value,-bound),bound);
end

function [CL,CD]=main_wing_polar(alpha_deg,polar)
CL=zeros(size(alpha_deg));CD=CL;
for j=1:numel(alpha_deg)
    a=alpha_deg(j);
    il=find(a>=polar.CL_break_deg,1,'last');
    if isempty(il),il=1;end
    il=min(il,size(polar.CL_coeff,1));d=a-polar.CL_break_deg(il);c=polar.CL_coeff(il,:);
    value=c(end);for k=numel(c)-1:-1:1,value=value*d+c(k);end;CL(j)=value;
    id=find(a>=polar.CD_break_deg,1,'last');
    if isempty(id),id=1;end
    id=min(id,size(polar.CD_coeff,1));d=a-polar.CD_break_deg(id);c=polar.CD_coeff(id,:);
    value=c(end);for k=numel(c)-1:-1:1,value=value*d+c(k);end;CD(j)=max(value,0);
end
end
