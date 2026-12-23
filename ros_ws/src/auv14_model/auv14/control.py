"""V8 水下控制与起滑控制算法。

本模块提供可复用的动力学控制函数，ROS 节点负责状态检查、模态切换和消息
收发。本模块中的操纵面分配都通过 V8 模型预测控制效果，不直接操作硬件。

主要入口：
* underwater_surface_allocation：水下深度/姿态控制，必要时同时分配速度；
* underwater_open_loop_command：初始化水下配平后，连续闭环保持深度姿态和速度；
* takeoff_open_loop_command：水翼起滑的五阶段调度及水翼/舵反馈分配。
"""
from copy import deepcopy
import numpy as np
from scipy.optimize import least_squares, lsq_linear
from .dynamics import state_transition
from .geometry import geometry_state
from .rigid_body import rotation_321,euler_rate_matrix
from .trim import underwater_trim
from .parameters import default_parameters

def underwater_surface_allocation(state,ballast,command,dt,params=None,previous=None,options=None):
    """水下操纵面分配：将期望纵向/垂向/姿态加速度分配到水翼和舵。

    先由深度、横滚、俯仰、偏航误差和相应速度项形成期望加速度；再对四片
    主水翼及舵角做有限差分，得到局部动力学灵敏度，并用带边界最小二乘法
    寻找一组操纵面角度。四片水翼分别参与求解，以保留横滚控制能力。

    返回更新后的命令、下一周期控制记忆、分配诊断和本次使用的模型参数。
    """
    P=deepcopy(default_parameters() if params is None else params); o={'initial_depth':9.,'depth_position_gain':.35,'depth_rate_gain':1.2,'roll_position_gain':.8,'roll_rate_gain':2.5,'pitch_position_gain':1.,'pitch_rate_gain':2.5,'yaw_position_gain':.15,'yaw_rate_gain':1.5,'incidence_rate_deg_s':15.,'heave_accel_limit':2.,'angular_accel_limit':.8,'allocate_speed':False,'cruise_speed':6.,'speed_position_gain':.5,'rpm_rate':300.};o.update(options or {})
    x=np.asarray(state,float).reshape(12); b=np.asarray(ballast,float).reshape(2); u=np.asarray(command,float).reshape(12).copy()
    if previous is None:
        tr=underwater_trim(o['initial_depth'],max(x[6],.1),b,P); previous={'foil_deg':tr['foil_deg'].copy(),'rudder_deg':tr['rudder_deg'],'yaw_reference':x[5],'rpm':u[2]}
    a0=np.r_[np.asarray(previous.get('foil_deg',[0]*4),float),previous.get('rudder_deg',0.)]; speed_alloc=bool(o['allocate_speed'] and not P['prop']['direct_thrust_enable'])
    if speed_alloc:a0=np.r_[a0,u[2]]
    # 将艇体角速度换算为欧拉角速度，并把艇体速度投影到 NED 垂向，
    # 供深度和姿态阻尼项使用。
    phi,theta,psi=x[3:6]; E=euler_rate_matrix(phi,theta); R=rotation_321(phi,theta,psi); nu=x[6:]; zdot=R[2]@nu[:3]; euler_rate=E@nu[3:]
    yawerr=np.arctan2(np.sin(psi-previous.get('yaw_reference',psi)),np.cos(psi-previous.get('yaw_reference',psi)))
    des=np.array([-o['depth_position_gain']*(x[2]-o['initial_depth'])-o['depth_rate_gain']*zdot,-o['roll_position_gain']*phi-o['roll_rate_gain']*euler_rate[0],-o['pitch_position_gain']*theta-o['pitch_rate_gain']*euler_rate[1],-o['yaw_position_gain']*yawerr-o['yaw_rate_gain']*euler_rate[2]])
    lim=np.array([o['heave_accel_limit'],o['angular_accel_limit'],o['angular_accel_limit'],o['angular_accel_limit']]);des=np.clip(des,-lim,lim); weights=np.array([1.,2.,1.,1.])
    if speed_alloc:des=np.r_[np.clip(o['speed_position_gain']*(o['cruise_speed']-x[6]),-.5,.5),des];weights=np.array([1.,1.,2.,1.,1.])
    rate=np.r_[np.full(5,o['incidence_rate_deg_s']*dt),o['rpm_rate']*dt] if speed_alloc else np.full(5,o['incidence_rate_deg_s']*dt)
    limlo=np.r_[np.full(4,-12.),-20.,([0.] if speed_alloc else [])]; limhi=np.r_[np.full(4,12.),20.,([6800.] if speed_alloc else [])]
    lo=np.maximum(limlo,a0-rate);hi=np.minimum(limhi,a0+rate)
    # 对每组候选操纵面角调用完整状态转移模型，预测下一时刻垂向和角加速度。
    def evaluate(a,details=False):
        Q=deepcopy(P);Q['takeoff']['main_foil_total_incidence_deg']=a[:4].tolist();cmd=u.copy();cmd[4:6]=[np.mean(a[:2]),np.mean(a[2:4])];cmd[3]=a[4];cmd[8:10]=0
        if speed_alloc:cmd[2]=a[5]
        d=state_transition(x,cmd,dt,Q,b)[1]; nd=d['nu_dot']; zdacc=R[2]@(nd[:3]+np.cross(nu[3:],nu[:3]));
        eps=1e-6;Ep=euler_rate_matrix(phi+eps*euler_rate[0],theta+eps*euler_rate[1]);Em=euler_rate_matrix(phi-eps*euler_rate[0],theta-eps*euler_rate[1]);Edot=((Ep-Em)/(2*eps))
        eacc=E@nd[3:]+Edot@nu[3:]; y=np.r_[nd[0],zdacc,eacc] if speed_alloc else np.r_[zdacc,eacc]
        return (y,d,cmd) if details else y
    def fun(a):
        e=(evaluate(a)-des)*np.sqrt(weights); reg=(a-a0)*np.r_[np.full(4,.01),.01,([.0001] if speed_alloc else [])];return np.r_[e,reg]
    xscale=np.r_[np.ones(4),1.,([100.] if speed_alloc else [])]
    # 有界非线性最小二乘求解，并对远离当前舵角的方案加正则项，减少抖动。
    opt=least_squares(fun,a0,bounds=(lo,hi),x_scale=xscale,max_nfev=24,ftol=1e-5,xtol=1e-5,gtol=1e-5)
    achieved,d,cmd=evaluate(opt.x,True); nextmem={'foil_deg':opt.x[:4].copy(),'rudder_deg':float(opt.x[4]),'rpm':float(cmd[2]),'fold':float(cmd[0]),'yaw_reference':previous.get('yaw_reference',psi)}
    Q=deepcopy(P);Q['takeoff']['main_foil_total_incidence_deg']=opt.x[:4].tolist()
    diag={'desired_acceleration':des,'achieved_acceleration':achieved,'allocation_residual':achieved-des,'foil_deg':opt.x[:4],'rudder_deg':opt.x[4],'speed_allocated':speed_alloc,'solver_success':bool(opt.success),'model_diagnostics':d}
    return cmd,nextmem,diag,Q

def underwater_open_loop_command(state,ballast,t,dt,previous=None,params=None,options=None):
    """从水下静态配平初始化，然后闭环跟踪深度、姿态和速度。

    名称中的 open_loop 是历史接口名称；核心操纵面分配仍基于当前状态反馈。
    首次调用先计算可行配平点，之后每周期由 underwater_surface_allocation
    更新水翼、舵和（可选）推进器转速。
    """
    P=deepcopy(default_parameters() if params is None else params); o={'initial_depth':9.,'fold_deg':0.,'minimum_start_speed':6.,'cruise_speed':6.,'rpm_rate':300.,'thrust_limit_N':556.};o.update(options or {}); x=np.asarray(state,float).reshape(12); b=np.asarray(ballast,float).reshape(2)
    if previous is None:
        trim=underwater_trim(o['initial_depth'],max(x[6],o['minimum_start_speed']),b,P)
        if not trim['passed']:raise RuntimeError('Underwater operating point failed trim feasibility')
        previous={'foil_deg':trim['foil_deg'].copy(),'rudder_deg':trim['rudder_deg'],'yaw_reference':x[5],'rpm':trim['input'][2]};P=trim['parameters']
    u=np.zeros(12);u[:2]=o['fold_deg'];u[2]=previous.get('rpm',0.);u[11]=u[10]=.04
    P['transition']['fold_rate_f']=0.;P['transition']['fold_rate_r']=0.;P['prop']['T_max']=o['thrust_limit_N']
    ca,mem,diag,Pout=underwater_surface_allocation(x,b,u,dt,P,previous,{'initial_depth':o['initial_depth'],'cruise_speed':o['cruise_speed'],'allocate_speed':o.get('allocate_speed',True),'rpm_rate':o['rpm_rate']})
    diag.update(stage=3,mode_name='水下自动前行',depth_reference=o['initial_depth'],speed_reference=o['cruise_speed'],minimum_start_speed=o['minimum_start_speed'])
    return ca,mem,diag,Pout

def takeoff_open_loop_command(state,ballast,t,dt,previous=None,params=None,options=None):
    """水翼起滑控制：五阶段转速/展开调度 + 状态反馈操纵面分配。

    五个阶段的含义：
    1. 加速：水翼保持收拢，达到阶段退出速度且满足最短时间后进入展开；
    2. 展开：按设定时间逐渐展开水翼，保持升力转移比例为零；
    3. 配平等待：水翼已展开，等待俯仰角和俯仰角速度稳定；
    4. 升力转移：逐步把深度参考从水面配平位置移向飞行深度，并检查翼浸深；
    5. 水翼巡航：以平滑转速曲线加速到巡航速度，持续闭环保持深度和姿态。

    阶段计时和进度保存在 previous 中。前四片水翼角由 V8 模型的局部
    加速度响应求解，尾舵单独负责偏航；所有角度、转速和变化速率均受限。
    函数返回执行器命令、下一周期记忆、诊断量及模型参数。
    """
    o={'speed_target':5.,'surface_depth':.15,'flight_depth':-.90,'rpm_hold_time':.5,'rpm_stage1':2800.,'rpm_stage2':4000.,'rpm_cruise':2810.,'rpm_boost':3600.,'rpm_stage1_u':2.,'rpm_stage2_u':4.2,'speed_boost_band':.2,'rpm_rate':300.,'fold_min_deg':0.,'fold_max_deg':55.,'fold_rate_deg_s':12.,'deploy_u0':2.2,'deploy_u1':3.5,'liftoff_u0':3.5,'liftoff_u1':4.8,'allocation_speed_min':.5,'allocation_deploy_min':0.,'incidence_min_deg':-12.,'incidence_max_deg':12.,'incidence_rate_deg_s':15.,'rudder_limit_deg':20.,'rudder_rate_deg_s':15.,'linearization_delta_deg':1.,'pitch_reference_rad':np.deg2rad(1),'depth_position_gain':.9,'depth_rate_gain':1.6,'roll_position_gain':1.8,'roll_rate_gain':2.8,'pitch_position_gain':1.5,'pitch_rate_gain':2.5,'yaw_position_gain':.15,'yaw_rate_gain':1.5,'heave_accel_limit':1.8,'angular_accel_limit':.8,'allocation_weights':[2.,4.,3.,2.],'regularization':2e-4,'command_regularization':2e-3,'symmetric_takeoff_allocation':False,'thrust_scale':2.6,'thrust_limit_N':2200.,'strut_CD_axial':.08,'strut_CD_cross':.1,'motor_CD':.12,'progress_latch_enable':True,'staged_takeoff_enable':True,'takeoff_speed_target':5.,'post_takeoff_speed_target':6.2,'stage1_exit_speed':4.35,'stage1_min_time':8.,'deploy_duration':18.,'trim_hold_time':3.,'trim_pitch_gate_deg':4.,'trim_pitch_rate_gate':.1,'lift_duration':16.,'foil_depth_gate_m':.12,'foil_target_immersion_m':.35,'post_acceleration_duration':14.,'rpm_acceleration':4800.,'rpm_deployment':6000.,'rpm_trim':6000.,'rpm_liftoff':6000.,'rpm_post_takeoff':6200.,'rpm_speed_gain':350.,'thrust_limit_acceleration_N':556.,'thrust_limit_deployment_N':320.,'thrust_limit_trim_N':300.,'thrust_limit_liftoff_N':320.,'thrust_limit_post_takeoff_N':556.,'fixed_tail_auto_enable':True,'fixed_tail_rpm_rate':300.,'fixed_tail_speed_gain':0.,'fixed_tail_stage_rpm':[2500.,3500.,3500.,4000.,0.]};o.update(options or {})
    o.setdefault('progress_min_speed',7.5)
    o.setdefault('deployment_pitch_gate_deg',2.5)
    o.setdefault('deployment_pitch_rate_gate_rad_s',np.deg2rad(2.0))
    if not options or 'foil_target_immersion_m' not in options:
        o['foil_target_immersion_m']=.20
    P=deepcopy(default_parameters() if params is None else params); x=np.asarray(state,float).reshape(12);b=np.asarray(ballast,float).reshape(2)
    if P.get('native_v14',{}).get('enable',False):
        from .v14_allocation import limits
        physical_lower,physical_upper=limits()
        o['incidence_min_deg']=float(np.min(physical_lower[:4]))
        o['incidence_max_deg']=float(np.max(physical_upper[:4]))
    o['fold_max_deg']=min(float(o['fold_max_deg']),float(np.rad2deg(P['fold']['delta_max'])))
    if previous is None:previous={'rpm':0.,'fold':o['fold_min_deg'],'foil_deg':np.zeros(4),'rudder_deg':0.,'yaw_reference':x[5],'deploy_progress':0.,'lift_transfer_progress':0.,'stage':1,'stage_time':0.,'fixed_rpm':0.}
    previous=dict(previous);previous.setdefault('rpm',0.);previous.setdefault('fold',o['fold_min_deg']);previous.setdefault('foil_deg',np.zeros(4));previous.setdefault('rudder_deg',0.);previous.setdefault('yaw_reference',x[5]);previous.setdefault('deploy_progress',0.);previous.setdefault('lift_transfer_progress',0.);previous.setdefault('stage',1);previous.setdefault('stage_time',0.);previous.setdefault('fixed_rpm',0.);previous['fold']=float(np.clip(previous['fold'],o['fold_min_deg'],o['fold_max_deg']))
    speed=max(x[6],0); stage=int(previous['stage']); stage_time=previous['stage_time']+dt
    pitch=abs(np.rad2deg(x[4])); q=abs(x[10])
    deployment_pitch_ok=(pitch<=o['deployment_pitch_gate_deg'] and
                         q<=o['deployment_pitch_rate_gate_rad_s'])
    # staged_takeoff_enable 为真时采用显式五阶段状态机。阶段切换依赖速度、
    # 时间、姿态和翼浸深等条件，而不只依赖计时器，避免尚未稳定就继续加速。
    if o['staged_takeoff_enable']:
        deploy=float(previous['deploy_progress']); transfer=float(previous['lift_transfer_progress'])
        if stage==1:
            deploy=transfer=0.
            if speed>=o['stage1_exit_speed'] and stage_time>=o['stage1_min_time']:stage=2;stage_time=0.
        elif stage==2:
            # Deployment increases drag rapidly. Pause progress when actual
            # speed falls below the takeoff envelope; the speed loop continues
            # to accelerate at the current fold angle.
            deploy=(min(1.,previous['deploy_progress']+dt/max(o['deploy_duration'],dt))
                    if speed>=o['progress_min_speed'] and deployment_pitch_ok
                    else previous['deploy_progress'])
            transfer=0.
            if deploy>=1-1e-9:stage=3;stage_time=0.
        elif stage==3:
            deploy=1.;transfer=0.
            if (speed>=o['progress_min_speed'] and stage_time>=o['trim_hold_time']
                    and pitch<=o['trim_pitch_gate_deg'] and q<=o['trim_pitch_rate_gate']):stage=4;stage_time=0.
        elif stage==4:
            # Hold the depth reference while speed or pitch stability is
            # outside the transition envelope.
            stable=(speed>=o['progress_min_speed']
                    and pitch<=o['trim_pitch_gate_deg']
                    and q<=o['trim_pitch_rate_gate'])
            deploy=1.;transfer=(min(1.,previous['lift_transfer_progress']+dt/max(o['lift_duration'],dt))
                                if stable else previous['lift_transfer_progress'])
            # 该阶段计时只推动目标深度参考，不代表可以立即增加推进功率。
            # 必须等前后水翼中心达到目标浸深、俯仰误差和角速度均稳定后，
            # 才进入下一阶段，避免艇体仍在下沉时仅因计时结束而加速。
            if transfer>=1-1e-9:
                fold_rad=np.deg2rad(previous['fold'])
                g=geometry_state(fold_rad,fold_rad,P)
                R=rotation_321(*x[3:6])
                depths=np.array([x[2]+(R@g[k])[2]-P['surface']['waterline_depth']
                                 for k in ('r_fw','r_rw')])
                pitch_error=abs(x[4]-o['pitch_reference_rad'])
                drainage=P.get('drainage',{})
                dry=(not drainage.get('enable',False) or
                     np.sum(drainage['volumes_m3'])<=.01*np.sum(drainage['capacity_m3']))
                if (dry and speed>=o['progress_min_speed']
                        and np.max(np.abs(depths-float(o.get('foil_target_immersion_m',.2))))
                        <=o['foil_depth_gate_m'] and pitch_error<=np.deg2rad(o['trim_pitch_gate_deg'])
                        and abs(x[10])<=o['trim_pitch_rate_gate']):
                    stage=5;stage_time=0.
        else:stage=5;deploy=transfer=1.
        # 不同阶段使用不同推进转速目标和推力上限；进入第五阶段后用平滑曲线
        # 从离水/升力转移转速过渡到巡航转速，降低动力突变。
        sched={1:(o['rpm_acceleration'],o['thrust_limit_acceleration_N'],o['stage1_exit_speed']),2:(o['rpm_deployment'],o['thrust_limit_deployment_N'],o['takeoff_speed_target']),3:(o['rpm_trim'],o['thrust_limit_trim_N'],o['takeoff_speed_target']),4:(o['rpm_liftoff'],o['thrust_limit_liftoff_N'],o['takeoff_speed_target'])}
        if stage<5:rpm_target,thrust_lim,speed_ref=sched[stage]
        else:
            s=float(np.clip(stage_time/max(o['post_acceleration_duration'],dt),0,1));s=s*s*(3-2*s);rpm_target=o['rpm_liftoff']+(o['rpm_post_takeoff']-o['rpm_liftoff'])*s;thrust_lim=o['thrust_limit_post_takeoff_N'];speed_ref=o['post_takeoff_speed_target']
        if stage==2:
            speed_ref=float(o.get('deployment_speed_target',o['takeoff_speed_target']))
        rpm_target=float(np.clip(rpm_target+o['rpm_speed_gain']*(speed_ref-speed),
                                 0.,P['prop']['rpm_max']))
    else:
        stage=0;stage_time+=0.; smooth=lambda v: (lambda c:c*c*(3-2*c))(float(np.clip(v,0,1)));draw=smooth((speed-o['deploy_u0'])/max(o['deploy_u1']-o['deploy_u0'],1e-9));traw=smooth((speed-o['liftoff_u0'])/max(o['liftoff_u1']-o['liftoff_u0'],1e-9));deploy=max(previous['deploy_progress'],draw) if o['progress_latch_enable'] else draw;transfer=max(previous['lift_transfer_progress'],traw) if o['progress_latch_enable'] else traw
        if speed<o['rpm_stage1_u']:rpm_target=o['rpm_stage1']
        elif speed<o['rpm_stage2_u']:
            c=smooth((speed-o['rpm_stage1_u'])/(o['rpm_stage2_u']-o['rpm_stage1_u']));rpm_target=o['rpm_stage1']+(o['rpm_stage2']-o['rpm_stage1'])*c
        else:
            c=smooth((speed-o['rpm_stage2_u'])/max(o['speed_target']-o['rpm_stage2_u'],1e-9));rpm_target=o['rpm_stage2']+(o['rpm_cruise']-o['rpm_stage2'])*c
        if speed<o['speed_target']-o['speed_boost_band']:rpm_target=max(rpm_target,o['rpm_boost'])
        thrust_lim=o['thrust_limit_N'];speed_ref=o['speed_target']
    if t<o['rpm_hold_time']:rpm_target=0.
    approach=lambda a,b,s:a+np.clip(b-a,-s,s)
    rpm=approach(previous['rpm'],rpm_target,o['rpm_rate']*dt); fold_target=o['fold_min_deg']+(o['fold_max_deg']-o['fold_min_deg'])*deploy;fold=approach(previous['fold'],fold_target,o['fold_rate_deg_s']*dt);zref=o['surface_depth']+(o['flight_depth']-o['surface_depth'])*transfer
    if stage>=4:
        # Water is still being expelled while hull buoyancy disappears. Do not
        # let the timed lift reference get far above the measured craft and
        # demand a large stored-up lift correction as its mass falls.
        zref=max(zref,float(x[2])-float(o.get('lift_tracking_error_max_m',.10)))
    u=np.zeros(12);u[:2]=fold;u[2]=rpm;u[8]=deploy;u[10:12]=.04
    Ps=deepcopy(P)
    Ps['transition']['fold_rate_f']=np.deg2rad((fold-previous['fold'])/dt)
    Ps['transition']['fold_rate_r']=Ps['transition']['fold_rate_f']
    # ROS sends physical RPM targets. Its inverse model must use the loaded
    # vehicle coefficients, not an uncommanded stage-specific force limiter.
    # Keep the old override path only for standalone historical model replay.
    if not o.get('use_vehicle_model_coefficients',False):
        Ps['prop']['counter_rotating_enable']=True
        Ps['prop']['residual_torque_fraction']=0.
        Ps['prop']['thrust_scale']=o['thrust_scale']
        Ps['prop']['torque_scale']=o['thrust_scale']
        Ps['prop']['T_max']=thrust_lim
        Ps['transition']['strut_CD_axial']=o['strut_CD_axial']
        Ps['transition']['strut_CD_cross']=o['strut_CD_cross']
        Ps['transition']['motor_CD']=o['motor_CD']
    thrust_lim=Ps['prop']['T_max']
    fixed_target=0.; fixed_rpm=0.
    if o['fixed_tail_auto_enable']:
        fixed_target=o['fixed_tail_stage_rpm'][min(max(stage,1),5)-1]
        if stage>=5:
            fixed_target+=o['fixed_tail_speed_gain']*(speed_ref-speed)
        fixed_target=float(np.clip(fixed_target,0.,P['fixed_prop']['rpm_max']))
        if t<o['rpm_hold_time']:fixed_target=0.
        fixed_rpm=approach(previous['fixed_rpm'],fixed_target,o['fixed_tail_rpm_rate']*dt);Ps['fixed_prop']['rpm']=fixed_rpm;Ps['fixed_prop']['direct_thrust_enable']=False;Ps['fixed_prop']['direct_thrust_N']=0.
    foil0=np.asarray(previous['foil_deg'],float).reshape(4)
    # Conventional and folding-tail rudders are separate actuators. Their
    # authority changes during deployment, so retain their actual positions.
    rud0=float(previous['rudder_deg'])
    main_rud0=float(previous.get('main_rudder_deg',0.))
    u[3]=main_rud0;u[9]=rud0
    allocation={}
    roll_bias_deg=0.  # External/neutral allocation paths apply no roll bias.
    # 水翼尚未展开或航速不足时不依赖水动力舵效，保持操纵面中立；达到
    # 工作条件后再闭环控制垂向/横滚/俯仰并计算偏航舵角。
    if o.get('external_surface_control',False):
        foil_target=foil0.copy();rud_target=rud0;main_target=main_rud0
    elif deploy<o['allocation_deploy_min'] or speed<o['allocation_speed_min']:
        foil_target=np.zeros(4);rud_target=0.;main_target=0.
    elif P.get('native_v14',{}).get('enable',False):
        from .v14_allocation import allocate
        R=rotation_321(*x[3:6]);E=euler_rate_matrix(*x[3:5]);euler_rate=E@x[9:12]
        yawerr=np.arctan2(np.sin(x[5]-previous['yaw_reference']),np.cos(x[5]-previous['yaw_reference']))
        des=np.array([-o['depth_position_gain']*(x[2]-zref)-o['depth_rate_gain']*(R[2]@x[6:9]),
            -o['roll_position_gain']*x[3]-o['roll_rate_gain']*euler_rate[0],
            -o['pitch_position_gain']*(x[4]-o['pitch_reference_rad'])-o['pitch_rate_gain']*euler_rate[1],
            -o['yaw_position_gain']*yawerr-o['yaw_rate_gain']*euler_rate[2]])
        bound=np.r_[o['heave_accel_limit'],np.full(3,o['angular_accel_limit'])]
        des=np.clip(des,-bound,bound)
        angles,allocation=allocate(x,u,Ps,np.r_[foil0,main_rud0,rud0],des,dt,o['allocation_weights'])
        foil_target=angles[:4];main_target=float(angles[4]);rud_target=float(angles[5]);roll_bias_deg=0.
    else:
        yawerr=np.arctan2(np.sin(x[5]-previous['yaw_reference']),np.cos(x[5]-previous['yaw_reference']));R=rotation_321(x[3],x[4],x[5]);E=euler_rate_matrix(x[3],x[4],P['model']['cos_theta_min']);euler_rate=E@x[9:12];zdot=R[2]@x[6:9];des=np.array([-o['depth_position_gain']*(x[2]-zref)-o['depth_rate_gain']*zdot,-o['roll_position_gain']*x[3]-o['roll_rate_gain']*euler_rate[0],-o['pitch_position_gain']*(x[4]-o['pitch_reference_rad'])-o['pitch_rate_gain']*euler_rate[1]]);des=np.clip(des,[-o['heave_accel_limit'],-o['angular_accel_limit'],-o['angular_accel_limit']],[o['heave_accel_limit'],o['angular_accel_limit'],o['angular_accel_limit']]);
        evaluation_cache={}
        def ev(a,rd):
            Q=Ps;Q['takeoff']['main_foil_total_incidence_deg']=np.asarray(a).tolist();cc=u.copy();cc[4:6]=[np.mean(a[:2]),np.mean(a[2:])];cc[9]=rd;dd=state_transition(x,cc,dt,Q,b,evaluation_cache=evaluation_cache)[1];nd=dd['nu_dot'];eps=1e-6;Ep=euler_rate_matrix(x[3]+eps*euler_rate[0],x[4]+eps*euler_rate[1],P['model']['cos_theta_min']);Em=euler_rate_matrix(x[3]-eps*euler_rate[0],x[4]-eps*euler_rate[1],P['model']['cos_theta_min']);Edot=(Ep-Em)/(2*eps);euler_accel=E@nd[3:]+Edot@x[9:12];depth_accel=R[2]@(nd[:3]+np.cross(x[9:12],x[6:9]));return np.r_[depth_accel,euler_accel[:2]],dd
        y0,base=ev(foil0,rud0)
        delta=o['linearization_delta_deg']
        # Differentiate inward at a mechanical stop. Outward perturbations
        # are clipped by the model and incorrectly report zero authority.
        steps=np.where(foil0+delta<=o['incidence_max_deg'],delta,-delta)
        J=np.column_stack([(ev(foil0+np.eye(4)[j]*steps[j],rud0)[0]-y0)/steps[j]
                           for j in range(4)])
        weights=np.sqrt(o['allocation_weights'][:3])
        regularization=np.sqrt(o['regularization'])
        command_regularization=np.sqrt(o['command_regularization'])
        matrix=np.vstack((weights[:,None]*J,regularization*np.eye(4),
                          command_regularization*np.eye(4)))
        rhs=np.r_[weights*(des-y0),np.zeros(4),
                  -command_regularization*(foil0-np.mean(foil0))]
        # Solve with the actual angle limits. Clipping an unconstrained result
        # leaves the other wing pair at the wrong angle when one pair saturates,
        # so pitch error can grow even though the remaining pair has authority.
        fit=lsq_linear(matrix,rhs,bounds=(o['incidence_min_deg']-foil0-1e-10,
                       o['incidence_max_deg']-foil0+1e-10),max_iter=30,tol=1e-7)
        candidate=foil0+fit.x
        H=matrix.T@matrix
        # 为左右舷保留明确的横滚控制力矩。若优化器让四片水翼都接近同一
        # 角度上限，艇体可能缺少足够的恢复滚转力矩，因此叠加限幅滚转修正。
        roll_bias_deg=float(np.clip(-8.*x[3]-3.*euler_rate[0],-6.,6.))
        candidate += np.array([.5,-.5,.5,-.5])*roll_bias_deg
        if o['symmetric_takeoff_allocation']:candidate=np.array([np.mean(candidate[:2]),np.mean(candidate[:2]),np.mean(candidate[2:]),np.mean(candidate[2:])])
        foil_target=np.clip(candidate,o['incidence_min_deg'],o['incidence_max_deg']);y0,_=ev(foil_target,rud0)
        def yaw_accel(main_deg, glide_deg):
            Q=Ps;Q['takeoff']['main_foil_total_incidence_deg']=foil_target.tolist()
            cc=u.copy();cc[3]=main_deg;cc[4:6]=[np.mean(foil_target[:2]),np.mean(foil_target[2:])];cc[9]=glide_deg
            nd=state_transition(x,cc,dt,Q,b,evaluation_cache=evaluation_cache)[1]['nu_dot'];eps=1e-6
            Ep=euler_rate_matrix(x[3]+eps*euler_rate[0],x[4]+eps*euler_rate[1],P['model']['cos_theta_min'])
            Em=euler_rate_matrix(x[3]-eps*euler_rate[0],x[4]-eps*euler_rate[1],P['model']['cos_theta_min'])
            return float((E@nd[3:]+((Ep-Em)/(2*eps))@x[9:12])[2])
        yaw0=yaw_accel(main_rud0,rud0)
        j_main=(yaw_accel(main_rud0+delta,rud0)-yaw0)/delta
        j_glide=(yaw_accel(main_rud0,rud0+delta)-yaw0)/delta
        yawdes=float(np.clip(-o['yaw_position_gain']*yawerr-o['yaw_rate_gain']*euler_rate[2],-o['angular_accel_limit'],o['angular_accel_limit']))
        residual=yawdes-yaw0; authority=j_main*j_main+j_glide*j_glide
        if authority>1e-12:
            main_target=main_rud0+j_main*residual/authority
            rud_target=rud0+j_glide*residual/authority
        else:
            main_target=main_rud0;rud_target=rud0
        main_target=float(np.clip(main_target,-o['rudder_limit_deg'],o['rudder_limit_deg']))
        rud_target=float(np.clip(rud_target,-o['rudder_limit_deg'],o['rudder_limit_deg']))
        allocation={'desired_acceleration':des,'predicted_acceleration':y0,'allocation_condition':np.linalg.cond(H),'mass_kg':base['mass_kg'],'yaw_acceleration_before':yaw0,'yaw_acceleration_target':yawdes,'yaw_authority_main':j_main,'yaw_authority_glide':j_glide}
    foil=np.clip(foil0+np.clip(foil_target-foil0,-o['incidence_rate_deg_s']*dt,o['incidence_rate_deg_s']*dt),o['incidence_min_deg'],o['incidence_max_deg'])
    rud=approach(rud0,rud_target,o['rudder_rate_deg_s']*dt);rud=float(np.clip(rud,-o['rudder_limit_deg'],o['rudder_limit_deg']))
    main_rud=approach(main_rud0,main_target,o['rudder_rate_deg_s']*dt);main_rud=float(np.clip(main_rud,-o['rudder_limit_deg'],o['rudder_limit_deg']))
    u[3]=main_rud;u[4:6]=[np.mean(foil[:2]),np.mean(foil[2:])];u[9]=rud;Ps['takeoff']['main_foil_total_incidence_deg']=foil.tolist();Ps['takeoff']['main_foil_roll_delta_deg']=0.
    nxt={'rpm':rpm,'fixed_rpm':fixed_rpm,'fold':fold,'foil_deg':foil,'rudder_deg':rud,'main_rudder_deg':main_rud,'yaw_reference':previous['yaw_reference'],'deploy_progress':deploy,'lift_transfer_progress':transfer,'stage':stage,'stage_time':stage_time,'inc_front':u[4],'inc_rear':u[5]}
    diag={**allocation,'stage':stage,'stage_time':stage_time,'deploy_weight':deploy,'lift_transfer':transfer,'depth_reference':zref,'speed_reference':speed_ref,'rpm_target':rpm_target,'fold_target':fold_target,'thrust_limit_N':thrust_lim,'fixed_tail_auto':bool(o['fixed_tail_auto_enable']),'fixed_rpm_target':fixed_target,'fixed_rpm':fixed_rpm,'foil_target_deg':foil_target,'foil_deg':foil,'rudder_target_deg':rud_target,'rudder_deg':rud,'main_rudder_target_deg':main_target,'main_rudder_deg':main_rud,'roll_bias_deg':float(roll_bias_deg) if deploy>=o['allocation_deploy_min'] and speed>=o['allocation_speed_min'] else 0.,'yaw_error':float(np.arctan2(np.sin(x[5]-previous['yaw_reference']),np.cos(x[5]-previous['yaw_reference'])))}
    diag.update(progress_min_speed=o['progress_min_speed'],progress_speed_ok=speed>=o['progress_min_speed'],
                progress_pitch_ok=deployment_pitch_ok,pitch_deg=pitch,
                pitch_rate_deg_s=np.rad2deg(q),speed_mps=speed)
    return u,nxt,diag,Ps
