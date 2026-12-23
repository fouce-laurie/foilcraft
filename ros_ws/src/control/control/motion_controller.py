"""主运动控制节点：航迹参考 -> 状态反馈 -> 执行器命令与模态切换。

本节点承接任务/引导层与执行器接口层。它不决定任务航点，也不直接驱动
电机硬件；其职责是：

* 接收当前主模态、导航融合状态、LOS 引导参考和执行器实测反馈；
* 在 AUV 模态调用反馈控制器；
* 在起滑/水翼模态运行分阶段起滑控制及水翼状态反馈；
* 在入水/出水转换期间执行专用控制，并依据反馈门限确认转换完成；
* 当导航、模态授权、控制参考或执行器反馈失效时，下发禁用命令；
* 将推进器、舵、水翼、折叠机构和压载舱目标通过类型化 ROS 消息下发。

主要状态约定：S2=AUV 航行，S3=AUV 起滑/展开水翼，S4=水翼航行，
S5=水翼回收并转入 AUV，S6=紧急停止。控制是否启用由参数及安全状态共同决定。
"""
import math
from copy import deepcopy
import time
from pathlib import Path
import numpy as np
import rclpy
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Vector3Stamped
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String, Bool
from auv14.rigid_body import rotation_321
from auv14.geometry import geometry_state, mass_properties
from vehicle_interfaces.srv import SetLosGuidance
from vehicle_interfaces.msg import (ActuatorCommand, ActuatorFeedback, SafetyCommand,
    ModeState, ModeTransitionRequest, ModeTransitionResult, NavigationStatus, BallastCommand, BallastState)
from auv14.providers import load_model_parameters, model_functions
from auv14.control import takeoff_open_loop_command
from .ballast_control import TakeoffDrainGate
from .feedback_control import FeedbackControl
from .takeoff_controller import EntryController, EmergenceController, scheduled_controller
from .foil_height import foil_depths, foil_height_reference
from .native_reentry import NativeReentry
from .native_standby import NativeStandby
from .current_feedback import CurrentFeedback


def euler(q):
    """把 ROS 四元数转换为滚转、俯仰、偏航角（单位：弧度）。"""
    a=np.array([q.x,q.y,q.z,q.w],float); norm=np.linalg.norm(a)
    if not np.isfinite(a).all() or norm<1e-9: raise ValueError('Invalid attitude')
    x,y,z,w=a/norm
    return [math.atan2(2*(w*x+y*z),1-2*(x*x+y*y)),
            math.asin(np.clip(2*(w*y-z*x),-1,1)),
            math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))]


class MotionController(Node):
    """根据模态选择控制律，并管理 S3->S4、S5->S2 转换握手。"""

    def __init__(self):
        super().__init__('motion_controller')
        self.declare_parameter('enable_control',False)
        self.declare_parameter('enable_foil_control',False)
        self.declare_parameter('drainage_enabled',False)
        self.declare_parameter('takeoff_require_drain_before_acceleration',True)
        self.declare_parameter('takeoff_drain_min_fold_deg',0.)
        self.declare_parameter('takeoff_drain_min_speed_mps',0.)
        self.declare_parameter('takeoff_staging_speed_mps',1.5)
        self.declare_parameter('auv_handoff_depth_m',1.0)
        self.declare_parameter('reentry_flying_speed_mps',10.)
        self.declare_parameter('reentry_minimum_water_fraction',.99)
        self.declare_parameter('reentry_prediction_lead_s',.08)
        self.declare_parameter('reentry_fold_rate_deg_s',3.)
        self.declare_parameter('standby_deceleration_mps2',.1)
        self.declare_parameter('ballast_depth_rate_limit_mps',.15)
        self.declare_parameter('ballast_volume_response_time_s',4.0)
        self.declare_parameter('ballast_volume_deadband_fraction',.01)
        self.declare_parameter('ballast_valve_period_s',5.0)
        self.declare_parameter('model_overrides_file','')
        self.declare_parameter('model_base_profile','')
        self.declare_parameter('model_module','auv14')
        self.declare_parameter('publish_rate_hz',10.)
        self.declare_parameter('auv_control_rate_hz',25.)
        self.auv_control_rate=float(self.get_parameter('auv_control_rate_hz').value)
        if not math.isfinite(self.auv_control_rate) or self.auv_control_rate<=0:
            raise ValueError('auv_control_rate_hz must be positive and finite')
        self.declare_parameter('sensor_timeout_sec',1.)
        self.declare_parameter('command_timeout_sec',3.)
        self.declare_parameter('full_submerged_neutral',False)
        self.declare_parameter('rudder_enabled',False)
        # 起滑与水翼巡航均以水翼中心约 0.20 m 浸深为参考。
        self.declare_parameter('foil_target_immersion_m',0.20)
        self.declare_parameter('sea_current_enabled',False)
        self.declare_parameter('sea_current_north_mps',0.)
        self.declare_parameter('sea_current_east_mps',0.)
        self.declare_parameter('sea_current_down_mps',0.)
        self.declare_parameter('dvl_current_enabled',False)
        self.declare_parameter('foil_feedback_mode','model_inverse')
        self.declare_parameter('pd_disturbance_observer',False)
        self.declare_parameter('synchronize_foil_feedback',False)
        self.declare_parameter('pd_prediction_lead_s',.04)
        self.declare_parameter('surface_rate_deg_s',90.)
        self.declare_parameter('lower_prop_pair',True)
        self.enabled = self.get_parameter('enable_control').value
        self.foil_enabled = self.get_parameter('enable_foil_control').value
        self.rate = float(self.get_parameter('publish_rate_hz').value)
        self.sensor_timeout = float(self.get_parameter('sensor_timeout_sec').value)
        self.command_timeout = float(self.get_parameter('command_timeout_sec').value)
        self.foil_immersion = float(self.get_parameter('foil_target_immersion_m').value)
        self.auv_surface_trim_depth = 0.0110688847
        if any(not math.isfinite(x) or x<=0 for x in (self.rate,self.sensor_timeout,self.command_timeout)):
            raise ValueError('Controller rates/timeouts must be positive and finite')
        if not math.isfinite(self.foil_immersion) or self.foil_immersion <= 0.:
            raise ValueError('foil_target_immersion_m must be positive and finite')
        model_module=str(self.get_parameter('model_module').value)
        base_profile=str(self.get_parameter('model_base_profile').value) if model_module=='auv14' else ''
        p=load_model_parameters(model_module, str(self.get_parameter('model_overrides_file').value),
                                base_profile)
        data=Path(get_package_share_directory('auv14_model'))/'data'
        for key,file in [('lookup_path','buoyancy_lookup.mat'),('mesh_path','vehicle_displacement.stl'),
                         ('csv_path','buoyancy_slices_source.csv')]:
            p['buoy'][key]=str(data/file)
        if p.get('native_v14',{}).get('model_version')==15:
            from auv14.v15_native import lookup_buoyancy
            lookup_buoyancy(np.zeros(6),p)
        self.drainage_enabled=bool(self.get_parameter('drainage_enabled').value)
        self.require_pre_drain=bool(self.get_parameter('takeoff_require_drain_before_acceleration').value)
        self.native_glide_transition_id=None
        self.takeoff_drain_gate=TakeoffDrainGate(
            self.get_parameter('takeoff_drain_min_fold_deg').value,
            self.get_parameter('takeoff_drain_min_speed_mps').value)
        self.auv_handoff_depth=float(self.get_parameter('auv_handoff_depth_m').value)
        self.reentry_flying_speed=float(self.get_parameter('reentry_flying_speed_mps').value)
        if not math.isfinite(self.reentry_flying_speed) or self.reentry_flying_speed<=0.:
            raise ValueError('reentry_flying_speed_mps must be positive and finite')
        self.native_reentry=NativeReentry(self.reentry_flying_speed,
            float(self.get_parameter('reentry_minimum_water_fraction').value),
            fold_rate_deg_s=float(self.get_parameter('reentry_fold_rate_deg_s').value),
            v15_flooding=p.get('native_v14',{}).get('model_version')==15)
        self.native_standby=NativeStandby(
            float(self.get_parameter('standby_deceleration_mps2').value),
            float(self.get_parameter('reentry_fold_rate_deg_s').value))
        self.reentry_prediction_lead=float(self.get_parameter('reentry_prediction_lead_s').value)
        if not math.isfinite(self.reentry_prediction_lead) or not 0.<=self.reentry_prediction_lead<=.2:
            raise ValueError('reentry_prediction_lead_s must be finite and in [0, 0.2] s')
        self.ballast_depth_rate=float(self.get_parameter('ballast_depth_rate_limit_mps').value)
        self.ballast_volume_response=float(self.get_parameter('ballast_volume_response_time_s').value)
        self.ballast_volume_deadband=float(self.get_parameter('ballast_volume_deadband_fraction').value)
        self.ballast_valve_period=float(self.get_parameter('ballast_valve_period_s').value)
        self.ballast_valve_phase=0.
        if not math.isfinite(self.ballast_depth_rate) or self.ballast_depth_rate<=0:
            raise ValueError('Ballast depth rate limit must be positive')
        if not math.isfinite(self.ballast_volume_response) or self.ballast_volume_response<=0:
            raise ValueError('Ballast volume response time must be positive')
        if not math.isfinite(self.ballast_valve_period) or self.ballast_valve_period<=0:
            raise ValueError('Ballast inlet valve pulse period must be positive')
        if (not math.isfinite(self.ballast_volume_deadband) or
                not 0.<=self.ballast_volume_deadband<.25):
            raise ValueError('Ballast volume deadband fraction must be in [0,.25)')
        if not math.isfinite(self.auv_handoff_depth) or self.auv_handoff_depth<=0:
            raise ValueError('AUV handoff depth must be positive')
        if self.drainage_enabled and model_module!='auv14':
            raise ValueError('Two-chamber drainage requires current auv14 model')
        if not self.drainage_enabled:p['ballast']['mass_front']=p['ballast']['mass_rear']=0.
        p['ballast']['use_tank_wrench']=True
        p['buoy']['full_submerged_neutral_enable']=self.get_parameter('full_submerged_neutral').value
        p['rudder']['enable']=self.get_parameter('rudder_enabled').value
        from auv14.drainage import configure
        configure(p,self.drainage_enabled)
        self.foil_fold_deg=float(np.rad2deg(p['fold']['delta_max']))
        self.takeoff_flight_depth, self.takeoff_pitch_reference = foil_height_reference(
            self.foil_fold_deg,self.foil_fold_deg,p,self.foil_immersion)
        current=np.array([self.get_parameter(name).value for name in
            ('sea_current_north_mps','sea_current_east_mps','sea_current_down_mps')],float)
        if not np.isfinite(current).all():
            raise ValueError('Sea-current NED velocities must be finite')
        p['env']['current_n']=(current if self.get_parameter('sea_current_enabled').value
                               else np.zeros(3)).tolist()
        self.dvl_current_enabled=bool(self.get_parameter('dvl_current_enabled').value)
        self.current_feedback=CurrentFeedback()
        mode=str(self.get_parameter('foil_feedback_mode').value)
        rate=float(self.get_parameter('surface_rate_deg_s').value)
        if mode not in ('model_inverse','cascade_pid','cascade_pd'):
            raise ValueError('foil_feedback_mode must be model_inverse, cascade_pid or cascade_pd')
        if not math.isfinite(rate) or not 0.<rate<=90.:
            raise ValueError('surface_rate_deg_s must be in (0,90]')
        p.setdefault('native_v14',{}).update(foil_feedback_mode=mode,surface_rate_deg_s=rate,
            pd_disturbance_observer=bool(self.get_parameter('pd_disturbance_observer').value),
            pd_prediction_lead_s=float(self.get_parameter('pd_prediction_lead_s').value))
        self.synchronize_foil_feedback=bool(self.get_parameter('synchronize_foil_feedback').value)
        p['native_v14']['synchronize_foil_feedback']=self.synchronize_foil_feedback
        self.lower_prop_pair=bool(self.get_parameter('lower_prop_pair').value)
        gains={}
        for name,value in {'speed_acceleration_gain':.5,'speed_acceleration_limit':.6,
                           'depth_kp':.7,'depth_kd':1.6,'yaw_kp':.4,'yaw_kd':1.5,
                           'yaw_reference_rate_gain':1.,'yaw_reference_rate_filter_s':.5,
                           'yaw_reference_rate_limit_rad_s':math.radians(10.)}.items():
            self.declare_parameter(name,value)
            gains[name]=float(self.get_parameter(name).value)
            if not math.isfinite(gains[name]) or gains[name]<0:
                raise ValueError(name+' must be finite and nonnegative')
        self.controller=FeedbackControl(p,gains,model_functions(model_module)[1].state_transition)
        from auv14.vent_air import VentAirEstimate
        self.vent_air_estimate=VentAirEstimate()
        # Use the common safe range of all four physical wing actuators.
        self.takeoff_options={'use_vehicle_model_coefficients':True,
            'incidence_min_deg':max(p['hydro'][s]['total_incidence_min_deg'] for s in ('front','rear')),
            'incidence_max_deg':min(p['hydro'][s]['total_incidence_max_deg'] for s in ('front','rear'))}
        # 设置起滑阶段的速度与推力计划。水翼模式需显式启用；在完成
        # 模型标定前，稳定 AUV 演示配置不会运行水翼控制。
        for name,value in {'speed_target':10.,'post_takeoff_speed_target':10.,
                           'staged_speed_target':10.,'stage1_exit_speed':8.,
                           'progress_min_speed':9.5,
                           'stage1_min_time':8.,'surface_depth':.15,
                           'deploy_duration':18.,'lift_duration':16.,'deployment_speed_target':10.,
                           'foil_depth_gate_m':.12,'post_acceleration_duration':14.,
                           'drain_foil_immersion_m':.45,
                           # 收翼加速时水翼还没有可用的机构/水动力几何。
                           # 以前阈值为0会让分配器在完全收拢时仍持续改变翼角，
                           # S3轨迹中因此出现大幅下潜；至少展开12%后再交给翼面闭环。
                           'allocation_deploy_min':.12,
                           'rpm_acceleration':4800.,'rpm_deployment':6000.,
                           'rpm_trim':6000.,'rpm_liftoff':6000.,
                           'rpm_post_takeoff':6200.,'rpm_rate':600.,
                           'thrust_limit_acceleration_N':556.,
                           'thrust_limit_deployment_N':320.,'thrust_limit_trim_N':300.,
                           'thrust_limit_liftoff_N':320.,'thrust_limit_post_takeoff_N':556.,
                           'deployment_pitch_gate_deg':2.5,
                           'deployment_pitch_rate_gate_rad_s':math.radians(2.0),
                           'pitch_position_gain':1.5,'pitch_rate_gain':2.5,
                           'depth_position_gain':.9,'depth_rate_gain':1.6,
                           'roll_position_gain':1.8,'roll_rate_gain':2.8,
                           'yaw_position_gain':.15,'yaw_rate_gain':1.5,
                           'angular_accel_limit':.8,
                           'fold_max_deg':self.foil_fold_deg}.items():
            parameter=('takeoff_staging_depth_m' if name=='surface_depth'
                       else 'takeoff_'+name.lower())
            self.declare_parameter(parameter,value)
            configured=float(self.get_parameter(parameter).value)
            minimum = 0. if name == 'allocation_deploy_min' else 1e-12
            if not math.isfinite(configured) or configured<minimum:
                qualifier = 'nonnegative' if minimum == 0. else 'positive'
                raise ValueError(parameter+' must be '+qualifier+' and finite')
            self.takeoff_options[name]=configured
        self.declare_parameter('takeoff_allocation_weights',[2.,4.,3.,2.])
        weights=np.asarray(self.get_parameter('takeoff_allocation_weights').value,float)
        if weights.shape!=(4,) or not np.isfinite(weights).all() or np.any(weights<=0.):
            raise ValueError('Takeoff allocation requires four positive finite weights')
        self.takeoff_options['allocation_weights']=weights.tolist()
        self.takeoff_options['flight_depth']=self.takeoff_flight_depth
        self.takeoff_options['pitch_reference_rad']=self.takeoff_pitch_reference
        self.takeoff_options['foil_target_immersion_m']=self.foil_immersion
        # 起滑阶段 2 至 4 使用单独的阶段速度参考；speed_target 仍作为
        # 模态切换门限使用。
        self.takeoff_options['takeoff_speed_target']=self.takeoff_options['staged_speed_target']
        self.declare_parameter('takeoff_rpm_speed_gain',350.)
        self.takeoff_rpm_speed_gain=float(self.get_parameter('takeoff_rpm_speed_gain').value)
        if not math.isfinite(self.takeoff_rpm_speed_gain) or self.takeoff_rpm_speed_gain<0.:
            raise ValueError('takeoff_rpm_speed_gain must be finite and nonnegative')
        self.takeoff_options['rpm_speed_gain']=self.takeoff_rpm_speed_gain
        self.declare_parameter('takeoff_fixed_tail_rpm_speed_gain',300.)
        self.takeoff_options['fixed_tail_speed_gain']=float(
            self.get_parameter('takeoff_fixed_tail_rpm_speed_gain').value)
        if not math.isfinite(self.takeoff_options['fixed_tail_speed_gain']) or self.takeoff_options['fixed_tail_speed_gain']<0.:
            raise ValueError('takeoff_fixed_tail_rpm_speed_gain must be finite and nonnegative')
        fixed_tail_stage_rpm=[]
        for stage,default in enumerate((2500.,3500.,3500.,4000.,0.),1):
            name=f'takeoff_fixed_tail_rpm_stage{stage}'
            self.declare_parameter(name,default)
            rpm=float(self.get_parameter(name).value)
            if not math.isfinite(rpm) or rpm<0. or rpm>self.controller.parameters['fixed_prop']['rpm_max']:
                raise ValueError(name+' must be finite, nonnegative and within the fixed propeller limit')
            fixed_tail_stage_rpm.append(rpm)
        self.takeoff_options['fixed_tail_stage_rpm']=fixed_tail_stage_rpm
        self.tank_neutral=[float(p['vbs'][s]['stroke_neutral']) for s in ('front','rear')]
        self.tank_limits=[(float(p['vbs'][s]['stroke_min']),float(p['vbs'][s]['stroke_max']))
                          for s in ('front','rear')]
        self.mcu_a_command_pub=self.create_publisher(ActuatorCommand,'actuators/mcu_a/command',10)
        self.mcu_b_command_pub=self.create_publisher(SafetyCommand,'actuators/mcu_b/command',10)
        self.transition_result_pub=self.create_publisher(ModeTransitionResult,'mode/transition_result',10)
        self.status_pub=self.create_publisher(String,'control/status',10)
        self.ballast_pub=self.create_publisher(BallastCommand,'ballast/command',10)
        self.ballast_status_pub=self.create_publisher(String,'ballast/control_status',10)
        self.ballast=None
        self.create_subscription(BallastState,'ballast/state',lambda m:setattr(self,'ballast',m),1)
        self.foil_depth_pub=self.create_publisher(Vector3Stamped,'control/foil_depth',10)
        self.mode=self.guidance=self.odom=self.quality=self.feedback=None
        self.mode_received=0.
        self.request=None
        self.completed=set()
        self.revoked=set()
        self.transition_gate_since=None
        self.transition_yaw_reference=None
        self.takeoff_memory=None
        self.takeoff_started=None
        self.takeoff_start_depth=None
        self.takeoff_entry_since=None
        self.takeoff_stage=0
        self.last_takeoff_command=None
        self.s3_drain_hold_speed=None
        self.s3_drain_hold_depth=None
        self.s3_drain_hold_heading=None
        self.handoff_until=0.
        self.last_tick=None
        self.last_timing_warning=0.
        self.emergency=False
        latched=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.foil_available_pub=self.create_publisher(Bool,'control/foil_available',latched)
        self.foil_available_pub.publish(Bool(data=bool(self.enabled and self.foil_enabled)))
        self.create_subscription(ModeState,'mode/current',self.on_mode,latched)
        # Control consumes the newest observation; queued old feedback adds
        # avoidable phase lag when a model evaluation overruns its period.
        self.create_service(SetLosGuidance, 'control/set_los_guidance', self.set_los_guidance,
                            qos_profile=QoSProfile(depth=1))
        self.create_subscription(Odometry,'navigation/odometry',self.on_odometry,1)
        self.create_subscription(NavigationStatus,'navigation/quality',lambda m:setattr(self,'quality',m),1)
        self.create_subscription(Vector3Stamped,'navigation/input/dvl_current',self.on_current,1)
        self.create_subscription(ActuatorFeedback,'actuators/feedback',self.on_feedback,1)
        self.create_subscription(ModeTransitionRequest,'mode/transition_request',self.on_transition_request,10)
        self.create_subscription(String,'safety/event',self.on_safety,10)
        self.create_subscription(String,'safety/reset',self.on_safety_reset,10)
        self.create_timer(1./self.rate,self.watchdog_tick)

    def on_current(self,msg):
        stamp=msg.header.stamp.sec+msg.header.stamp.nanosec*1e-9
        now=self.get_clock().now().nanoseconds*1e-9
        self.current_feedback.update(stamp,msg.header.frame_id,
            [msg.vector.x,msg.vector.y,msg.vector.z],now)

    def set_los_guidance(self, request, response):
        self.guidance = request.guidance
        return response

    def on_mode(self,msg):
        # 模态改变后清理只属于上一阶段的计时器和控制记忆，避免旧阶段
        # 的航向参考、阶段进度或转换请求泄漏到新阶段。
        if (self.mode is None or (self.mode.state,self.mode.transition_id)!=(msg.state,msg.transition_id)):
            self.takeoff_drain_gate.reset()
            self.native_glide_transition_id=None
            if self.native_reentry.v15_flooding:
                recovered = self.mode is not None and self.mode.state == 'S5' and msg.state == 'S2'
                self.controller.parameters['native_v14'].update(
                    reentry_start_slew=recovered,
                    reentry_depth_trim=recovered)
                self.controller.depth_trim_rad = 0.
            self.native_reentry.reset()
            self.native_standby.reset()
            self.controller.cascade.reset()
            self.controller.cascade_pd.reset()
            self.last_coherent_sample=None
        self.mode=msg; self.mode_received=self.get_clock().now().nanoseconds*1e-9
        if (msg.state not in ('S2','S3','S5') or not msg.transition_id or
                (self.request is not None and self.request.transition_id != msg.transition_id)):
            if self.request is not None:self.revoked.add(self.request.transition_id)
            self.request=None; self.transition_gate_since=None
            self.transition_yaw_reference=None
        if msg.state not in ('S3','S4'):
            self.takeoff_memory=None; self.takeoff_started=None
            self.takeoff_start_depth=None; self.takeoff_stage=0
        if msg.state!='S3':
            self.s3_drain_hold_speed=None
            self.s3_drain_hold_depth=None
            self.s3_drain_hold_heading=None
        if msg.state!='S3': self.takeoff_entry_since=None

    def on_feedback(self,msg):
        cfg=self.controller.parameters.get('native_v14',{})
        if cfg.get('enable',False) and msg.valid:
            # 没有直接提供折叠速度时，用相邻有效时间戳的角度差估算。
            measured=np.array([msg.front_fold_deg,msg.rear_fold_deg])
            previous=self.feedback
            stamp=msg.header.stamp.sec+msg.header.stamp.nanosec*1e-9
            rates=np.zeros(2)
            if previous is not None:
                oldstamp=previous.header.stamp.sec+previous.header.stamp.nanosec*1e-9
                if .001<stamp-oldstamp<.5:
                    rates=np.deg2rad(measured-[previous.front_fold_deg,previous.rear_fold_deg])/(stamp-oldstamp)
            accelerations=np.zeros(2)
            if getattr(msg,'fold_motion_valid',False):
                rates=np.asarray(msg.fold_rates_rad_s,dtype=float)
                accelerations=np.asarray(msg.fold_accelerations_rad_s2,dtype=float)
                if not np.isfinite(np.r_[rates,accelerations]).all():
                    msg.valid=False
                    self.feedback=msg
                    return
            from auv14.propulsion_mount import update_mount
            update_mount(self.controller.parameters,getattr(msg,'prop_pair_lowered',False))
            cfg['measured_fold_deg']=measured.tolist()
            cfg['measured_fold_rates_rad_s']=rates.tolist()
            cfg['measured_fold_accelerations_rad_s2']=accelerations.tolist()
        self.feedback=msg
        if (getattr(self,'synchronize_foil_feedback',False) and
                self.mode is not None and self.mode.state=='S4'):
            self.dispatch_coherent_sample()

    def dispatch_coherent_sample(self):
        # 同步模式只用时间戳一致的一组导航和执行器反馈，且每组只计算一次。
        if self.odom is None or self.feedback is None:return
        stamp=lambda m:m.header.stamp.sec+m.header.stamp.nanosec*1e-9
        sample=stamp(self.odom)
        if abs(sample-stamp(self.feedback))>1e-8:return
        previous=getattr(self,'last_coherent_sample',None)
        if previous is not None and abs(previous-sample)<1e-8:return
        self.last_coherent_sample=sample
        self.coherent_sample_time=sample
        try:self.tick()
        finally:self.coherent_sample_time=None

    def on_safety(self,msg):
        if msg.data: self.emergency=True

    def on_safety_reset(self,msg):
        if msg.data.strip(): self.emergency=False

    def on_transition_request(self,msg):
        # 转换由上层管理器提出，本节点只执行并回报结果。
        # 水翼起滑尚未在部署配置中启用时，明确拒绝 S3->S4 请求。
        if msg.transition_id in self.completed or msg.transition_id in self.revoked: return
        if msg.from_state=='S3' and not self.foil_enabled:
            result=ModeTransitionResult(); result.transition_id=msg.transition_id
            result.succeeded=False
            result.detail='FOIL control disabled in deployment profile; model calibration pending'
            self.transition_result_pub.publish(result); self.completed.add(msg.transition_id)
            return
        if self.request is None or self.request.transition_id!=msg.transition_id:
            self.transition_gate_since=None
            self.transition_yaw_reference=None
            self.takeoff_entry_since=None
            self.takeoff_start_depth=None
            self.s3_drain_hold_speed=None
            self.s3_drain_hold_depth=None
            self.s3_drain_hold_heading=None
        self.request=msg

    def fresh(self,message,frame):
        # 仅接受指定坐标系且时间戳未超时的数据，防止用旧状态继续控制。
        if message is None or message.header.frame_id!=frame: return False
        stamp=message.header.stamp.sec+message.header.stamp.nanosec*1e-9
        return stamp>0 and -.1<=self.get_clock().now().nanoseconds*1e-9-stamp<=self.sensor_timeout

    def on_odometry(self,msg):
        self.odom=msg
        if (getattr(self,'synchronize_foil_feedback',False) and
                self.mode is not None and self.mode.state=='S4'):
            self.dispatch_coherent_sample()
            return
        # Continue ingesting every navigation sample. Run the AUV inverse loop
        # at its measured compute budget, always using the latest sample.
        # Safety/input-loss watchdogs remain immediate and bypass this cadence.
        now=self.get_clock().now().nanoseconds*1e-9
        if self.mode is not None and self.mode.state=='S2' and not self.emergency:
            period=1./min(self.rate,self.auv_control_rate)
            previous=getattr(self,'last_auv_dispatch',None)
            if previous is not None and 0<=now-previous<period-1e-8:return
            self.last_auv_dispatch=now
        else:self.last_auv_dispatch=None
        self.tick()

    def watchdog_tick(self):
        # 定时器可能先于本周期的导航回调；正常计算等待新导航数据。
        # 输入失效时仍立即运行控制循环，发布禁用命令。
        now=self.get_clock().now().nanoseconds*1e-9
        valid=(self.enabled and not self.emergency and self.mode is not None
            and now-self.mode_received<=self.command_timeout
            and self.fresh(self.odom,'map_ned') and self.odom.child_frame_id=='base_link'
            and self.fresh(self.quality,'map_ned') and self.quality.valid
            and self.fresh(self.feedback,'base_link') and self.feedback.valid)
        if not valid:self.tick()

    def tick(self):
        from .telemetry import controller_snapshot
        started=time.perf_counter()
        self.previous_controller_diagnostics=getattr(self.controller,'last_diagnostics',None)
        self.controller.last_diagnostics=None
        self.open_loop_reference = None
        self.control_tick()
        duration=time.perf_counter()-started
        effective_rate=min(self.rate,self.auv_control_rate) if self.mode is not None and self.mode.state=='S2' else self.rate
        if not hasattr(self,'telemetry_pub'):
            self.telemetry_pub=self.create_publisher(String,'control/telemetry',10)
            self.last_telemetry=-float('inf')
            self.timing_samples=[];self.timing_overruns=0;self.timing_cycles=0
        self.timing_cycles+=1
        self.timing_overruns+=int(duration>1./effective_rate)
        self.timing_samples=(self.timing_samples+[duration*1000])[-250:]
        now=self.get_clock().now().nanoseconds*1e-9
        if now-self.last_telemetry>=.2 or now<self.last_telemetry:
            import json
            report=controller_snapshot(self.controller,now,
                self.mode.state if self.mode else None,duration,effective_rate)
            # 只取这一控制周期的有效参考，不使用 LOS 占位值或上一模态的缓存。
            diag = report.get('diagnostics') or self.open_loop_reference or {}
            report['references'] = {
                key: float(diag[key]) for key in ('target_speed_mps','target_down_m','target_heading_rad')
                if diag.get(key) is not None and math.isfinite(diag[key])
                and not (key == 'target_speed_mps' and diag.get('passive_coast'))
            } if not self.emergency else {}
            report.update(cycles=self.timing_cycles,overruns=self.timing_overruns,
                cycle_p95_ms=float(np.percentile(self.timing_samples,95)))
            self.telemetry_pub.publish(String(data=json.dumps(report,allow_nan=False)))
            self.last_telemetry=now
        if duration>1./effective_rate and started-self.last_timing_warning>5.:
            self.last_timing_warning=started
            self.get_logger().warning(
                f'Control cycle {duration*1000:.1f} ms exceeds {1000./effective_rate:.1f} ms period; '
                'check model compute load and feedback freshness')

    def control_tick(self):
        """周期控制主循环：安全检查、模态分支、命令发布和转换判定。"""
        now=self.get_clock().now().nanoseconds*1e-9
        sample_time=getattr(self,'coherent_sample_time',None)
        if sample_time is not None:
            # /clock callbacks can lag a freshly delivered sensor packet.
            # Observer dt and command age must use that packet's timestamp.
            now=sample_time
        elif (getattr(self,'synchronize_foil_feedback',False) and self.mode is not None
                and self.mode.state=='S4' and self.last_tick is not None
                and 0.<self.last_tick-now<.1):
            now=self.last_tick
        elapsed=None if self.last_tick is None else now-self.last_tick
        if elapsed == 0. and not self.emergency:
            return  # Timer catch-up can dispatch twice at the same ROS time.
        dt=1./self.rate if elapsed is None else float(np.clip(elapsed,.001,.2))
        self.last_tick=now
        command=ActuatorCommand(); command.header.stamp=self.get_clock().now().to_msg()
        if sample_time is not None:command.header.stamp=self.odom.header.stamp
        command.header.frame_id='base_link'
        command.front_tank_m,command.rear_tank_m=self.tank_neutral
        reason='control disabled'
        state=None
        if elapsed is not None and elapsed<0.:
            self.controller.reset()
            self.takeoff_drain_gate.reset()
            self.native_glide_transition_id=None
            self.stop_ballast()
            self.takeoff_started=self.takeoff_entry_since=self.transition_gate_since=None
            self.takeoff_memory=None
            self.mcu_a_command_pub.publish(command)
            self.status_pub.publish(String(data='ROS control clock did not advance; control disabled'))
            return
        if self.mode is not None and self.mode.state in ('S3','S4') and not self.foil_enabled:
            self.stop_ballast()
            self.mcu_a_command_pub.publish(command)
            self.status_pub.publish(String(data='FOIL control disabled in deployment profile'))
            return
        # 所有闭环分支共用的使能条件。任何关键输入过期或无效时，后续不会
        # 继续使用上一周期的状态闭环输出。
        valid=(self.enabled and not self.emergency and self.mode is not None
            and now-self.mode_received<=self.command_timeout
            and self.fresh(self.odom,'map_ned') and self.odom.child_frame_id=='base_link'
            and self.fresh(self.quality,'map_ned') and self.quality.valid
            and self.fresh(self.feedback,'base_link') and self.feedback.valid)
        if self.drainage_enabled:
            valid=valid and self.ballast_valid()
        self.controller.control_heave=True
        if not valid:self.stop_ballast()
        # 仅允许请求方向与当前状态匹配的转换：S3->S4（起滑完成），
        # S5->S2（水翼回收并恢复 AUV）。
        transition=(valid and self.request is not None and self.mode.state in ('S2','S3','S5')
                    and bool(self.mode.transition_id) and self.request.transition_id==self.mode.transition_id
                    and self.request.from_state==self.mode.state
                    and self.request.to_state in {'S2':('S1',),'S3':('S4',),
                                                   'S5':('S2','S1')}[self.mode.state])
        guidance_ok=(valid and self.mode.navigation_enabled and self.mode.state in ('S2','S4')
                     and self.fresh(self.guidance,'map_ned') and self.guidance.valid)
        takeoff_guidance_ok=(transition and self.mode.state=='S3'
            and self.fresh(self.guidance,'map_ned') and self.guidance.valid
            and self.guidance.mission_id==self.request.mission_id)
        # S2/S4 正常航行需要有效 LOS 参考；S3/S5 的转换控制则使用
        # 转换请求中的目标，即使没有常规导航许可也能执行受控转换。
        if transition or guidance_ok:
            pose=self.odom.pose.pose; twist=self.odom.twist.twist
            try:
                state=np.r_[[pose.position.x,pose.position.y,pose.position.z],euler(pose.orientation),
                      [twist.linear.x,twist.linear.y,twist.linear.z,
                       twist.angular.x,twist.angular.y,twist.angular.z]]
                if not np.isfinite(state).all(): raise ValueError('Nonfinite navigation')
                # The move itself is instantaneous. Wait for deployed control
                # authority within S3 rather than applying its pitch-moment
                # step to a stationary boat. S5 retains the measured position
                # until the return to S2, including an early cancelled takeoff.
                command.prop_pair_lowered=self.prop_pair_target(state)
                cfg=self.controller.parameters.get('native_v14',{})
                cfg['control_phase']=self.mode.state
                if self.dvl_current_enabled:
                    # DVL availability follows hull immersion, not the wing
                    # fold angle. Use measured current during wet S5 descent
                    # and deceleration as soon as that sensor is available.
                    use_current=self.mode.state in ('S2','S3','S5')
                    current,current_valid=self.current_feedback.value(now,state[2]>.15,use_current)
                    self.controller.parameters['env']['current_n']=current.tolist()
                    cfg['dvl_current_valid']=current_valid
                if self.controller.trace_path:
                    seconds=lambda m:m.header.stamp.sec+m.header.stamp.nanosec*1e-9
                    self.controller.trace_context={'ros_time_s':now,'mode':self.mode.state,
                        'navigation_stamp_s':seconds(self.odom),'feedback_stamp_s':seconds(self.feedback),
                        'fold_deg':[self.feedback.front_fold_deg,self.feedback.rear_fold_deg],
                        'fold_motion_valid':self.feedback.fold_motion_valid,
                        'fold_rates_rad_s':list(self.feedback.fold_rates_rad_s),
                        'fold_accelerations_rad_s2':list(self.feedback.fold_accelerations_rad_s2)}
                if transition and self.mode.state=='S5' and max(abs(state[3]),abs(state[4]))>math.radians(20.):
                    result=ModeTransitionResult();result.transition_id=self.request.transition_id
                    result.succeeded=False;result.detail='受控退出姿态超过20度，撤销退出推进并请求S6安全抢占'
                    self.transition_result_pub.publish(result);self.completed.add(result.transition_id)
                    self.request=None;self.emergency=True;self.stop_ballast()
                    safety=SafetyCommand();safety.header=command.header;safety.emergency_stop=True
                    self.mcu_a_command_pub.publish(command);self.mcu_b_command_pub.publish(safety)
                    self.status_pub.publish(String(data=result.detail));return
                if self.drainage_enabled:
                    from auv14.drainage import apply_feedback
                    apply_feedback(self.controller.parameters,self.ballast.water_volume_m3,self.ballast.pump_flow_m3_s)
                    if self.controller.parameters.get('native_v14',{}).get('enable',False):
                        self.vent_air_estimate.update(self.controller.parameters,state,self.feedback,now)
                    self.update_ballast_control(state,dt,guidance_ok,transition)
                if (transition and self.request.to_state == 'S1' and not
                        (self.mode.state == 'S5' and self.native_reentry.v15_flooding)):
                    self.control_standby(state, now, dt, command)
                    return
                pitch_reference=0.
                takeoff_course=(float(self.guidance.course_rad) if takeoff_guidance_ok
                                else float(state[5]))
                if transition and self.mode.state=='S3':
                    # Keep takeoff straight while the submerged control surfaces
                    # gain authority. LOS resumes in S4; steering toward a distant
                    # oblique waypoint at surface/zero-speed entry can saturate
                    # the rudder before depth and attitude have settled.
                    takeoff_course=self.s3_course_reference(state)
                if self.mode.state in ('S3','S4'):
                    measured_depths=foil_depths(state,self.feedback.front_fold_deg,
                                                self.feedback.rear_fold_deg,self.controller.parameters)
                    depth_msg=Vector3Stamped(); depth_msg.header=deepcopy(self.odom.header)
                    depth_msg.vector.x,depth_msg.vector.y=map(float,measured_depths)
                    depth_msg.vector.z=self.foil_immersion
                    self.foil_depth_pub.publish(depth_msg)
                # ---------- S3：AUV 起滑并切换到水翼模式 ----------
                # 先等待艇体姿态、速度、压载和折叠状态稳定；随后调用五阶段
                # 起滑调度，逐步加速、展开水翼、修正姿态并转移升力。
                if transition and self.mode.state=='S3':
                    # Some connected/freely flooded tanks can empty only after
                    # their openings emerge. Keep pumps running during S3, but
                    # allow acceleration before full drainage when explicitly
                    # configured. S3->S4 still requires measured drain completion.
                    if self.require_pre_drain and self.drainage_enabled and self.takeoff_started is None and not self.ballast_drained():
                        # Draining can take many seconds. The vehicle is still in
                        # its AUV configuration during this interval, so keep
                        # using the four-plane AUV controller to hold the entry
                        # depth, heading and approach speed. Publishing an
                        # enabled but zero-RPM command here let the provisional
                        # ballast model change buoyancy with no vehicle control.
                        if self.s3_drain_hold_speed is None:
                            self.s3_drain_hold_speed=max(0.,float(state[6]))
                            self.s3_drain_hold_depth=float(state[2])
                            self.s3_drain_hold_heading=float(state[5])
                        rpm,foils,rudder,_=EntryController.compute(self.controller,
                            state,self.feedback,self.s3_drain_hold_speed,
                            self.s3_drain_hold_depth,self.s3_drain_hold_heading,dt)
                        command.enabled=True
                        command.propeller_rpm=float(rpm)
                        command.fixed_propeller_rpm=float(rpm)
                        command.foil_deg=[float(value) for value in foils]
                        command.rudder_deg=float(rudder)
                        command.front_fold_deg=command.rear_fold_deg=0.
                        self.mcu_a_command_pub.publish(command)
                        self.status_pub.publish(String(data=(
                            'S3 draining front/rear chambers under AUV depth/speed hold; '
                            f'{self.ballast_drain_status()}')))
                        return
                    if self.takeoff_started is None:
                        blockers=self.s3_entry_blockers(state,self.feedback,takeoff_course)
                        if not blockers:
                            if self.takeoff_entry_since is None: self.takeoff_entry_since=now
                        else:
                            self.takeoff_entry_since=None
                        if self.takeoff_entry_since is None or now-self.takeoff_entry_since<3.:
                            # 接近零速时水翼几乎没有水动力控制能力，因此先用受限的
                            # 纵向速度控制消除残余漂移。等待期间保持配置的水下待机深度；
                            # 若先回到水面配平深度，缓慢的垂向瞬态可能在起滑前累积，
                            # 随后第一阶段会在水翼仍收拢时要求较大的升力修正。
                            rpm,entry_foils,entry_rudder,entry_allocation=EntryController.compute(self.controller,
                                state,self.feedback,float(self.get_parameter('takeoff_staging_speed_mps').value),self.s3_staging_depth(),
                                takeoff_course,dt)
                            command.enabled=True; command.propeller_rpm=rpm
                            command.fixed_propeller_rpm=rpm; command.foil_deg=entry_foils
                            # A mixed mission enters S3 with forward flow and
                            # nonzero trim. Clearing the calculated surfaces
                            # during the readiness dwell removes depth/heading
                            # control before acceleration has even started.
                            command.rudder_deg=float(entry_allocation.get('main_rudder_deg',entry_rudder))
                            command.glide_rudder_deg=float(entry_allocation.get('glide_rudder_deg',0.))
                            command.front_fold_deg=command.rear_fold_deg=0.
                            command.front_tank_m=self.tank_neutral[0]
                            command.rear_tank_m=self.tank_neutral[1]
                            reason='S3 waiting for stable AUV takeoff entry conditions'
                            if blockers: reason+=': '+', '.join(blockers)
                            self.mcu_a_command_pub.publish(command)
                            status=String(); status.data=reason; self.status_pub.publish(status)
                            return
                        self.takeoff_started=now
                        # 仿真桥首次施加力之前可能存在轻微垂向瞬态。加速和展开期间
                        # 保持稳定后的实测深度；随着升力建立，再逐步转向水翼目标深度。
                        self.takeoff_start_depth=float(state[2])
                        self.takeoff_entry_since=None
                    takeoff_memory=dict(self.takeoff_memory or {})
                    takeoff_memory.update(rpm=self.feedback.propeller_rpm,
                        fixed_rpm=self.feedback.fixed_propeller_rpm,
                        fold=.5*(self.feedback.front_fold_deg+self.feedback.rear_fold_deg),
                        foil_deg=np.asarray(self.feedback.foil_deg,dtype=float),
                        rudder_deg=self.feedback.glide_rudder_deg,
                        main_rudder_deg=self.feedback.rudder_deg)
                    reference=float(takeoff_memory.get('yaw_reference',takeoff_course))
                    if takeoff_guidance_ok:
                        error=math.atan2(math.sin(takeoff_course-reference),
                                         math.cos(takeoff_course-reference))
                        reference+=float(np.clip(error,-math.radians(5.)*dt,
                                                 math.radians(5.)*dt))
                    takeoff_memory['yaw_reference']=reference
                    self.takeoff_memory=takeoff_memory
                    target_immersion=self.foil_immersion
                    draining=self.drainage_enabled and not self.ballast_drained()
                    v15=self.controller.parameters['native_v14'].get('model_version')==15
                    if draining:
                        # Clear the hull/vents while retaining ample wing
                        # immersion. Losing tens of kilograms of water at the
                        # final 20 cm flying height caused lift overshoot and
                        # front-wing emergence. Finish draining before that lift.
                        target_immersion=max(target_immersion,
                            self.takeoff_options['drain_foil_immersion_m'])
                    target_down,target_pitch=foil_height_reference(self.foil_fold_deg,self.foil_fold_deg,self.controller.parameters,target_immersion)
                    surface_depth=self.takeoff_surface_depth_reference(state)
                    if draining and v15 and min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>=48.:
                        # Hold at the vent-emergence depth while V15's pumps
                        # drain the connected cabin. Delay the last climb
                        # until the measured residual water is below the gate.
                        target_down,surface_depth,target_pitch=EmergenceController.drain_targets(
                            target_down,surface_depth,target_pitch,self.ballast)
                    takeoff_options={**self.takeoff_options,
                                     'surface_depth':surface_depth,
                                     'flight_depth':target_down,
                                     'pitch_reference_rad':target_pitch,
                                     'external_surface_control':self.controller.parameters.get('native_v14',{}).get('enable',False)}
                    command_vector,self.takeoff_memory,diag,_=takeoff_open_loop_command(
                        state,(0.,0.),now-self.takeoff_started,dt,self.takeoff_memory,
                        self.controller.parameters,{'staged_takeoff_enable':True,**takeoff_options})
                    command.enabled=True
                    command.propeller_rpm=float(command_vector[2])
                    command.fixed_propeller_rpm=float(self.takeoff_memory['fixed_rpm'])
                    command.front_fold_deg=float(command_vector[0])
                    command.rear_fold_deg=float(command_vector[1])
                    command.foil_deg=[float(x) for x in self.takeoff_memory['foil_deg']]
                    command.rudder_deg=float(command_vector[3])
                    command.glide_deploy=float(command_vector[8])
                    command.glide_rudder_deg=float(command_vector[9])
                    if takeoff_options['external_surface_control']:
                        deployed=self.native_takeoff_glide(int(diag['stage']),state)
                        policy=scheduled_controller(diag['stage'])
                        rpm,foils,rudder,allocation=policy.compute(
                            self.controller,state,self.feedback,diag,takeoff_course,dt,
                            deployed,target_pitch,draining)
                        command.propeller_rpm=float(rpm);command.foil_deg=foils
                        command.fixed_propeller_rpm=float(rpm)
                        command.rudder_deg=allocation['main_rudder_deg']
                        command.glide_rudder_deg=allocation['glide_rudder_deg']
                        self.takeoff_memory.update(rpm=float(rpm),fixed_rpm=command.fixed_propeller_rpm,foil_deg=np.asarray(foils),
                            rudder_deg=command.glide_rudder_deg,main_rudder_deg=command.rudder_deg)
                    else:
                        self.open_loop_reference = dict(target_speed_mps=diag['speed_reference'],
                            target_down_m=diag['depth_reference'], target_heading_rad=self.takeoff_memory['yaw_reference'])
                    self.last_takeoff_command=deepcopy(command)
                    self.takeoff_stage=int(diag['stage'])
                    reason=(f"takeoff stage {diag['stage']}/5; "
                            f"fold {diag['deploy_weight']:.0%}; lift transfer {diag['lift_transfer']:.0%}")
                    if (diag['stage'] in (2,3,4) and not diag['progress_speed_ok']):
                        reason+= (f"; speed gate waiting {diag['speed_mps']:.2f}/"
                                  f"{diag['progress_min_speed']:.2f} m/s")
                    if diag['stage']==2 and not diag['progress_pitch_ok']:
                        reason+= (f"; deployment held by pitch gate: "
                                  f"{diag['pitch_deg']:.2f} deg, "
                                  f"{diag['pitch_rate_deg_s']:.2f} deg/s")
                    if diag['stage']>=4:
                        depths=foil_depths(state,self.feedback.front_fold_deg,
                                          self.feedback.rear_fold_deg,self.controller.parameters)
                        reason+=(f'; handoff speed {state[6]:.2f}/{self.takeoff_options["speed_target"]:.1f} m/s; '
                                 f'front/rear immersion {depths[0]:.2f}/{depths[1]:.2f} m; '
                                 f'{self.ballast_drain_status() if self.drainage_enabled else "drainage disabled"}')
                    self.status_pub.publish(String(data=reason))
                    if transition: self.check_transition(state,now)
                    safety=SafetyCommand(); safety.header=command.header
                    safety.emergency_stop=self.emergency or self.mode.state=='S6'
                    self.mcu_a_command_pub.publish(command)
                    if safety.emergency_stop: self.mcu_b_command_pub.publish(safety)
                    return
                if (transition and self.mode.state=='S5' and self.drainage_enabled
                        and self.controller.parameters.get('native_v14',{}).get('enable',False)):
                    if self.transition_yaw_reference is None:
                        self.transition_yaw_reference=float(state[5])
                        self.controller.reset()
                    water_fraction=float(np.sum(self.ballast.water_volume_m3)/
                        np.sum(self.controller.parameters['drainage']['capacity_m3']))
                    previous=getattr(self,'previous_controller_diagnostics',None) or {}
                    heave_residual=float(previous.get('allocation_residual',[0.])[0])
                    coast = self.native_reentry.v15_flooding
                    cg_depth = self.reentry_cg_depth(state) if coast else None
                    plan=self.native_reentry.update(self.request.transition_id,state,
                        [self.feedback.front_fold_deg,self.feedback.rear_fold_deg],
                        foil_depths(state,self.feedback.front_fold_deg,self.feedback.rear_fold_deg,
                                    self.controller.parameters),now,self.auv_handoff_depth,
                        float(np.clip(water_fraction,0.,1.)),heave_residual_mps2=heave_residual,
                        cg_immersed=cg_depth > 0. if cg_depth is not None else None)
                    rpm,foils,_,allocation=self.controller.compute(state,self.feedback,
                        plan['speed_mps'],
                        plan['down_m'],
                        self.transition_yaw_reference,dt,
                        glide=plan['glide'],pitch_reference_rad=plan['pitch_rad'],
                        depth_via_pitch=plan['depth_via_pitch'],
                        attitude_priority=plan['attitude_priority'],paired_thrust=True,
                        prediction_lead_s=self.reentry_prediction_lead,
                        pitch_reference_rate_rad_s=plan['pitch_reference_rate_rad_s'])
                    self.controller.last_diagnostics.update(recovery_phase=plan['phase'], passive_coast=coast,
                        water_fraction=water_fraction,fold_target_deg=plan['fold_deg'],
                        authority_speed_floor_mps=plan['authority_speed_floor_mps'])
                    command.enabled=True
                    # V15 S5 always coasts. Retain the inverse for surface allocation only.
                    command.propeller_rpm=command.fixed_propeller_rpm=0. if coast else float(rpm)
                    command.foil_deg=foils
                    command.rudder_deg=float(allocation['main_rudder_deg'])
                    command.glide_rudder_deg=float(allocation['glide_rudder_deg'])
                    command.glide_deploy=1. if plan['glide'] else 0.
                    command.front_fold_deg=command.rear_fold_deg=float(plan['fold_deg'])
                    if (coast and 0. <= state[6] < 1.
                            and abs(state[3]) < math.radians(3.)):
                        from .native_reentry import coast_damping
                        command.foil_deg, command.rudder_deg, command.glide_rudder_deg = coast_damping(
                            state, self.feedback, foils, dt, cfg['surface_rate_deg_s'], plan['glide'])
                        self.controller.last_diagnostics.update(
                            coast_damping=True, target_surfaces_deg=list(command.foil_deg),
                            main_rudder_deg=command.rudder_deg, glide_rudder_deg=command.glide_rudder_deg)
                    if coast:
                        self.controller.last_diagnostics.update(target_rpm=0.)
                    if (self.request.to_state == 'S1' and plan['fold_deg'] == 0.
                            and max(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)<1.
                            and np.linalg.norm(state[6:9])<.35):
                        command.foil_deg=[0.]*4
                        command.rudder_deg=command.glide_rudder_deg=0.
                        command.prop_pair_lowered=False
                        self.controller.last_diagnostics.update(target_surfaces_deg=list(command.foil_deg),
                            main_rudder_deg=0.,glide_rudder_deg=0.)
                    self.check_transition(state,now,cg_depth=cg_depth)
                    self.mcu_a_command_pub.publish(command)
                    speed_status = (f"speed {state[6]:.2f} m/s, coast 0 rpm" if coast else
                                    f"speed {state[6]:.2f}/{plan['speed_mps']:.2f} m/s")
                    cg_status = f"CG immersion {cg_depth:.3f} m; " if cg_depth is not None else ""
                    self.status_pub.publish(String(data=(f"S5 recovery {plan['phase']}; "
                        f"measured water {water_fraction:.1%}; depth {state[2]:.2f} m; "
                        f"{speed_status}; {cg_status}"
                        f"fold {max(self.feedback.front_fold_deg,self.feedback.rear_fold_deg):.1f}/{plan['fold_deg']:.1f} deg")))
                    return
                if transition and self.mode.state == 'S5' and self.native_reentry.v15_flooding:
                    raise ValueError('V15 recovery requires native control and ballast feedback')
                # ---------- 转换参考值 ----------
                # S3 使用起滑参考；S5 以低速和水面配平深度回收水翼，
                # 并以当前艏向作为保持方向。非转换航行直接使用 LOS 参考。
                if transition:
                    if self.mode.state=='S3':
                        speed,down,course=5.,-.9,state[5]
                    else:
                        if self.transition_yaw_reference is None:
                            self.transition_yaw_reference=float(state[5])
                            self.controller.reset()
                        down=(self.auv_handoff_depth if self.drainage_enabled else self.auv_surface_trim_depth)
                        native=self.controller.parameters.get('native_v14',{}).get('enable',False)
                        # Retain forward flow and deployed attitude allocation
                        # while reducing lift for re-entry. The reference must
                        # permit descent within the physical flap limits.
                        deployed=max(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>10.
                        speed=((self.reentry_flying_speed if state[2]<.2 else 4.) if deployed and state[2]<down-.15 else 1.5) if native else 2.
                        course=self.transition_yaw_reference
                        # S5 回到水面配平深度；进入 AUV 模态不需要再下潜半米。
                        pitch_reference=0.
                else:
                    speed,down,course=self.guidance.target_speed_mps,self.guidance.target_down_m,self.guidance.course_rad
                if not np.isfinite([speed,down,course]).all() or speed<0:
                    raise ValueError('Invalid guidance reference')
                # ---------- S4：水翼巡航 ----------
                # 继续使用起滑控制器的水翼反馈分配，保持水翼展开，
                # 并将水翼浸深换算为深度/俯仰参考，避免切换时控制律突变。
                glide=self.mode.state=='S4'
                if glide and self.controller.parameters.get('native_v14',{}).get('enable',False):
                    target_down,target_pitch=foil_height_reference(self.feedback.front_fold_deg,
                        self.feedback.rear_fold_deg,self.controller.parameters,self.foil_immersion)
                    # Same physical model and coupled allocator on both sides of
                    # handoff; start each cycle from measured actuator positions.
                    rpm,foils,rudder,allocation=self.controller.compute(state,self.feedback,
                        speed,target_down,course,dt,glide=True,pitch_reference_rad=target_pitch)
                    command.enabled=True;command.propeller_rpm=float(rpm)
                    command.fixed_propeller_rpm=float(rpm);command.foil_deg=foils
                    command.front_fold_deg=command.rear_fold_deg=self.foil_fold_deg
                    command.rudder_deg=allocation['main_rudder_deg']
                    command.glide_deploy=1.;command.glide_rudder_deg=rudder
                    self.mcu_a_command_pub.publish(command)
                    self.status_pub.publish(String(data='FOIL feedback control active'))
                    return
                if glide:
                    # 继续使用起滑阶段的横滚、俯仰和深度分配器，避免模态
                    # 切换瞬间突然换成另一套水翼/舵耦合解算而产生控制跳变。
                    memory=dict(self.takeoff_memory or {})
                    reference=float(memory.get('yaw_reference',state[5]))
                    heading=course-math.atan2(state[7],max(abs(state[6]),.1))
                    error=math.atan2(math.sin(heading-reference),math.cos(heading-reference))
                    reference+=float(np.clip(error,-math.radians(5.)*dt,math.radians(5.)*dt))
                    memory.update(stage=5,stage_time=max(float(memory.get('stage_time',0.)),14.),
                        deploy_progress=1.,lift_transfer_progress=1.,
                        yaw_reference=reference,fold=.5*(self.feedback.front_fold_deg+self.feedback.rear_fold_deg),
                        rpm=self.feedback.propeller_rpm,fixed_rpm=self.feedback.fixed_propeller_rpm,
                        foil_deg=np.asarray(self.feedback.foil_deg,dtype=float),
                        rudder_deg=self.feedback.glide_rudder_deg,
                        main_rudder_deg=self.feedback.rudder_deg)
                    target_down,target_pitch=foil_height_reference(self.feedback.front_fold_deg,
                        self.feedback.rear_fold_deg,self.controller.parameters,self.foil_immersion)
                    options={**self.takeoff_options,'flight_depth':target_down,'pitch_reference_rad':target_pitch,
                             'post_takeoff_speed_target':float(speed)}
                    vector,self.takeoff_memory,flight_diag,_=takeoff_open_loop_command(
                        state,(0.,0.),1.,dt,memory,self.controller.parameters,options)
                    self.open_loop_reference = dict(target_speed_mps=flight_diag['speed_reference'],
                        target_down_m=flight_diag['depth_reference'], target_heading_rad=self.takeoff_memory['yaw_reference'])
                    command.enabled=True; command.propeller_rpm=float(vector[2])
                    command.fixed_propeller_rpm=float(self.takeoff_memory['fixed_rpm'])
                    command.front_fold_deg=float(vector[0]); command.rear_fold_deg=float(vector[1])
                    command.foil_deg=[float(v) for v in self.takeoff_memory['foil_deg']]
                    command.rudder_deg=float(vector[3])
                    command.glide_deploy=float(vector[8]); command.glide_rudder_deg=float(vector[9])
                    self.mcu_a_command_pub.publish(command)
                    self.status_pub.publish(String(data='FOIL feedback control active'))
                    return
                # ---------- AUV 航行与 S5 回收 ----------
                # 普通 AUV 航行使用模型反算控制器；S5 也复用该控制器，
                # 但额外通过前后压载舱慢速调节深度，折叠水翼前先减速。
                # Retain flying attitude allocation while re-entering the
                # water. An immediate AUV dive-angle step at 10 m/s discarded
                # roll/heave authority before the hull and rudders were wet.
                if (transition and self.mode.state=='S5' and
                        self.controller.parameters.get('native_v14',{}).get('enable',False)):
                    glide=(min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>45. and state[2]<.2)
                rpm,foils,rudder,allocation=self.controller.compute(state,self.feedback,speed,down,course,dt,
                    glide=glide,pitch_reference_rad=pitch_reference)
                command.enabled=True; command.propeller_rpm=rpm
                command.fixed_propeller_rpm=rpm
                command.foil_deg=foils
                if glide:
                    command.rudder_deg=float(allocation.get('main_rudder_deg',0.))
                    command.glide_deploy=1.; command.glide_rudder_deg=rudder
                else: command.rudder_deg=rudder
                if self.mode.state=='S5':
                    # 水翼仍展开时先减速。若在较高速度下折叠仍浸在水中的水翼，
                    # 会产生较大的瞬态水动力冲击。
                    fold=(max(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)
                        if state[6]>=2.2 or state[2]<down-.15 else 0.)
                else:
                    fold=self.foil_fold_deg if self.mode.state in ('S3','S4') and (self.mode.state=='S4' or state[6]>=2.2) else 0.
                command.front_fold_deg=command.rear_fold_deg=fold
                if transition and self.mode.state=='S5' and not self.drainage_enabled:
                    # 前后压载舱使用同一慢速目标，根据深度误差和垂向速度
                    # 制动，逐渐回到 AUV 水面配平深度。
                    # 将模型中的可变压载舱作为慢速深度调节机构：艇体开始下潜，
                    # 接近 AUV 交接深度时由压载舱减缓下潜速度。
                    down_speed=float(rotation_321(*state[3:6])[2]@state[6:9])
                    stroke=self.tank_neutral[0]+.08*(down-state[2])-.10*down_speed
                    command.front_tank_m=float(np.clip(stroke,*self.tank_limits[0]))
                    command.rear_tank_m=float(np.clip(stroke,*self.tank_limits[1]))
                reason='feedback control active'
                if transition: self.check_transition(state,now)
            except (ValueError,RuntimeError,np.linalg.LinAlgError) as error:
                self.stop_ballast()
                self.controller.last_diagnostics = None
                self.open_loop_reference = None
                reason='allocation rejected: '+str(error)
                command.enabled=False
        # S3->S4 刚完成时暂时保持最后一条有效起滑命令，等待 S4 引导到达；
        # 该保持仍受有效状态和安全条件约束，不会覆盖紧急停止。
        elif (valid and self.mode.state in ('S3','S4') and self.last_takeoff_command is not None
              and now < self.handoff_until):
            # 等待 S4 引导参考发布期间，短暂保持最后一条有效起滑命令；导航
            # 数据过期或出现紧急状态时仍会禁用输出。
            command=deepcopy(self.last_takeoff_command)
            command.header.stamp=self.get_clock().now().to_msg()
            reason='holding takeoff command during S4 guidance handoff'
        else:
            self.stop_ballast()
            reason='waiting for fresh navigation, mode, guidance, actuator and ballast feedback'
        # 控制被禁用时清理阶段计时状态，并发布禁用命令；安全停止另行
        # 通过 MCU_B 的 SafetyCommand 输出。
        if not command.enabled:
            self.controller.reset(); self.transition_gate_since=None
            self.takeoff_entry_since=None
        safety=SafetyCommand(); safety.header=command.header
        safety.emergency_stop=self.emergency or (self.mode is not None and self.mode.state=='S6')
        self.mcu_a_command_pub.publish(command)
        if safety.emergency_stop:
            self.mcu_b_command_pub.publish(safety)
        status=String(); status.data=reason; self.status_pub.publish(status)

    def stop_ballast(self):
        self.controller.parameters.get('drainage', {})['circuit_enabled'] = False
        message=BallastCommand();message.header.stamp=self.get_clock().now().to_msg()
        message.header.frame_id='base_link';self.ballast_pub.publish(message)

    def control_standby(self, state, now, dt, command):
        """Retain four-surface attitude control while landing and slowing."""
        self.stop_ballast()
        if self.transition_yaw_reference is None:
            self.transition_yaw_reference=float(state[5])
            self.controller.reset()
        f=self.feedback
        plan=self.native_standby.update(self.request.transition_id,state,
            [f.front_fold_deg,f.rear_fold_deg],now)
        rpm,foils,_,allocation=self.controller.compute(state,f,plan['speed_mps'],
            plan['down_m'],self.transition_yaw_reference,dt,glide=plan['glide'],
            pitch_reference_rad=0.,depth_via_pitch=False,attitude_priority=True,
            paired_thrust=True,prediction_lead_s=self.reentry_prediction_lead)
        command.enabled=True
        command.propeller_rpm=command.fixed_propeller_rpm=0. if plan['force_zero_thrust'] else float(rpm)
        command.foil_deg=foils
        command.rudder_deg=float(allocation['main_rudder_deg'])
        command.glide_rudder_deg=float(allocation['glide_rudder_deg'])
        command.glide_deploy=1. if plan['glide'] else 0.
        command.front_fold_deg=command.rear_fold_deg=plan['fold_deg']
        neutralize=plan['force_zero_thrust'] and np.linalg.norm(state[6:9])<.35
        if neutralize:
            command.foil_deg=[0.]*4
            command.rudder_deg=command.glide_rudder_deg=0.
            command.prop_pair_lowered=False
        gate=(neutralize and plan['settled'] and max(f.front_fold_deg,f.rear_fold_deg)<1.
              and max(abs(f.propeller_rpm),abs(f.fixed_propeller_rpm))<50.
              and np.linalg.norm(state[6:9])<.3
              and max(abs(v) for v in f.foil_deg)<1.
              and abs(f.rudder_deg)<1. and abs(f.glide_rudder_deg)<1.
              and not f.prop_pair_lowered)
        if not gate:self.transition_gate_since=None
        elif self.transition_gate_since is None:self.transition_gate_since=now
        elif now-self.transition_gate_since>=2.:
            result=ModeTransitionResult();result.transition_id=self.request.transition_id
            result.succeeded=True
            result.detail='Measured low speed, folded wings, neutral surfaces and stopped propellers held for 2 s'
            self.transition_result_pub.publish(result);self.completed.add(result.transition_id)
            self.request=None;self.transition_gate_since=None
        self.controller.last_diagnostics.update(standby_phase=plan['phase'], passive_coast=plan['force_zero_thrust'])
        self.mcu_a_command_pub.publish(command)
        self.status_pub.publish(String(data=(f"standby {plan['phase']}; speed "
            f"{state[6]:.2f}/{plan['speed_mps']:.2f} m/s; fold "
            f"{max(f.front_fold_deg,f.rear_fold_deg):.1f}/{plan['fold_deg']:.1f} deg")))

    def ballast_valid(self):
        if self.ballast is None or not self.ballast.valid or not self.fresh(self.ballast,'base_link'):return False
        v=np.asarray(self.ballast.water_volume_m3);c=np.asarray(self.ballast.capacity_m3)
        q=np.asarray(self.ballast.pump_flow_m3_s);r=np.asarray(self.ballast.drainable_volume_m3)
        return bool(np.isfinite(np.r_[v,c,q,r]).all() and np.min(c)>0 and np.min(v)>=0
                    and np.all(v<=c+1e-8) and np.min(q)>=0 and np.min(r)>=0 and np.all(r<=v+1e-8))

    def ballast_drained(self):
        from .ballast_control import drain_complete
        return self.ballast_valid() and drain_complete(self.ballast,self.ballast_volume_deadband)

    def ballast_drain_status(self):
        """A dry pickup can report zero drainable volume with water still aboard."""
        if self.ballast is None or not self.ballast.valid:
            return 'ballast feedback unavailable'
        total=1000.*sum(self.ballast.water_volume_m3)
        drainable=[round(1000.*v,2) for v in self.ballast.drainable_volume_m3]
        flow=1000.*sum(self.ballast.pump_flow_m3_s)
        return (f'residual water {total:.2f} L, drainable {drainable} L, '
                f'pump flow {flow:.3f} L/s')

    def update_ballast_control(self,state,dt,guidance_ok,transition):
        from .ballast_control import allocate
        mode=self.mode.state
        if mode=='S5' and self.controller.parameters.get('native_v14',{}).get('enable',False):
            # V15 lower sea inlets flood passively during re-entry. The upper
            # vent only exchanges air and is not a water-entry permission gate.
            self.stop_ballast()
            self.ballast_status_pub.publish(String(data='S5 passive lower-inlet flooding; drainage stopped, awaiting measured ballast'))
            return
        # Ballast is reserved for mode transitions. Normal AUV depth control
        # always remains with the four main-plane surfaces.
        if not ((transition and mode in ('S3','S5')) or (guidance_ok and mode=='S4')):
            self.stop_ballast();return
        if transition and mode=='S3' and not self.require_pre_drain:
            f=self.feedback
            if not self.takeoff_drain_gate.allow(self.request.transition_id,
                    [f.front_fold_deg,f.rear_fold_deg],float(state[6])):
                self.stop_ballast()
                self.ballast_status_pub.publish(String(data=(
                    'S3 retaining ballast until measured fold/speed drain gate; '
                    f'fold={min(f.front_fold_deg,f.rear_fold_deg):.2f} deg, u={state[6]:.2f} m/s')))
                return
        target=(self.auv_handoff_depth if mode=='S5' else
                (float(self.guidance.target_down_m) if guidance_ok else float(state[2])))
        self.ballast_valve_phase=(self.ballast_valve_phase+dt)%self.ballast_valve_period
        self.controller.parameters['drainage']['normal_b']=rotation_321(*state[3:6])[2].tolist()
        f=self.feedback;inputs=np.zeros(12)
        inputs[:4]=[f.front_fold_deg,f.rear_fold_deg,f.propeller_rpm,f.rudder_deg]
        inputs[4:6]=[np.mean(f.foil_deg[:2]),np.mean(f.foil_deg[2:])]
        inputs[8:]=[f.glide_deploy,f.glide_rudder_deg,f.front_tank_m,f.rear_tank_m]
        pumps,valves,authority,status=allocate(state,self.ballast,self.controller.parameters,inputs,dt,
            self.controller.dynamics,mode,target,self.controller.gains['depth_kp'],
            self.controller.gains['depth_kd'],max_depth_rate=self.ballast_depth_rate,
            volume_deadband_fraction=self.ballast_volume_deadband,
            volume_response_time_s=self.ballast_volume_response,
            valve_phase_s=self.ballast_valve_phase,valve_period_s=self.ballast_valve_period)
        self.controller.control_heave=True
        message=BallastCommand();message.header.stamp=self.get_clock().now().to_msg()
        message.header.frame_id='base_link';message.enabled=True
        self.controller.parameters['drainage']['circuit_enabled'] = True
        message.drain_fraction=[float(v) for v in pumps];message.inlet_open=[bool(v) for v in valves]
        self.ballast_pub.publish(message);self.ballast_status_pub.publish(String(data=status))

    def s3_course_reference(self,state):
        """Latch entry course; a crabbing AUV may have a different heading."""
        if self.transition_yaw_reference is None:
            slip=math.atan2(state[7],max(abs(state[6]),.1)) if abs(state[6])>.3 else 0.
            self.transition_yaw_reference=float(state[5]+slip)
        return self.transition_yaw_reference

    def s3_entry_blockers(self,state,feedback,course=None):
        """列出进入起滑程序前尚未满足的稳定条件，供状态机与运行状态显示。"""
        # 允许少量纵向漂移，由限幅速度控制器制动。旧的 0.5 m/s 门限会让
        # Stonefish 水面配平状态下的状态机一直停留在 S3。
        parameters=getattr(getattr(self,'controller',None),'parameters',{})
        current=parameters.get('env',{}).get('current_n',[0.,0.,0.])
        relative=np.asarray(state[6:9])-rotation_321(*state[3:6]).T@np.asarray(current)
        limits=(('roll_deg',abs(math.degrees(state[3])),5.),
                ('pitch_deg',abs(math.degrees(state[4])),5.),
                ('surge_mps',abs(relative[0]),2.),('sway_mps',abs(relative[1]),.1),
                ('heave_mps',abs(relative[2]),.2),
                ('angular_rate_rps',float(np.max(np.abs(state[9:12]))),.1),
                ('staging_depth_error_m',abs(state[2]-self.s3_staging_depth()),.15),
                ('front_fold',abs(feedback.front_fold_deg),2.),
                ('rear_fold',abs(feedback.rear_fold_deg),2.),
                ('front_tank',abs(feedback.front_tank_m-self.tank_neutral[0]),.01),
                ('rear_tank',abs(feedback.rear_tank_m-self.tank_neutral[1]),.01))
        blockers=[f'{name}={value:.3f}>{limit:.3f}' for name,value,limit in limits
                  if value>limit]
        if course is not None:
            actual_course=state[5]+math.atan2(state[7],max(abs(state[6]),.1))
            heading_error=abs(math.degrees(math.atan2(math.sin(actual_course-course),math.cos(actual_course-course))))
            if heading_error>5.:blockers.append(f'course_error_deg={heading_error:.3f}>5.000')
        return blockers

    def s3_staging_depth(self):
        """S3 稳定等待期间，使用起滑计划配置的待机深度。"""
        return float(self.takeoff_options['surface_depth'])

    def prop_pair_target(self,state):
        if not self.lower_prop_pair:return False
        if self.mode.state=='S4':return True
        if self.mode.state in ('S3','S5'):
            lowered=bool(getattr(self.feedback,'prop_pair_lowered',False))
            deploying=(self.mode.state=='S3' and state[6]>=3.5 and
                       min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>=10.)
            return bool(lowered or deploying)
        return False

    def native_takeoff_glide(self,stage,state):
        # This is a one-way allocation/propulsion handoff within an authorized
        # S3 transition. A speed dip must not toggle the allocation geometry.
        identity=self.request.transition_id
        speed_gate=min(8.5,.85*self.takeoff_options['post_takeoff_speed_target'])
        if (stage>=3 and state[6]>=speed_gate and
                min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>45.):
            self.native_glide_transition_id=identity
        return bool(self.native_glide_transition_id and self.native_glide_transition_id==identity)

    def takeoff_surface_depth_reference(self,state):
        """升力逐步转移前，保持进入 S3 时记录的稳定深度。"""
        if (self.controller.parameters.get('native_v14',{}).get('model_version')==15
                and self.feedback is not None and self.takeoff_start_depth is not None
                and min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)<self.foil_fold_deg-2.):
            # Keep the hull and wings wet through deployment. The V15 drain
            # jets and emerging hull otherwise consume pitch authority before
            # the larger rear wing reaches its working position.
            return float(self.takeoff_start_depth)
        if self.controller.parameters.get('native_v14',{}).get('enable',False) and self.feedback is not None and min(self.feedback.front_fold_deg,self.feedback.rear_fold_deg)>10.:
            # A drained hull cannot remain at its floating draft while the
            # deployed wings build lift. Move the deployment reference with
            # measured geometry, retaining deeper foils than final flight.
            down,_=foil_height_reference(self.feedback.front_fold_deg,self.feedback.rear_fold_deg,
                self.controller.parameters,self.takeoff_options['drain_foil_immersion_m'])
            return max(float(down),float(state[2])-.10)
        if self.takeoff_start_depth is not None:
            return float(self.takeoff_start_depth)
        return float(state[2])

    def s3_entry_ready(self,state,feedback):
        """当姿态、速度、折叠机构和压载反馈均在起滑门限内时返回真。"""
        return not self.s3_entry_blockers(state,feedback)

    def reentry_cg_depth(self,state):
        """Estimate signed CG immersion using measured geometry and ballast."""
        params = self.controller.parameters
        normal = rotation_321(*state[3:6])[2]
        mass_params = {**params, 'drainage': {**params['drainage'],
            'volumes_m3': list(self.ballast.water_volume_m3), 'normal_b': normal.tolist()}}
        folds = np.radians([self.feedback.front_fold_deg,self.feedback.rear_fold_deg])
        geometry = geometry_state(*folds,mass_params)
        cg_body = mass_properties(geometry,mass_params)['cg_b']
        return float(state[2] + normal @ cg_body - params['surface']['waterline_depth'])

    def check_transition(self,state,now,cg_depth=None):
        """检查物理反馈门限；所有门限连续满足 2 秒后才确认转换成功。"""
        f=self.feedback
        target_fold=self.foil_fold_deg if self.mode.state=='S3' else 0.
        gate=(max(abs(f.front_fold_deg-target_fold),abs(f.rear_fold_deg-target_fold))<1.
              and abs(state[3])<math.radians(8) and abs(state[4])<math.radians(8))
        if self.mode.state=='S3':
            depths=foil_depths(state,f.front_fold_deg,f.rear_fold_deg,self.controller.parameters)
            gate=(gate and (not self.drainage_enabled or self.ballast_drained()) and self.takeoff_stage>=5 and np.max(np.abs(depths-self.foil_immersion))<.12
                  and state[6]>=self.takeoff_options['speed_target']
                  and self.takeoff_memory is not None and self.takeoff_memory['lift_transfer_progress']>=1.)
        else:
            down_speed=float(rotation_321(*state[3:6])[2]@state[6:9])
            target = self.auv_handoff_depth if self.drainage_enabled else self.auv_surface_trim_depth
            depth_ready = abs(state[2]-target)<.15 if cg_depth is None else cg_depth>0.
            speed = abs(state[6]) if cg_depth is None else np.linalg.norm(state[6:9])
            gate=(gate and depth_ready
                  and abs(down_speed)<.15 and speed<2.2
                  and float(np.max(np.abs(state[9:12])))<.1)
            if self.drainage_enabled and self.controller.parameters.get('native_v14',{}).get('enable',False):
                gate=(gate and self.ballast_valid() and
                      np.sum(self.ballast.water_volume_m3)/np.sum(self.ballast.capacity_m3)
                      >=self.native_reentry.minimum_water)
            if self.request.to_state == 'S1':
                gate = (gate and speed < .3 and abs(down_speed)<.1
                        and max(abs(state[3:5]))<math.radians(5.)
                        and max(abs(state[9:12]))<.05
                        and max(abs(f.propeller_rpm),abs(f.fixed_propeller_rpm))<50.
                        and max(abs(v) for v in f.foil_deg)<1.
                        and abs(f.rudder_deg)<1. and abs(f.glide_rudder_deg)<1.
                        and not f.prop_pair_lowered)
        if not gate: self.transition_gate_since=None; return
        if self.transition_gate_since is None: self.transition_gate_since=now
        if now-self.transition_gate_since<2.: return
        result=ModeTransitionResult(); result.transition_id=self.request.transition_id
        result.succeeded=True; result.detail='Fresh navigation and actuator feedback held transition gates for 2 s'
        self.transition_result_pub.publish(result); self.completed.add(result.transition_id)
        if self.mode.state=='S3': self.handoff_until=now+2.
        self.request=None; self.transition_gate_since=None


def main():
    rclpy.init(); node=None
    try:
        node=MotionController(); rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        if node is not None:
            node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()
