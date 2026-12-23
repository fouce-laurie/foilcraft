function report=test_compiled_kernels()
% 对照当前MATLAB水翼算法与独立连杆源码；覆盖条带/精细回退、波浪和参数变化。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
reference=fullfile(root,'tests','reference','compiled_numeric');addpath(reference);
cleanup=onCleanup(@()rmpath(reference));
assert(auv_compiled_kernels_ready('auv_main_wings_v14_mex'),'V14:BuildMissing','Build V14 kernels first.');
% 只添加独立参考函数所在目录；同名的旧入口不参与路径解析。
P=auv_parameters();rng(107);maximum_error=0;maximum_relative_error=0;strut_error=0;
for k=1:72
    Q=P;c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=50*rand;
    c.foil_incidence_deg=12*(rand(4,1)-.5);c.main_flap_deg=8*(rand(4,1)-.5);
    if mod(k,8)==0,c.main_flap_deg=c.main_flap_deg';end
    Q.transition.fold_rate_f=.1*randn;Q.transition.fold_rate_r=.1*randn;
    Q.env.rho=990+k;Q.main_wings.integration.chord_subdivisions=1+mod(k,4);
    Q.main_wings.integration.span_subdivisions=2+mod(k,5);
    Q.main_wings.CM0=[.02;-.01;.03;0];
    if mod(k,4)==0,Q.main_wings.flap.input_mode='quasi_static';end
    if mod(k,5)==0,Q.main_wings.reference_speed_m_s=1.3;end
    if mod(k,6)==0,Q.main_wings.enable=[1;0;1;0];end
    if mod(k,7)==0,Q.surface.enable=false;end
    if k>48
        Q.wave.height_m=.03;Q.wave.period_s=1.1;Q.wave.wavelength_m=.7;
        Q.main_wings.near.gain_Lw=ones(4,1)*.3;Q.main_wings.near.gain_Dw=ones(4,1)*.1;
        Q.main_wings.flap.amplitude_deg=ones(4,1)*2;
        if mod(k,2)==0,Q.wave.direction_n=[1 0 0];Q.wave.reference_position_n=[0 0 0];end
    end
    Q=auv_parameters(Q);x=zeros(12,1);x(4:6)=[.8;1.2;3].*(rand(3,1)-.5);
    x(7:12)=[1.1;.2;.4;.08;.06;.1].*randn(6,1);
    if mod(k,3)==0,x(3)=3;elseif mod(k,3)==1,x(3)=-3;
    else
        a=auv_force_context(x,c,Q);x(3)=-a.normal'*a.geometry.r_fwl+.01*randn;
    end
    t=.07*k;
    actual=auv_force_main_wings(x,c,Q,t);
    [expected,~]=auv_force_main_wings(x,c,Q,t); % two outputs force the MATLAB path
    error=max(abs(actual-expected));relative=error/max(1,max(abs(expected)));
    maximum_error=max(maximum_error,error);maximum_relative_error=max(maximum_relative_error,relative);
    if relative>=1e-10
        save(fullfile(root,'output','performance','compiled_mismatch.mat'),'Q','c','x','t','actual','expected');
        disp([actual expected]);
    end
    assert(relative<1e-10,'V14:CompiledForce','Main wing case %d differs: %.4g.',k,relative);
    % 完整诊断仍保留；关闭编译应直接返回原算法结果。
    [diagnostic_tau,d]=auv_force_main_wings(x,c,Q,t);assert(isequaln(diagnostic_tau,expected));
    assert(numel(fieldnames(d.wings))==4);
    Q.model.compiled_kernels_enable=false;
    assert(isequaln(auv_force_main_wings(x,c,Q,t),expected));
    Q.model.compiled_kernels_enable=true;
    actual_struts=auv_force_struts(x,c,Q,t);[expected_struts,~]=auv_force_struts(x,c,Q,t);
    strut_error=max(strut_error,max(abs(actual_struts-expected_struts)));
    assert(max(abs(actual_struts-expected_struts))/max(1,max(abs(expected_struts)))<1e-10);
    legacy=Q;legacy.transition.stowed_shield_enable=false;
    assert_model_equivalent(auv_force_struts(x,c,legacy,t),auv_struts_before_compile(x,c,legacy,t),1e-8,1e-10,'legacy_exposed_struts');
end
% 标准步进入口的参数缓存：更改参数后，MEX必须立即使用当前数值。
for k=1:4
    Q=P;Q.env.rho=1000+10*k;Q.main_wings.CD0=P.main_wings.CD0*(1+.1*k);
    Q.main_wings.reference_speed_m_s=.8+.1*k;
    Q.transition.strut_CD_normal_z=P.transition.strut_CD_normal_z*(1+.2*k);
    Q.geom.front.wing.chord=.18+.01*k;Q=auv_parameters(Q);
    c=auv_command();c.fold_front_deg=10*k;c.fold_rear_deg=10*k;
    c.main_flap_deg=[1;-2;3;-1];c.pump_front=.6;c.pump_rear=.3;
    x=auv_flood_initialize(zeros(12,1),Q);x(3)=.03;x(4:5)=[.06;-.08];x(7)=.8;
    x(13)=.4*Q.flood.capacity_m3;x(14)=Q.flood.capacity_m3-x(13);
    [actual,diagnostic]=auv_step(x,c,.02,Q,.1*k);
    Q.model.compiled_kernels_enable=false;
    [expected,reference_diagnostic]=auv_step(x,c,.02,Q,.1*k);
    assert_model_equivalent(actual,expected,1e-8,1e-10,'updated_parameter_state');
    assert_model_equivalent(diagnostic,reference_diagnostic,1e-5,1e-10,'updated_parameter_diagnostics');
end
report=struct('passed',true,'cases',72,'maximum_force_error',maximum_error,...
    'maximum_relative_force_error',maximum_relative_error,'maximum_strut_error',strut_error,...
    'one_step_parameter_cases',4);
save(fullfile(root,'output','performance','compiled_kernel_equivalence.mat'),'report');disp(report);
end
