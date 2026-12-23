"""S2 水下航行与过渡阶段共用的反馈反算。S4 巡航计算委托给 foil_control。"""
import math
import numpy as np
from auv14.rigid_body import rotation_321, euler_rate_matrix
from copy import deepcopy
from .takeoff_control import DeploymentController
from .foil_control import CascadePD
import os,json,time
from scipy.optimize import brentq, lsq_linear
from auv14.dynamics import state_transition


def lateral_reference(state, course, current_n, rudder_effectiveness=1.):
    """Lateral-state feedback for the stowed original V14 configuration.

    At 1.5 m/s the original model's [sway, yaw-rate] linearization is
    A=[[-.4986,-.6574],[-.7680,.04177]], B=[.000234,-.005410] per rudder degree.
    A yaw-acceleration inverse alone loses its feedback derivative on the rudder's
    CY plateau. Feed back both measured sway and yaw rate directly, while the main
    planes retain roll/pitch allocation. Gains are in degrees/(m/s) and degrees/(rad/s),
    scaled inversely with forward water speed. They do not increase actuator limits."""
    x = np.asarray(state, float)
    relative = x[6:9]-rotation_321(*x[3:6]).T@np.asarray(current_n, float)
    rate = float((euler_rate_matrix(*x[3:5])@x[9:12])[2])
    # Course is over ground; the stabilizing sway feedback is through water.
    heading = course-math.atan2(x[7], max(abs(x[6]), .1))
    error = math.remainder(heading-x[5], 2.*math.pi)
    effectiveness=float(np.clip(rudder_effectiveness,.05,1.))
    # Authority depends on water-relative flow. During initial immersion keep
    # the established pitch/heave envelope: a partially wet tail's local
    # derivative alone does not certify a stable sustained turn.
    blockers=[]
    if relative[0] <= .8: blockers.append('等待相对水速超过 0.8 m/s')
    if x[2] <= .65: blockers.append('等待进入 0.65 m 以下的转弯浸深')
    if rudder_effectiveness < .15: blockers.append('等待方向舵有效浸水')
    if abs(x[4]) >= math.radians(5.): blockers.append('等待俯仰恢复至 5° 内')
    if abs(relative[2]) >= .1: blockers.append('等待垂向相对水速恢复至 0.1 m/s 内')
    ready = not blockers
    maximum = effectiveness*math.radians(2.5)*min(1., max(relative[0], 0.)/1.5)
    # A sustained turn builds sway; the slender hull's Munk moment can then
    # exceed the tail's bounded lift. Reduce the reference before that state,
    # instead of waiting for a saturated yaw-acceleration allocation to fail.
    normalized_sway=abs(relative[1])*1.5/max(abs(relative[0]),.3)
    maximum*=float(np.clip((.065-normalized_sway)/.035,.25,1.))
    turn = float(np.clip(.3*error, -maximum, maximum)) if ready else 0.
    scale = 1.5/max(abs(relative[0]), .3)/effectiveness
    rudder = float(np.clip(scale*(243.*(rate-turn)-143.*relative[1]), -20., 20.))
    return rudder, dict(turn_rate_reference_rad_s=turn,
                       turn_rate_limit_rad_s=maximum,
                       rudder_effectiveness=effectiveness,
                       heading_reference_rad=heading,
                       heading_error_rad=error,
                       relative_sway_mps=float(relative[1]),
                       relative_forward_mps=float(relative[0]),
                       turn_status='；'.join(blockers) if blockers else '有舵效，跟踪航迹',
                       turn_reference_enabled=bool(ready))


def limit_start_rpm(target, feedback, dt):
    """V15 reentry: limit increases only, from the slower drive's feedback."""
    actual = min(feedback.propeller_rpm, feedback.fixed_propeller_rpm)
    return min(target, max(0., actual) + 1000.*min(.1, max(0., dt)))


def update_depth_trim(trim, error, down_rate, depth, speed, pitch, dt, recovering):
    """Bound the post-reentry pitch integral to two degrees in either direction."""
    if abs(error) > .2 or speed < 1. or depth < .6 or recovering:
        return 0.
    if abs(down_rate) > .04 or abs(pitch) > math.radians(4.):
        return trim
    limit = math.radians(2.)
    return float(np.clip(trim - .02*error*min(.1, max(0., dt)), -limit, limit))


class FeedbackControl:
    """共用反馈入口，保留跨周期的控制记忆和过渡阶段扰动估计。"""

    def __init__(self, parameters, gains=None, dynamics=state_transition):
        self.parameters=deepcopy(parameters)
        self.dynamics=dynamics
        self.control_heave=True
        self.trace_path=os.environ.get('FOILCRAFT_ALLOCATION_TRACE')
        self.trace_last=-float('inf')
        self.trace_context={}
        self.gains={'speed_acceleration_gain':.5,'speed_acceleration_limit':.6,
                    'depth_kp':.7,'depth_kd':1.6,'yaw_kp':.4,'yaw_kd':1.5,
                    'yaw_reference_rate_gain':1.,'yaw_reference_rate_filter_s':.5,
                    'yaw_reference_rate_limit_rad_s':math.radians(10.)}
        self.gains.update(gains or {})
        self.reset()
        self.cascade_pd = CascadePD(self.parameters)
        self.transition_load = CascadePD(self.parameters)
        self.transition_load_phase = None

    def reset(self):
        if hasattr(self, 'cascade_pd'):
            self.cascade_pd.reset()
        if hasattr(self, 'transition_load'):
            self.transition_load.reset()
            self.transition_load_phase=None
        self.depth_trim_rad=0.
        self.previous_heading_reference=None
        self.filtered_heading_rate=0.
        self.limited_heading_reference=None
        self.limited_course_reference=None
        self.limited_bank_reference=None
        self.auv_recovering=False
        self.auv_recovery_quiet_s=0.

    def heading_reference_rate(self,heading,dt):
        """从连续引导参考估计期望转弯角速度，不读取仿真真值。

        固定航向的期望角速度为零；盘旋参考一直变化，阻尼应针对角速度
        跟踪误差，不能一直把正确的转弯角速度当成扰动压回零。
        跨越 ±pi 时先解包角差，再做低通与限幅；禁用控制时清空记忆。
        """
        if self.previous_heading_reference is None:
            self.previous_heading_reference=float(heading)
            return 0.
        change=math.atan2(math.sin(heading-self.previous_heading_reference),
                          math.cos(heading-self.previous_heading_reference))
        self.previous_heading_reference=float(heading)
        limit=self.gains['yaw_reference_rate_limit_rad_s']
        raw=float(np.clip(change/dt,-limit,limit))
        alpha=dt/(dt+self.gains['yaw_reference_rate_filter_s'])
        self.filtered_heading_rate+=alpha*(raw-self.filtered_heading_rate)
        return self.gains['yaw_reference_rate_gain']*self.filtered_heading_rate

    def compute(self, state, feedback, speed, down, course, dt, **kwargs):
        result = self._compute(state, feedback, speed, down, course, dt, **kwargs)
        self.last_diagnostics = dict(result[3])
        self.last_diagnostics.update(target_speed_mps=float(result[3].get('effective_target_speed_mps',speed)),
            target_down_m=float(down),target_course_rad=float(course),
            controller=result[3].get('controller','model_inverse_pd'),
            target_surfaces_deg=list(result[1]),target_rpm=float(result[0]))
        return result

    def _compute(self,state,feedback,speed,down,course,dt,glide=False,pitch_reference_rad=0.,depth_via_pitch=True,attitude_priority=False,paired_thrust=None,prediction_lead_s=None,pitch_reference_rate_rad_s=0.,takeoff_policy=None):
        """计算一次闭环控制输出。

        参数说明：
        state：12 维艇体状态，依次为 NED 位置、欧拉姿态、艇体线速度和角速度；
        feedback：当前执行器反馈，作为模型反算的工作点，而非假定执行器已到目标；
        speed：目标纵向速度，单位 m/s；down：目标 NED 深度，单位 m；
        course：目标航迹角，单位 rad；
        dt：控制周期，秒；glide：True 表示水翼/滑翔构型，使用滑翔舵通道；
        pitch_reference_rad：目标俯仰角，单位 rad。

        返回推进器目标转速、四片水翼角、舵角及分配诊断信息。
        """
        # 限制单次模型预测的步长，避免异常调度间隔造成不稳定的离散预测。
        measured_state=np.asarray(state,float).copy()
        dt=float(np.clip(dt,.01,.2))
        cfg=self.parameters.get('native_v14',{})
        phase=cfg.get('control_phase','S4' if glide else 'S2')
        auv_tracking=(cfg.get('enable',False) and phase in ('S2','S3','S5') and not glide and depth_via_pitch and not attitude_priority
                      and max(feedback.front_fold_deg,feedback.rear_fold_deg)<10.)
        if not auv_tracking:
            self.auv_recovering=False
            self.auv_recovery_quiet_s=0.
        if (glide and not attitude_priority and cfg.get('foil_feedback_mode') == 'cascade_pd'
                and phase=='S4'):
            result=self.cascade_pd.compute(state,feedback,speed,down,course,dt,pitch_reference_rad,
                paired=True if paired_thrust is None else paired_thrust)
            if self.trace_path and time.monotonic()-self.trace_last>=.2:
                self.trace_last=time.monotonic()
                record={**self.trace_context,'measured_state':measured_state,
                        'actual_surfaces':list(feedback.foil_deg),
                        'target_surfaces':result[1],'rpm':result[0],**result[3]}
                try:
                    with open(self.trace_path,'a') as stream:
                        stream.write(json.dumps(record,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item())+'\n')
                except OSError:self.trace_path=None
            return result
        p=(dict(self.parameters,takeoff=dict(self.parameters['takeoff']),fixed_prop=dict(self.parameters['fixed_prop']))
           if self.parameters.get('native_v14',{}).get('enable',False) else deepcopy(self.parameters))
        if p.get('native_v14',{}).get('enable',False):
            # Predict through the measured-sample/command transport interval
            # using the original model and actual feedback, not the requested
            # next flap angles. Surface wetness changes rapidly with roll.
            state=np.asarray(state,float).copy()
            p['takeoff']['main_foil_total_incidence_deg']=list(feedback.foil_deg)
            p['fixed_prop']['rpm']=feedback.fixed_propeller_rpm
            held=np.array([feedback.front_fold_deg,feedback.rear_fold_deg,
                feedback.propeller_rpm,feedback.rudder_deg,0.,0.,0.,0.,
                feedback.glide_deploy,feedback.glide_rudder_deg,feedback.front_tank_m,feedback.rear_tank_m])
            lead=float(p['native_v14'].get('prediction_lead_s',.04) if prediction_lead_s is None else prediction_lead_s)
            for _ in range(3):
                h=lead/3
                first=self.dynamics(state,held,dt,p,None,False)
                middle=state+first*h/2
                state+=self.dynamics(middle,held,dt,p,None,False)*h
        if auv_tracking:
            p['native_v14']=dict(p['native_v14'],attached_flow_limits_enable=True)
        v15_deployed_takeoff=(cfg.get('model_version')==15 and phase=='S3' and glide)
        if v15_deployed_takeoff or (cfg.get('model_version')==15 and phase=='S5' and glide):
            p['native_v14']=dict(p['native_v14'],attached_flow_limits_enable=True)
        p['prop']['direct_thrust_enable']=False
        p['fixed_prop']['direct_thrust_enable']=False
        p['fixed_prop']['rpm']=feedback.fixed_propeller_rpm
        command=np.zeros(12)
        command[:4]=[feedback.front_fold_deg,feedback.rear_fold_deg,
                     feedback.propeller_rpm,feedback.rudder_deg]
        command[10:]=[feedback.front_tank_m,feedback.rear_tank_m]
        if glide:
            command[8]=float(feedback.glide_deploy)
        rudder_index=9 if glide else 3
        actual=np.r_[np.asarray(feedback.foil_deg),
                     feedback.glide_rudder_deg if glide else feedback.rudder_deg]
        R=rotation_321(*state[3:6]); E=euler_rate_matrix(*state[3:5])
        nu=np.asarray(state[6:]); euler_rate=E@nu[3:]
        # 欧拉角速度变换矩阵随滚转和俯仰变化，因此还要计算其时间导数，
        # 才能正确得到滚转、俯仰和偏航角加速度。
        eps=1e-6
        Ep=euler_rate_matrix(state[3]+eps*euler_rate[0],state[4]+eps*euler_rate[1])
        Em=euler_rate_matrix(state[3]-eps*euler_rate[0],state[4]-eps*euler_rate[1])
        Edot=(Ep-Em)/(2*eps)

        # 用完整 V8 状态转移模型预测某组操纵面/转速下的艇体加速度。
        # a 的前四项是四片水翼角，最后一项是普通舵角或滑翔尾舵角。
        evaluation_cache={}
        def derivative(a,rpm=None):
            p['takeoff']['main_foil_total_incidence_deg']=a[:4].tolist()
            command[rudder_index]=float(a[4])
            command[4:6]=[np.mean(a[:2]),np.mean(a[2:4])]
            command[2]=feedback.propeller_rpm if rpm is None else rpm
            p['fixed_prop']['rpm'] = (feedback.fixed_propeller_rpm if glide or rpm is None else rpm)
            kwargs=({'evaluation_cache':evaluation_cache} if self.dynamics is state_transition else {})
            return self.dynamics(state,command,dt,p,(0.,0.),False,**kwargs)[6:]

        # 将艇体坐标系线/角加速度换算为深度加速度和欧拉角加速度，
        # 使控制目标与深度、横滚、俯仰、航向误差处于同一组输出量中。
        def outputs(a):
            accel=derivative(a)
            down_accel=R[2]@(accel[:3]+np.cross(nu[3:],nu[:3]))
            return np.r_[down_accel,E@accel[3:]+Edot@nu[3:]]

        # LOS 给的是地面/水面上的航迹角；用横向速度修正成期望艏向，
        # 降低侧滑时“艏向正确但航迹仍偏”的影响。
        heading=course-math.atan2(state[7],max(abs(state[6]),.1))
        native=p.get('native_v14',{}).get('enable',False)
        if native:
            if self.limited_course_reference is None:self.limited_course_reference=float(state[5])
            course_change=math.atan2(math.sin(course-self.limited_course_reference),
                                     math.cos(course-self.limited_course_reference))
            course_limit=math.radians(10. if glide else 2.)*dt
            self.limited_course_reference+=float(np.clip(course_change,-course_limit,course_limit))
            heading=self.limited_course_reference-math.atan2(state[7],max(abs(state[6]),.1))
            if self.limited_heading_reference is None:self.limited_heading_reference=float(state[5])
            change=math.atan2(math.sin(heading-self.limited_heading_reference),math.cos(heading-self.limited_heading_reference))
            heading_limit=math.radians(10. if glide else 2.)*dt
            self.limited_heading_reference+=float(np.clip(change,-heading_limit,heading_limit))
            heading=self.limited_heading_reference
            if not glide and depth_via_pitch:
                # At low AUV speed the planes cannot independently create the
                # requested heave and hold zero pitch. Guide depth through a
                # bounded dive angle while retaining vertical damping.
                down_velocity=R[2]@nu[:3]
                trim = 0.
                if auv_tracking and phase == 'S2' and cfg.get('reentry_depth_trim', False):
                    # Slow, bounded trim only after immersion and speed capture.
                    # Do not integrate the dive transient, excessive pitch,
                    # stale feedback, or a large change of depth reference.
                    self.depth_trim_rad = update_depth_trim(
                        self.depth_trim_rad, down-state[2], down_velocity, state[2],
                        state[6], state[4], dt, self.auv_recovering)
                    trim = self.depth_trim_rad
                pitch_reference_rad=float(np.clip(-.25*(down-state[2])+.4*down_velocity+trim,
                    -math.radians(8),math.radians(8)))
        # Feedforward is the commanded course rotation, not the derivative
        # of a heading corrected by measured sideslip. Feeding measured sway
        # through this derivative created a growing lateral mode at deployment.
        heading_rate=self.heading_reference_rate(self.limited_course_reference if native else heading,dt)
        yaw_error=math.atan2(math.sin(state[5]-heading),math.cos(state[5]-heading))
        # 生成期望加速度：深度用位置误差和垂向速度阻尼；横滚/俯仰/偏航
        # 用角度误差和角速度阻尼。符号按 NED 深度及模型坐标约定定义。
        desired=np.array([self.gains['depth_kp']*(down-state[2])-self.gains['depth_kd']*(R[2]@nu[:3]),
                          -.8*state[3]-2.5*euler_rate[0],
                          -(state[4]-float(pitch_reference_rad))-2.5*(euler_rate[1]-pitch_reference_rate_rad_s),
                          -self.gains['yaw_kp']*yaw_error-self.gains['yaw_kd']*(euler_rate[2]-heading_rate)])
        desired=np.clip(desired,[-2.,-.8,-.8,-.8],[2.,.8,.8,.8])
        if p.get('native_v14',{}).get('enable',False):
            from .control_allocation import allocate,speed_rpm
            actual6=np.r_[np.asarray(feedback.foil_deg),feedback.rudder_deg,feedback.glide_rudder_deg]
            command[3]=feedback.rudder_deg;command[9]=feedback.glide_rudder_deg
            load=np.zeros(4)
            observe_transition=(cfg.get('model_version')==15 and phase in ('S3','S5') and glide)
            if self.transition_load_phase!=(phase if observe_transition else None):
                self.transition_load.reset()
                self.transition_load_phase=phase if observe_transition else None
            if observe_transition:
                p['takeoff']['main_foil_total_incidence_deg']=list(feedback.foil_deg)
                nominal=self.dynamics(measured_state,command,dt,p,None,False)
                load=self.transition_load.update_load(measured_state,nominal,dt)
            weights=(2.,4.,3.,2.) if glide else (.05,12.,5.,100.)
            if not glide:
                desired[1]=-6.*state[3]-4.*euler_rate[0]
            auv_rudder=None
            if auv_tracking:
                relative=nu[:3]-R.T@np.asarray(p['env']['current_n'])
                tail=p['rudder']
                axis=np.asarray(tail['axis_b'],float)
                axis/=np.linalg.norm(axis)
                chord=np.asarray(tail['chord0_b'],float)
                normal=np.cross(axis,chord)
                flow=relative+np.cross(nu[3:],tail['position_b'])
                center=float(np.clip(math.degrees(math.atan2(flow@normal,flow@chord)),-19.5,19.5))
                minus=actual.copy();plus=actual.copy()
                minus[4]=center-.25;plus[4]=center+.25
                yaw_gain=float((E@(derivative(plus)[3:]-derivative(minus)[3:]))[2]/.5)
                reference_gain=.00541*(max(abs(relative[0]),.3)/1.5)**2
                effectiveness=min(1.,abs(yaw_gain)/reference_gain)
                auv_rudder,lateral_diag=lateral_reference(state,course,p['env']['current_n'],effectiveness)
                if speed>0. and abs(lateral_diag['heading_error_rad'])>math.radians(1.):
                    # A requested low cruise speed is not a command to turn
                    # without steerage. Acquire forward water flow for the
                    # bend, including following-current compensation.
                    current_forward=float((R.T@np.asarray(p['env']['current_n']))[0])
                    speed=max(speed,current_forward+1.2)
                lateral_diag['effective_target_speed_mps']=float(speed)
                # Bounded tail authority rises with flow faster than the
                # destabilizing hull sway moment. Restore flow briefly while
                # deferring the commanded turn, then return to route speed.
                if speed<=0.:
                    self.auv_recovering=False
                    self.auv_recovery_quiet_s=0.
                if cfg.get('auv_flow_recovery_enable',True) and speed>0.:
                    beta=abs(math.atan2(relative[1],max(relative[0],.3)))
                    danger=beta>math.radians(6.) or abs(euler_rate[2])>math.radians(8.)
                    if danger:self.auv_recovering=True;self.auv_recovery_quiet_s=0.
                    elif self.auv_recovering:
                        quiet=beta<math.radians(2.) and abs(euler_rate[2])<math.radians(2.)
                        self.auv_recovery_quiet_s=self.auv_recovery_quiet_s+dt if quiet else 0.
                        if self.auv_recovery_quiet_s>=1.:self.auv_recovering=False
                    if self.auv_recovering:
                        # A persistent current keeps applying sway while an
                        # impulse decays. Preserve extra flow reserve for that
                        # measured load, within the existing propulsion range.
                        if phase == 'S3' and takeoff_policy is not None:
                            speed=takeoff_policy.recovery_speed(speed,p['env']['current_n'])
                        else:
                            reserve=min(6.,max(3.5,30.*float(np.linalg.norm(p['env']['current_n']))))
                            speed=max(speed,reserve)
                        auv_rudder,lateral_diag=lateral_reference(state,
                            state[5]+math.atan2(state[7],max(abs(state[6]),.1)),
                            p['env']['current_n'],effectiveness)
                        lateral_diag['turn_status']='短时增速恢复舵效，暂缓航点转弯'
                    lateral_diag['flow_recovery_active']=self.auv_recovering
                    lateral_diag['effective_target_speed_mps']=float(speed)
                turn=lateral_diag['turn_rate_reference_rad_s']
                desired[3]=float(np.clip(2.*(turn-euler_rate[2]),-.04,.04))
                weights=(.05,12.,5.,0.)

            if glide:
                # With both rudders dry/disabled, flap yaw and roll columns
                # are nearly dependent. Do not demand opposing saturated wing
                # pairs to yaw while insisting on zero bank. A bounded bank
                # reference supplies the turn's lateral force instead.
                turn_rate=float(np.clip(2.*heading_rate-.6*yaw_error,-math.radians(8),math.radians(8)))
                bank=float(np.clip(math.atan2(max(state[6],0.)*turn_rate,9.81),-math.radians(8),math.radians(8)))
                if self.limited_bank_reference is None:
                    self.limited_bank_reference=float(state[3])
                bank_step=float(np.clip(bank-self.limited_bank_reference,
                    -math.radians(4.)*dt,math.radians(4.)*dt))
                self.limited_bank_reference+=bank_step
                bank=self.limited_bank_reference
                bank_rate=bank_step/dt
                desired[0]=float(np.clip(.4*(down-state[2])-2.8*(R[2]@nu[:3]),-1.5,1.5))
                desired[1]=10.*(bank-state[3])-6.*(euler_rate[0]-bank_rate)
                desired[3]=float(np.clip(1.5*(turn_rate-euler_rate[2]),-.3,.3))
                # During unfolding both wing geometry and lateral authority
                # differ from the flying configuration. Retain yaw damping;
                # blend toward coordinated bank only near full deployment.
                deployed=float(np.clip((min(feedback.front_fold_deg,feedback.rear_fold_deg)-35.)/15.,0.,1.))
                desired[1]=(1.-deployed)*(-6.*state[3]-4.*euler_rate[0])+deployed*desired[1]
                direct_yaw=float(np.clip(-2.*yaw_error-3.*euler_rate[2],-.8,.8))
                desired[3]=(1.-deployed)*direct_yaw+deployed*desired[3]
                weights=(.1+2.9*deployed,12.,5.,2.*(1.-deployed)+.1*deployed)
                if attitude_priority:
                    desired[2]=float(np.clip(4.*(float(pitch_reference_rad)-state[4])
                        -8.*(euler_rate[1]-pitch_reference_rate_rad_s),-.8,.8))
                    weights=(.3,12.,100.,100.)
                if v15_deployed_takeoff:
                    relative=nu[:3]-R.T@np.asarray(p['env']['current_n'])
                    policy=takeoff_policy or DeploymentController
                    weights=policy.attitude(desired,state,euler_rate,pitch_reference_rad,yaw_error,relative)
            surface_rate = 90. if auv_tracking else 15.
            if v15_deployed_takeoff:
                surface_rate = (takeoff_policy or DeploymentController).deployed_rate_deg_s
            angles,diag=allocate(state,command,p,actual6,desired-load,dt,weights=weights,
                # The transitioning inverse loop retains its validated
                # reference slew; the flight cascade uses the faster servos.
                rate=min(surface_rate,
                         float(p['native_v14'].get('surface_rate_deg_s',90.))),
                rudder_rate=min(90. if auv_tracking else 60.,float(p['native_v14'].get('surface_rate_deg_s',90.))),
                rudder_target=auv_rudder,
                regularization=.01 if glide else .0001)
            if observe_transition:
                diag['achieved_acceleration']+=load
                diag['desired_acceleration']=desired
                diag['allocation_residual']=diag['achieved_acceleration']-desired
                diag['load_estimate']=load
            p['takeoff']['main_foil_total_incidence_deg']=angles[:4].tolist()
            command[3]=angles[4];command[9]=angles[5]
            target_accel=float(np.clip(self.gains['speed_acceleration_gain']*(speed-state[6]),
                -self.gains['speed_acceleration_limit'],self.gains['speed_acceleration_limit']))
            if auv_tracking and self.auv_recovering:
                target_accel=float(np.clip(2.*(speed-state[6]),-.6,2.5))
            rpm=speed_rpm(state,command,p,dt,target_accel,minimum=p['prop']['rpm_min'] if auv_tracking else 0.,maximum=p['prop']['rpm_max'],paired=True if paired_thrust is None else paired_thrust)
            if auv_tracking and phase == 'S2' and cfg.get('reentry_start_slew',False):
                diag['inverse_rpm'] = rpm
                rpm = limit_start_rpm(rpm, feedback, dt)
            if auv_tracking and phase == 'S2' and cfg.get('reentry_depth_trim',False):
                diag['depth_trim_rad'] = self.depth_trim_rad
            diag['main_rudder_deg']=float(angles[4]);diag['glide_rudder_deg']=float(angles[5])
            diag['heading_reference_rate_rad_s']=heading_rate
            if auv_tracking:
                diag.update(lateral_diag,controller='auv_lateral_pd',
                    rudder_control='measured_sway_yaw_rate',
                    integral_enabled='depth_trim_rad' in diag)
                heading=lateral_diag['heading_reference_rad']
            if self.trace_path and time.monotonic()-self.trace_last>=.2:
                self.trace_last=time.monotonic()
                record={**self.trace_context,'measured_state':measured_state,'predicted_state':state,
                    'model_current_n_mps':p['env']['current_n'],
                    'dvl_current_valid':p['native_v14'].get('dvl_current_valid',False),
                    'actual_surfaces':actual6,'target_surfaces':angles,'rpm':rpm,
                    'feedback_propeller_rpm':feedback.propeller_rpm,
                    'feedback_fixed_propeller_rpm':feedback.fixed_propeller_rpm,
                    'target_speed':speed,'target_down':down,'target_course':course,
                    'target_pitch':pitch_reference_rad,'limited_heading':heading,'dt':dt,
                    'glide':glide,'water_m3':p.get('drainage',{}).get('volumes_m3'),
                    'air_estimate_m3':p['native_v14'].get('air_content_m3'),**diag}
                try:
                    with open(self.trace_path,'a') as stream:
                        stream.write(json.dumps(record,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item())+'\n')
                except OSError:
                    self.trace_path=None  # Diagnostic I/O cannot stop control.
            diag['target_heading_rad'] = float(heading)
            return rpm,angles[:4].tolist(),float(angles[5] if glide else angles[4]),diag
        # 操纵面物理限位。先在当前反馈角附近线性化动力学，再求一个有界
        # 最小二乘修正量；权重决定深度和各姿态通道的相对优先级。
        lower=np.array([p['hydro'][side]['total_incidence_min_deg']
                        for side in ('front','front','rear','rear')]+[-20.],float)
        upper=np.array([p['hydro'][side]['total_incidence_max_deg']
                        for side in ('front','front','rear','rear')]+[20.],float)
        if not np.isfinite(np.r_[lower,upper]).all() or np.any(lower>=upper):
            raise ValueError('Invalid configured actuator limits')
        a0=np.clip(actual,lower,upper)
        base=outputs(a0)
        J=np.empty((4,5))
        for i in range(5):
            a=a0.copy(); step=.5 if a0[i]<=upper[i]-.5 else -.5
            a[i]+=step; J[:,i]=(outputs(a)-base)/step
        weights=np.sqrt([2. if self.control_heave else 0.,3.,2.,2.])
        matrix=np.vstack([weights[:,None]*J,.005*np.eye(5)])
        rhs=np.r_[weights*(desired-base),np.zeros(5)]
        fit=lsq_linear(matrix,rhs,bounds=(lower-a0-1e-10,upper-a0+1e-10),tol=1e-7,max_iter=30)
        a=np.clip(a0+fit.x,lower,upper)
        if glide:
            # 保留起滑阶段使用的左右水翼横滚控制能力；并将本周期目标限制在
            # 执行器可到达的范围内，使局部模型预测与实际下发角度一致。
            roll_bias=np.clip(-8.*state[3]-3.*euler_rate[0],-6.,6.)
            a[:4] += np.array([.5,-.5,.5,-.5])*roll_bias
        a=np.clip(a0+np.clip(a-a0,-15.*dt,15.*dt),lower,upper)
        # 速度通道单独求解：通过 V8 推进器模型求出能产生目标纵向加速度的
        # 转速，避免简单高增益转速环与电机的有限加速能力相互冲突。
        target_accel=float(np.clip(self.gains['speed_acceleration_gain']*(speed-state[6]),
                                   -self.gains['speed_acceleration_limit'],self.gains['speed_acceleration_limit']))
        lo,hi=float(p['prop']['rpm_min']),float(p['prop']['rpm_max'])
        def residual(rpm): return float(derivative(a0,rpm)[0]-target_accel)
        flo,fhi=residual(lo),residual(hi)
        rpm=lo if flo>=0 else (hi if fhi<=0 else float(brentq(residual,lo,hi,xtol=1.,maxiter=30)))
        if not np.isfinite(a).all() or not math.isfinite(rpm):
            raise ValueError('Nonfinite control allocation')
        achieved=outputs(a)
        diag={'desired_acceleration':desired,'achieved_acceleration':achieved,
              'allocation_residual':achieved-desired,'solver_success':bool(fit.success),
              'target_heading_rad':float(heading),'heading_reference_rate_rad_s':heading_rate}
        return rpm,a[:4].tolist(),float(a[4]),diag
