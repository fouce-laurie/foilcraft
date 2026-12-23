function report=test_main_wings()
% 验证文档叠加、深水经验式、符号/力矩、参数同步、零波浪及六自由度集成。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=zeros(12,1);x(3)=9;x(7)=2;
assert(sum(strcmp({P.dynamics.force_terms.name},'main_wings'))==1);
assert(sum(strcmp({P.dynamics.force_terms.name},'internal_pump'))==1);
[f,d]=auv_force_main_wings(x,c,P,0);assert(f(1)<0 && norm(f([2 3 4 6]))<1e-12);
names=fieldnames(d.wings);sum_wrench=zeros(6,1);
for k=1:4
    w=d.wings.(names{k});sum_wrench=sum_wrench+w.wrench_b;
    assert(norm(w.near_wave_response)==0 && norm(w.deep_wave_response)==0);
    assert(w.deep_weight==1 && w.wet_fraction==1);
    assert(norm(w.wrench_b(4:6)-cross(w.position_b,w.force_b)-w.intrinsic_moment_b)<1e-12);
end
assert(norm(sum_wrench-f)<1e-12);
% 正襟翼向下：升力向上；左前翼单独受力产生正横滚、正俯仰增量。
c.main_flap_deg=[5;0;0;0];[f1,d]=auv_force_main_wings(x,c,P,0);
w=d.wings.front_port;assert(w.force_b(3)<0 && f1(4)>f(4) && f1(5)>f(5));
AR=(P.geom.front.wing.span/2)^2/P.geom.front.wing.area_each;
slope=2*pi*AR/(2+sqrt(4+AR^2));theta=acos(2*.25-1);
eff=(1-(theta-sin(theta))/pi)*.8*.8;
expectedCL=slope*eff*deg2rad(5);expectedCD=.015+expectedCL^2/(pi*.8*AR);
assert(abs(w.CL_deep-expectedCL)<1e-12 && abs(w.CD_deep-expectedCD)<1e-12);
% 襟翼与整翼几何/惯性分离；固定安装角不因襟翼动作改变。
A=auv_6dof_matrices(x,c,P);c0=auv_command();B=auv_6dof_matrices(x,c0,P);
assert(isequal(A.MRB,B.MRB) && isequal(A.MA,B.MA));
% 近水面显式增益/相位：delta0只进平均值；delta_a只进基频幅值。
x(3)=.02;Q=P;Q.main_wings.flap.amplitude_deg=3*ones(4,1);
Q.main_wings.flap.frequency_hz=.8*ones(4,1);Q.main_wings.flap.phase_deg=17*ones(4,1);
Q.main_wings.near.gain_Lf=2*ones(4,1);Q.main_wings.near.gain_Df=.3*ones(4,1);
Q.main_wings.near.phase_Lf_rad=.4*ones(4,1);Q.main_wings.near.phase_Df_rad=-.2*ones(4,1);
Q=auv_parameters(Q);t=.37;[~,d]=auv_force_main_wings(x,c,Q,t);w=d.wings.front_port;
phase=2*pi*.8*t+deg2rad(17);
assert(w.near_weight==1 && w.wet_fraction==1);
assert(abs(w.CL_near-w.CL_mean_near-deg2rad(3)*2*sin(phase+.4))<1e-12);
assert(abs(w.CD_near-w.CD_mean_near-deg2rad(3)*.3*sin(phase-.2))<1e-12);
% 非零波高缺数据应报错，零波高允许波浪增益保持待定NaN。
Q.wave.height_m=.01;Q.wave.period_s=2;Q.wave.wavelength_m=6;
failed=false;try,auv_force_main_wings(x,c,Q,t);catch ex,failed=strcmp(ex.identifier,'V14:MainWingWaveCalibration');end
assert(failed);
Q.main_wings.near.gain_Lw=1.2*ones(4,1);Q.main_wings.near.gain_Dw=.1*ones(4,1);
Q.main_wings.near.phase_Lw_rad=.3*ones(4,1);Q.main_wings.near.phase_Dw_rad=-.1*ones(4,1);
[~,d]=auv_force_main_wings(x,c,Q,t);w=d.wings.front_port;
% 分布模型逐点使用波浪空间相位，整翼响应为载荷权重平均，不能只取参考点正弦。
phase_points=pi*t-(2*pi/6)*(x(1)+w.quadrature.positions_b(1,:));
load_weights=w.quadrature.load_weights;
expected_L=.01/.2*1.2*sin(phase_points+.3)*load_weights'/sum(load_weights);
expected_D=.01/.2*.1*sin(phase_points-.1)*load_weights'/sum(load_weights);
assert(abs(w.near_wave_response(1)-expected_L)<1e-12);
assert(abs(w.near_wave_response(2)-expected_D)<1e-12);
assert(abs(w.encounter_omega_rad_s-(pi-2*pi/6*2))<1e-12);
% 深水允许经验波浪衰减；无需近水面增益；增深一个波长，幅值衰减exp(-2*pi)。
Q.main_wings.near.gain_Lw(:)=NaN;Q.main_wings.near.gain_Dw(:)=NaN;
x(3)=2;[~,d1]=auv_force_main_wings(x,c,Q,t);x(3)=8;[~,d2]=auv_force_main_wings(x,c,Q,t);
assert(abs(d2.wings.front_port.deep_wave_response(1)/d1.wings.front_port.deep_wave_response(1)-exp(-2*pi))<1e-12);
% 两端连续，过渡区权重及力连续；深度与全艇场景标签无关。
Q=P;Q.main_wings.flap.amplitude_deg(:)=2;c.main_flap_deg(:)=4;
base=auv_geometry(c,Q);front_z=base.r_fwl(3);
for hc=[Q.main_wings.near_full_hc,Q.main_wings.deep_full_hc]
    x(3)=hc*.2-front_z-1e-8;[fa,~]=auv_force_main_wings(x,c,Q,t);
    x(3)=hc*.2-front_z+1e-8;[fb,~]=auv_force_main_wings(x,c,Q,t);
    assert(norm(fa-fb)<1e-4);
end
x(3)=.02;c.mode='surface';[fa,~]=auv_force_main_wings(x,c,Q,t);
c.mode='underwater';[fb,~]=auv_force_main_wings(x,c,Q,t);assert(isequal(fa,fb));
% 全出水无力，静止无力，关闭机构无力；部分浸没显式标记。
x(3)=-3;assert(all(auv_force_main_wings(x,c,P,t)==0));
x(3)=9;x(7:12)=0;assert(all(auv_force_main_wings(x,c,P,t)==0));
x(7)=2;Q=P;Q.main_wings.enable(:)=false;assert(all(auv_force_main_wings(x,c,Q,t)==0));
x(3)=-front_z;[~,d]=auv_force_main_wings(x,c,P,t);assert(d.wings.front_port.partial_immersion_unvalidated);
% 面积/弦长覆盖经总参数同步后更新经验AR；无独立旧受力参数入口。
Q=auv_parameters(struct('geom',struct('front',struct('wing',struct('chord',.22)))));
assert(abs(Q.geom.front.wing.area_each-Q.geom.front.wing.span*.22/2)<1e-12);
x(3)=9;[~,d]=auv_force_main_wings(x,c,Q,t);
assert(abs(d.wings.front_port.aspect_ratio-Q.geom.front.wing.span/2/.22)<1e-12);
% 任意指令使用准静态入口，不使用正弦幅值/相位。
Q=P;Q.main_wings.flap.input_mode='quasi_static';Q.main_wings.flap.amplitude_deg(:)=3;
[fa,~]=auv_force_main_wings(x,c,Q,0);[fb,~]=auv_force_main_wings(x,c,Q,.37);assert(isequal(fa,fb));
% 加入主翼前后加速度差须恰为M\tau_main，其余机构不能被改写。
c.mode='underwater';[full,diag]=auv_dynamics_rhs(x,c,P,t);
Q=P;Q.dynamics.force_terms(strcmp({Q.dynamics.force_terms.name},'main_wings'))=[];
[old,oldDiag]=auv_dynamics_rhs(x,c,Q,t);wing=diag.force_detail.terms.main_wings.wrench_b;
assert(norm(full(7:12)-old(7:12)-diag.matrices.M\wing)<1e-10);
other=fieldnames(oldDiag.force_detail.terms);
% 零携水质量的中心诊断为NaN；比较同一未定义中心，不改变载荷一致性要求。
for k=1:numel(other),assert(isequaln(diag.force_detail.terms.(other{k}),oldDiag.force_detail.terms.(other{k})));end
[next,step]=auv_step(x,c,.02,P,0);assert(all(isfinite(next)) && isfield(step.force_detail.terms,'main_wings'));
report=struct('passed',true,'near_harmonics',true,'deep_empirical',true,'waves',true,...
    'continuous_transition',true,'flap_inertia_separation',true,'six_dof',true);
disp(report);
end
