"""V8 水下控制与起滑控制算法。

本模块提供可复用的动力学控制函数，ROS 节点负责状态检查、模态切换和消息
收发。本模块中的操纵面分配都通过 V8 模型预测控制效果，不直接操作硬件。

主要入口：
* underwater_surface_allocation：水下深度/姿态控制，必要时同时分配速度；
* underwater_open_loop_command：初始化水下配平后，连续闭环保持深度姿态和速度；
* takeoff_open_loop_command：旧版兼容入口，起滑调度现由 control 包提供。
"""
from copy import deepcopy
import numpy as np
from scipy.optimize import least_squares
from .dynamics import state_transition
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
    """旧回放脚本的兼容入口，仅调用起滑时需要安装 control 包。"""
    from control.takeoff_control import takeoff_open_loop_command as schedule
    return schedule(state, ballast, t, dt, previous, params, options)
