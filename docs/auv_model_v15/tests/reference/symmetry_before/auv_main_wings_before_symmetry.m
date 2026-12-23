function [tau,detail]=auv_main_wings_before_symmetry(state,command,P,time)
% 代表的力：前左、前右、后左、后右四片主水翼（含后缘襟翼）的水动力与力矩。
% 包含内容：近水面文档谐波叠加、深水经验升阻力、展向阻力、r×F及四分之一弦处独立力偶。
% 调用状态：已登记；初版参数未标定，detail逐翼报告适用范围和近/深水权重。
% 参数汇总：model/auv_parameters.m；本文件不保存可调物理默认值。
% 所需参数：P.geom.front/rear.wing 的span/chord/thickness/area_each/chord_follows_arm [m,m²,-]。
% 所需参数：P.main_wings.enable、reference_speed_m_s [m/s或空]、min_speed_m_s [m/s]。
% 所需参数：P.main_wings.alpha_zero_rad/alpha_limit_rad [rad]、CL_limit/CD0/CD90/span_drag_coefficient [-]。
% 所需参数：P.main_wings.lift_slope_scale/oswald_efficiency、flap_chord_ratio/flap_span_ratio/flap_efficiency [-]。
% 所需参数：P.main_wings.quarter_chord_offset_c [-]、CM0 [-]、CM_delta_per_rad [1/rad]。
% 所需参数：P.main_wings.near_full_hc/deep_full_hc/report_hc_range [-]，过渡界限暂定，不是报告结论。
% 所需参数：P.main_wings.flap.input_mode、amplitude_deg [deg]、frequency_hz [Hz]、phase_deg [deg]、time_origin_s [s]、limit_deg [deg]。
% 所需参数：P.main_wings.near 的lift_scale/drag_scale/mean_CL_offset/mean_CD_offset [-]。
% 所需参数：P.main_wings.near 的gain_Lf/gain_Df [1/rad，NaN表示经验暂估]、phase_Lf_rad/phase_Df_rad [rad]。
% 所需参数：P.main_wings.near 的gain_Lw/gain_Dw [-，NaN表示待标定]、phase_Lw_rad/phase_Dw_rad [rad]、calibrated。
% 所需参数：P.env.rho/current_n；P.buoy.waterline_depth；P.surface.enable；P.wave.*（见波浪脚本）。
% 输入：state为12维NED位姿/艇体速度；command.main_flap_deg为四翼襟翼偏角或谐波均值 [deg]；time绝对时间 [s]。
% 顺序统一为前左/前右/后左/后右；襟翼向下为正。foil_incidence_deg仍为整翼安装角，不是襟翼角。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系关于O，N和N*m；detail.wings为逐翼诊断。
% 近水面：Cj=mean_Cj+(H/c)Gjw*sin(theta_w+phijw)+delta_a*Gjf*sin(theta_f+phijf)。
% 深水：Helmbold有限翼斜率、薄翼襟翼效率及CD=CD0+CL²/(pi*e*AR)。深水动态相位尚未辨识。
% H=0直接跳过波浪响应；不向相对来流再次叠加波浪轨道速度，避免重复计波浪。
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
    [local,area_weights,load_weights,geometry]=auv_main_wing_quadrature_before_symmetry(...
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
    wave=auv_wave_environment(reference_n,time,P);
    depth=points_n(3,:)-P.buoy.waterline_depth;hc=depth/c;
    reference_depth=reference_n(3)-P.buoy.waterline_depth;
    phase=wave.phase_rad-wave.wavevector_n'*(points_n-reference_n);
    s=min(max((hc-m.near_full_hc)/(m.deep_full_hc-m.near_full_hc),0),1);
    wd=s.*s.*(3-2*s);wn=1-wd;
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
    CLmean_deep=limit(slope*alpha0+Ldelta*delta0,m.CL_limit(j));
    CLdeep=limit(slope*alpha0+Ldelta*delta,m.CL_limit(j));
    CDdeep=m.CD0(j)+K*CLdeep.^2;
    outside=abs(alpha0+effectiveness*delta)>m.alpha_limit_rad(j) | vl(1,:)<=0;
    CLdeep(outside)=.5*m.CD90(j)*sin(2*alpha(outside));
    CDdeep(outside)=m.CD0(j)+m.CD90(j)*sin(alpha(outside)).^2;
    CLmean=n.lift_scale(j)*CLmean_deep+n.mean_CL_offset(j);
    CDmean=n.drag_scale(j)*(m.CD0(j)+K*CLmean_deep.^2)+n.mean_CD_offset(j);
    GLf=n.gain_Lf(j);GDf=n.gain_Df(j);
    if isnan(GLf),GLf=n.lift_scale(j)*Ldelta;end
    if isnan(GDf),GDf=n.drag_scale(j)*2*K*CLmean_deep*Ldelta;end
    flap_response=delta_a*[ones(1,count)*GLf*sin(theta_f+n.phase_Lf_rad(j));...
        ones(1,count).*GDf*sin(theta_f+n.phase_Df_rad(j))];
    near_wave=zeros(2,count);deep_wave=zeros(2,count);encounter=zeros(1,count);
    moving=U>m.min_speed_m_s;
    active=weights>0 & moving & m.enable(j);
    if wave.active && any(active)
        % 将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
        point_velocity_n=a.R*(a.nu(1:3)+cross(repmat(a.nu(4:6),1,count),points_b,1)+rdot);
        encounter=wave.absolute_omega_rad_s-wave.wavevector_n'*point_velocity_n;
        near_active=active & wn>0 & ~outside;
        if any(near_active)
            assert(all(isfinite([n.gain_Lw(j),n.gain_Dw(j)])),...
                'V14:MainWingWaveCalibration','非零波高的近水面主翼需填写gain_Lw/gain_Dw；当前待CFD/试验标定。');
            near_wave(:,near_active)=wave.height_m/c*...
                [n.gain_Lw(j)*sin(phase(near_active)+n.phase_Lw_rad(j));...
                 n.gain_Dw(j)*sin(phase(near_active)+n.phase_Dw_rad(j))];
        end
        dw=slope*wave.amplitude_m*wave.absolute_omega_rad_s./U(active).*...
            exp(-norm(wave.wavevector_n)*max(depth(active),0)).*cos(phase(active));
        deep_wave(:,active)=[dw;2*K*CLmean_deep(active).*dw];
    end
    CLnear=CLmean+flap_response(1,:)+near_wave(1,:);
    CDnear=CDmean+flap_response(2,:)+near_wave(2,:);
    CLdeep=CLdeep+deep_wave(1,:);CDdeep=CDdeep+deep_wave(2,:);
    CLnear(outside)=CLdeep(outside);CDnear(outside)=CDdeep(outside);
    Uref=U;if ~isempty(m.reference_speed_m_s),Uref=ones(1,count)*m.reference_speed_m_s;end
    qnear=.5*P.env.rho*Uref.^2;qdeep=.5*P.env.rho*U.^2;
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
