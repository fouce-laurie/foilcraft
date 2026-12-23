"""S3 起滑。由 TakeoffRun 管理一次转换，按阶段选择进场、展翼或出水控制策略。"""
import math
import numpy as np
from dataclasses import dataclass
from .state_processing import foil_depths, foil_height_reference
from copy import deepcopy
from scipy.optimize import lsq_linear
from auv14.dynamics import state_transition
from auv14.geometry import geometry_state
from auv14.parameters import default_parameters
from auv14.rigid_body import rotation_321, euler_rate_matrix


# 第一部分　进场、展翼、出水三种控制策略
class _TakeoffPolicy:
    """各阶段共用的默认控制律。保留原恢复速度曲线，便于独立整定。"""

    deployed_rate_deg_s = 45.

    @staticmethod
    def recovery_speed(speed, current):
        reserve = min(6., max(3.5, 30. * float(np.linalg.norm(current))))
        return max(speed, reserve)

    @staticmethod
    def attitude(desired, state, euler_rate, pitch, yaw_error, relative):
        # 保持原有 V15 展翼后的横滚、俯仰、偏航目标和分配权重。
        desired[1] = float(np.clip(-10.*state[3] - 7.*euler_rate[0], -.8, .8))
        desired[2] = float(np.clip(3.*(float(pitch)-state[4]) - 5.*euler_rate[1], -.8, .8))
        sideslip = math.atan2(relative[1], max(relative[0], .3))
        desired[3] = float(np.clip(-2.*yaw_error - 5.*euler_rate[2] + 4.*sideslip, -.8, .8))
        return (1.2, 24., 10., 6.)

    @classmethod
    def compute(cls, inverse, state, feedback, diag, course, dt, deployed, pitch, draining):
        speed = cls.speed_reference(diag)
        rpm, foils, rudder, allocation = inverse.compute(
            state, feedback, speed, float(diag['depth_reference']), course, dt,
            glide=deployed, pitch_reference_rad=pitch, takeoff_policy=cls)
        if deployed and draining and inverse.parameters['native_v14'].get('model_version') == 15:
            rpm = float(np.clip(rpm + 350.*(speed-state[6]), 0., inverse.parameters['prop']['rpm_max']))
        return rpm, foils, rudder, allocation


class EntryController(_TakeoffPolicy):
    """预排水和低速进场。"""

    @classmethod
    def compute(cls, inverse, state, feedback, speed, depth, course, dt):
        return inverse.compute(state, feedback, speed, depth, course, dt,
                               takeoff_policy=cls)


class DeploymentController(_TakeoffPolicy):
    """阶段 1–3 加速、展翼、配平。阶段 3 允许原生翼面反算提前接管。"""

    @staticmethod
    def lower_propellers(state, feedback):
        return state[6] >= 3.5 and min(feedback.front_fold_deg, feedback.rear_fold_deg) >= 10.

    @staticmethod
    def speed_reference(diag):
        return float(diag['speed_reference']) + (.5 if int(diag['stage']) == 1 else 0.)


class EmergenceController(_TakeoffPolicy):
    """阶段 4–5 升力转移与交接。排水未完成时限制上升并修正俯仰。"""

    @staticmethod
    def speed_reference(diag):
        return float(diag['speed_reference'])

    @staticmethod
    def drain_targets(down, surface, pitch, ballast):
        # 调度器在阶段切换之前也会请求目标，沿用实测展翼角门限。
        fraction = sum(ballast.water_volume_m3) / sum(ballast.capacity_m3)
        pitch -= math.radians(4.) * float(np.clip(1.-fraction, 0., 1.))
        return max(down, .12), max(surface, .12), pitch


def scheduled_controller(stage):
    return EmergenceController if int(stage) >= 4 else DeploymentController


# 第二部分　进场门限、控制权交接与单次起滑的状态记忆
def s3_entry_blockers(state, feedback, course, parameters, staging_depth, tank_neutral):
    """列出进入起滑程序前尚未满足的稳定条件，供状态机与运行状态显示。"""
    # 允许少量纵向漂移，由限幅速度控制器制动。旧的 0.5 m/s 门限会让
    # Stonefish 水面配平状态下的状态机一直停留在 S3。
    current=parameters.get('env',{}).get('current_n',[0.,0.,0.])
    relative=np.asarray(state[6:9])-rotation_321(*state[3:6]).T@np.asarray(current)
    limits=(('roll_deg',abs(math.degrees(state[3])),5.),
            ('pitch_deg',abs(math.degrees(state[4])),5.),
            ('surge_mps',abs(relative[0]),2.),('sway_mps',abs(relative[1]),.1),
            ('heave_mps',abs(relative[2]),.2),
            ('angular_rate_rps',float(np.max(np.abs(state[9:12]))),.1),
            ('staging_depth_error_m',abs(state[2]-staging_depth),.15),
            ('front_fold',abs(feedback.front_fold_deg),2.),
            ('rear_fold',abs(feedback.rear_fold_deg),2.),
            ('front_tank',abs(feedback.front_tank_m-tank_neutral[0]),.01),
            ('rear_tank',abs(feedback.rear_tank_m-tank_neutral[1]),.01))
    blockers=[f'{name}={value:.3f}>{limit:.3f}' for name,value,limit in limits
              if value>limit]
    if course is not None:
        actual_course=state[5]+math.atan2(state[7],max(abs(state[6]),.1))
        heading_error=abs(math.degrees(math.atan2(math.sin(actual_course-course),math.cos(actual_course-course))))
        if heading_error>5.:blockers.append(f'course_error_deg={heading_error:.3f}>5.000')
    return blockers

def native_takeoff_glide(stage, state, feedback, options, identity, latched):
    # This is a one-way allocation/propulsion handoff within an authorized
    # S3 transition. A speed dip must not toggle the allocation geometry.
    speed_gate=min(8.5,.85*options['post_takeoff_speed_target'])
    if (stage>=3 and state[6]>=speed_gate and
            min(feedback.front_fold_deg,feedback.rear_fold_deg)>45.):
        latched=identity
    return latched

def takeoff_surface_depth_reference(state, feedback, parameters, start_depth, fold_deg, options):
    """升力逐步转移前，保持进入 S3 时记录的稳定深度。"""
    if (parameters.get('native_v14',{}).get('model_version')==15
            and feedback is not None and start_depth is not None
            and min(feedback.front_fold_deg,feedback.rear_fold_deg)<fold_deg-2.):
        # Keep the hull and wings wet through deployment. The V15 drain
        # jets and emerging hull otherwise consume pitch authority before
        # the larger rear wing reaches its working position.
        return float(start_depth)
    if parameters.get('native_v14',{}).get('enable',False) and feedback is not None and min(feedback.front_fold_deg,feedback.rear_fold_deg)>10.:
        # A drained hull cannot remain at its floating draft while the
        # deployed wings build lift. Move the deployment reference with
        # measured geometry, retaining deeper foils than final flight.
        down,_=foil_height_reference(feedback.front_fold_deg,feedback.rear_fold_deg,
            parameters,options['drain_foil_immersion_m'])
        return max(float(down),float(state[2])-.10)
    if start_depth is not None:
        return float(start_depth)
    return float(state[2])


@dataclass
class TakeoffRun:
    started: float | None = None
    start_depth: float | None = None
    entry_since: float | None = None
    drain_hold: tuple | None = None
    glide_id: str | None = None
    memory: dict | None = None
    open_loop_reference: dict | None = None

    def entry(self, command, inverse, state, feedback, now, dt, course, *,
              pre_drain, staging_speed, staging_depth, tank_neutral):
        """预排水或连续稳定等待期间保持水下闭环，允许加速时返回 None。"""
        if self.started is not None:
            return None
        if pre_drain:
            if self.drain_hold is None:
                self.drain_hold = (max(0., float(state[6])), float(state[2]), float(state[5]))
            targets = self.drain_hold
            reason = 'S3 draining front/rear chambers under AUV depth/speed hold'
        else:
            blockers = s3_entry_blockers(state, feedback, course, inverse.parameters,
                                         staging_depth, tank_neutral)
            if blockers:
                self.entry_since = None
            elif self.entry_since is None:
                self.entry_since = now
            if self.entry_since is not None and now - self.entry_since >= 3.:
                self.started = now
                self.start_depth = float(state[2])
                self.entry_since = None
                return None
            targets = (staging_speed, staging_depth, course)
            reason = 'S3 waiting for stable AUV takeoff entry conditions'
            if blockers:
                reason += ': ' + ', '.join(blockers)

        rpm, foils, rudder, allocation = EntryController.compute(
            inverse, state, feedback, *targets, dt)
        command.enabled = True
        command.propeller_rpm = command.fixed_propeller_rpm = float(rpm)
        command.foil_deg = [float(v) for v in foils]
        command.front_fold_deg = command.rear_fold_deg = 0.
        if pre_drain:
            command.rudder_deg = float(rudder)
        else:
            command.rudder_deg = float(allocation.get('main_rudder_deg', rudder))
            command.glide_rudder_deg = float(allocation.get('glide_rudder_deg', 0.))
            command.front_tank_m, command.rear_tank_m = tank_neutral
        return reason

    def advance(self, command, inverse, state, feedback, now, dt, takeoff_course, *,
                takeoff_guidance_ok, transition_id, options, fold_deg, immersion,
                draining, ballast):
        """用实测执行器位置更新调度记忆，并调用相应阶段的控制策略。"""
        self.open_loop_reference = None
        takeoff_memory=dict(self.memory or {})
        takeoff_memory.update(rpm=feedback.propeller_rpm,
            fixed_rpm=feedback.fixed_propeller_rpm,
            fold=.5*(feedback.front_fold_deg+feedback.rear_fold_deg),
            foil_deg=np.asarray(feedback.foil_deg,dtype=float),
            rudder_deg=feedback.glide_rudder_deg,
            main_rudder_deg=feedback.rudder_deg)
        reference=float(takeoff_memory.get('yaw_reference',takeoff_course))
        if takeoff_guidance_ok:
            error=math.atan2(math.sin(takeoff_course-reference),
                             math.cos(takeoff_course-reference))
            reference+=float(np.clip(error,-math.radians(5.)*dt,
                                     math.radians(5.)*dt))
        takeoff_memory['yaw_reference']=reference
        self.memory=takeoff_memory
        target_immersion=immersion
        v15=inverse.parameters['native_v14'].get('model_version')==15
        if draining:
            # Clear the hull/vents while retaining ample wing
            # immersion. Losing tens of kilograms of water at the
            # final 20 cm flying height caused lift overshoot and
            # front-wing emergence. Finish draining before that lift.
            target_immersion=max(target_immersion,
                options['drain_foil_immersion_m'])
        target_down,target_pitch=foil_height_reference(fold_deg,fold_deg,inverse.parameters,target_immersion)
        surface_depth=takeoff_surface_depth_reference(
            state, feedback, inverse.parameters, self.start_depth, fold_deg, options)
        if draining and v15 and min(feedback.front_fold_deg,feedback.rear_fold_deg)>=48.:
            # Hold at the vent-emergence depth while V15's pumps
            # drain the connected cabin. Delay the last climb
            # until the measured residual water is below the gate.
            target_down,surface_depth,target_pitch=EmergenceController.drain_targets(
                target_down,surface_depth,target_pitch,ballast)
        takeoff_options={**options,
                         'surface_depth':surface_depth,
                         'flight_depth':target_down,
                         'pitch_reference_rad':target_pitch,
                         'external_surface_control':inverse.parameters.get('native_v14',{}).get('enable',False)}
        command_vector,self.memory,diag,_=takeoff_open_loop_command(
            state,(0.,0.),now-self.started,dt,self.memory,
            inverse.parameters,{'staged_takeoff_enable':True,**takeoff_options})
        command.enabled=True
        command.propeller_rpm=float(command_vector[2])
        command.fixed_propeller_rpm=float(self.memory['fixed_rpm'])
        command.front_fold_deg=float(command_vector[0])
        command.rear_fold_deg=float(command_vector[1])
        command.foil_deg=[float(x) for x in self.memory['foil_deg']]
        command.rudder_deg=float(command_vector[3])
        command.glide_deploy=float(command_vector[8])
        command.glide_rudder_deg=float(command_vector[9])
        if takeoff_options['external_surface_control']:
            self.glide_id = native_takeoff_glide(
                int(diag['stage']), state, feedback, options, transition_id, self.glide_id)
            deployed = bool(self.glide_id and self.glide_id == transition_id)
            policy=scheduled_controller(diag['stage'])
            rpm,foils,rudder,allocation=policy.compute(
                inverse,state,feedback,diag,takeoff_course,dt,
                deployed,target_pitch,draining)
            command.propeller_rpm=float(rpm);command.foil_deg=foils
            command.fixed_propeller_rpm=float(rpm)
            command.rudder_deg=allocation['main_rudder_deg']
            command.glide_rudder_deg=allocation['glide_rudder_deg']
            self.memory.update(rpm=float(rpm),fixed_rpm=command.fixed_propeller_rpm,foil_deg=np.asarray(foils),
                rudder_deg=command.glide_rudder_deg,main_rudder_deg=command.rudder_deg)
        else:
            self.open_loop_reference = dict(target_speed_mps=diag['speed_reference'],
                target_down_m=diag['depth_reference'], target_heading_rad=self.memory['yaw_reference'])
        return diag

    def ready_for_cruise(self, state, feedback, parameters, immersion, speed_target):
        """公共安全、排水和连续保持时间由节点核验。"""
        if not self.memory or self.memory['stage'] < 5:
            return False
        depths = foil_depths(state, feedback.front_fold_deg, feedback.rear_fold_deg, parameters)
        return bool(np.max(np.abs(depths - immersion)) < .12 and state[6] >= speed_target
                    and self.memory['lift_transfer_progress'] >= 1.)


# 第三部分　五阶段参考生成。原生模式通过 TakeoffRun.advance 调用反馈控制。
def takeoff_open_loop_command(state,ballast,t,dt,previous=None,params=None,options=None):
    """水翼起滑控制：五阶段转速/展开调度 + 状态反馈操纵面分配。

    五个阶段的含义：
    1. 加速：水翼保持收拢，达到阶段退出速度且满足最短时间后进入展开；
    2. 展开：按设定时间逐渐展开水翼，保持升力转移比例为零；
    3. 配平等待：水翼已展开，等待俯仰角和俯仰角速度稳定；
    4. 升力转移：逐步把深度参考从水面配平位置移向飞行深度，并检查翼浸深；
    5. 水翼巡航：以平滑转速曲线加速到巡航速度，持续闭环保持深度和姿态。

    阶段计时和进度保存在 previous 中。external_surface_control 启用时，
    这里只生成参考并保持实测舵角。其余分支供独立回放使用。
    函数返回执行器命令、下一周期记忆、诊断量及模型参数。
    """
    o={'speed_target':5.,
       'surface_depth':.15,
       'flight_depth':-.90,
       'rpm_hold_time':.5,
       'rpm_stage1':2800.,
       'rpm_stage2':4000.,
       'rpm_cruise':2810.,
       'rpm_boost':3600.,
       'rpm_stage1_u':2.,
       'rpm_stage2_u':4.2,
       'speed_boost_band':.2,
       'rpm_rate':300.,
       'fold_min_deg':0.,
       'fold_max_deg':55.,
       'fold_rate_deg_s':12.,
       'deploy_u0':2.2,
       'deploy_u1':3.5,
       'liftoff_u0':3.5,
       'liftoff_u1':4.8,
       'allocation_speed_min':.5,
       'allocation_deploy_min':0.,
       'incidence_min_deg':-12.,
       'incidence_max_deg':12.,
       'incidence_rate_deg_s':15.,
       'rudder_limit_deg':20.,
       'rudder_rate_deg_s':15.,
       'linearization_delta_deg':1.,
       'pitch_reference_rad':np.deg2rad(1),
       'depth_position_gain':.9,
       'depth_rate_gain':1.6,
       'roll_position_gain':1.8,
       'roll_rate_gain':2.8,
       'pitch_position_gain':1.5,
       'pitch_rate_gain':2.5,
       'yaw_position_gain':.15,
       'yaw_rate_gain':1.5,
       'heave_accel_limit':1.8,
       'angular_accel_limit':.8,
       'allocation_weights':[2.,4.,3.,2.],
       'regularization':2e-4,
       'command_regularization':2e-3,
       'symmetric_takeoff_allocation':False,
       'thrust_scale':2.6,
       'thrust_limit_N':2200.,
       'strut_CD_axial':.08,
       'strut_CD_cross':.1,
       'motor_CD':.12,
       'progress_latch_enable':True,
       'staged_takeoff_enable':True,
       'takeoff_speed_target':5.,
       'post_takeoff_speed_target':6.2,
       'stage1_exit_speed':4.35,
       'stage1_min_time':8.,
       'deploy_duration':18.,
       'trim_hold_time':3.,
       'trim_pitch_gate_deg':4.,
       'trim_pitch_rate_gate':.1,
       'lift_duration':16.,
       'foil_depth_gate_m':.12,
       'foil_target_immersion_m':.35,
       'post_acceleration_duration':14.,
       'rpm_acceleration':4800.,
       'rpm_deployment':6000.,
       'rpm_trim':6000.,
       'rpm_liftoff':6000.,
       'rpm_post_takeoff':6200.,
       'rpm_speed_gain':350.,
       'thrust_limit_acceleration_N':556.,
       'thrust_limit_deployment_N':320.,
       'thrust_limit_trim_N':300.,
       'thrust_limit_liftoff_N':320.,
       'thrust_limit_post_takeoff_N':556.,
       'fixed_tail_auto_enable':True,
       'fixed_tail_rpm_rate':300.,
       'fixed_tail_speed_gain':0.,
       'fixed_tail_stage_rpm':[2500.,3500.,3500.,4000.,0.]}
    o.update(options or {})
    o.setdefault('progress_min_speed',7.5)
    o.setdefault('deployment_pitch_gate_deg',2.5)
    o.setdefault('deployment_pitch_rate_gate_rad_s',np.deg2rad(2.0))
    if not options or 'foil_target_immersion_m' not in options:
        o['foil_target_immersion_m']=.20
    P=deepcopy(default_parameters() if params is None else params); x=np.asarray(state,float).reshape(12);b=np.asarray(ballast,float).reshape(2)
    if P.get('native_v14',{}).get('enable',False):
        from .control_allocation import limits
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
        from .control_allocation import allocate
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
