"""V14 静水名义载荷；只依赖 NumPy，供原反馈分配器调用。

这里使用翼面压力中心的单点近似，不复现仿真器的分布积分、自由液面
裁剪或舱内气水过程。分部件附加质量由 v14_added_mass.py 独立计算。
参数由 V14 数据导出，不能代替实艇标定。
旧配置不启用本模块，控制器和 ROS 消息不需要知道仿真器是否存在。
"""
import numpy as np


def main_wing_load(v0, omega, center, rotation, hydro, foil, delta, wet,
                   parameters, depth, center_rate, normal_b):
    """区分被动攻角与襟翼角，保留 V14 近/深水混合方向。"""
    cfg=hydro['v14'];rho=parameters['env']['rho'];chord=foil['chord']
    point=np.asarray(center)+rotation@np.array([cfg['pressure_offset_c']*chord,0.,0.])
    velocity=rotation.T@(np.asarray(v0)+np.cross(omega,point)+center_rate)
    speed=float(np.hypot(velocity[0],velocity[2]))
    zero={'lift_N':0.,'drag_N':0.,'alpha_rad':0.,'CL':0.,'CD':0.,'immersion':wet}
    if not hydro['enable'] or wet<=0. or speed<=cfg['min_speed_mps']:
        return np.zeros(6),zero
    alpha=float(np.arctan2(velocity[2],velocity[0]))+hydro['incidence']
    effective=alpha-cfg['alpha_zero_rad']+cfg['flap_effectiveness']*delta
    outside=abs(effective)>cfg['alpha_limit_rad'] or velocity[0]<=0.
    cl=float(np.clip(cfg['lift_slope']*(alpha-cfg['alpha_zero_rad'])+cfg['flap_slope']*delta,
                     -hydro['CL_max'],hydro['CL_max']))
    cd=hydro['CD0']+hydro['K']*cl*cl
    if outside:
        cl=.5*cfg['CD90']*np.sin(2.*alpha)
        cd=hydro['CD0']+cfg['CD90']*np.sin(alpha)**2
    q=.5*rho*speed*speed;area=foil['chord']*foil['span']
    normal=np.asarray(normal_b,float);normal=normal/max(np.linalg.norm(normal),1e-12)
    lift_direction=rotation@np.array([velocity[2],0.,-velocity[0]])/speed
    drag_direction=rotation@np.array([-velocity[0],0.,-velocity[2]])/speed
    horizontal=rotation@np.array([velocity[0],0.,velocity[2]])
    horizontal-=normal*(normal@horizontal)
    horizontal/=max(np.linalg.norm(horizontal),1e-12)
    s=np.clip((depth/chord-cfg['near_full_hc'])/(cfg['deep_full_hc']-cfg['near_full_hc']),0.,1.)
    deep=float(s*s*(3.-2.*s))
    deep_force=q*area*(cl*lift_direction+cd*drag_direction)
    near_force=q*area*(-normal*(cfg['near_lift_scale']*cl+cfg['near_CL_offset'])
                      -horizontal*(cfg['near_drag_scale']*cd+cfg['near_CD_offset']))
    force=wet*(deep_force if outside else deep*deep_force+(1.-deep)*near_force)
    force-=rotation[:,1]*(wet*.5*rho*cfg['span_drag_coefficient']*chord*
                         foil['thickness']*velocity[1]*abs(velocity[1]))
    moment=np.cross(point,force)+rotation[:,1]*(wet*q*area*chord*(hydro['CM0']+cfg['CM_delta_per_rad']*delta))
    return np.r_[force,moment],dict(zero,lift_N=q*area*wet*cl,drag_N=q*area*wet*cd,
                                    alpha_rad=alpha,CL=cl,CD=cd,post_stall=outside)


def rudder_weights(fold_front,fold_rear,immersion,parameters):
    """V14 两舵独立：普通舵不因展开关闭；滑翔舵需展开且处于出水过程。"""
    cfg=parameters['glide_tail'];maximum=parameters['fold']['delta_max']
    deployed=max(abs(fold_front-maximum),abs(fold_rear-maximum))<=cfg['fold_tolerance_rad']
    synced=abs(fold_front-fold_rear)<=cfg['sync_tolerance_rad']
    return 1.,float(deployed and synced and 0.<immersion<1.)


def rudder_frame(axis,chord,delta):
    """舵面转角仅用于湿面积几何，水动力攻角内单独施加一次。"""
    axis=np.asarray(axis,float);axis/=np.linalg.norm(axis)
    chord=np.asarray(chord,float);chord-=axis*(axis@chord);chord/=np.linalg.norm(chord)
    chord=np.cos(delta)*chord+np.sin(delta)*np.cross(axis,chord)
    return np.column_stack((chord,np.cross(axis,chord),axis))


def strut_load(eta,nu_relative,geometry,parameters,folds):
    """四根连杆的轴向/横向阻力；三点积分，保留实际力臂与收拢遮蔽。

    区别于完整仿真：这里不细分水线交点与局部流向反转区间。
    平缓正常起滑时采用低成本近似，快速翻转不作为适用工况。
    """
    from .rigid_body import rotation_321
    tr=parameters['transition'];normal=rotation_321(*eta[3:6])[2]
    nodes=np.array([-np.sqrt(3./5.),0.,np.sqrt(3./5.)])/2.
    weights=np.array([5./9.,8./9.,5./9.])/2.
    total=np.zeros(6)
    for side,fold,rotkey,centerkey,ratekey in (
            ('front',folds[0],'R_f_arm','r_fa','rdot_fa'),
            ('rear',folds[1],'R_r_arm','r_ra','rdot_ra')):
        arm=parameters['geom'][side]['arm'];L,W,H=[arm[k] for k in ('L','W','H')]
        Q=geometry[rotkey];rate=geometry[ratekey]
        fraction=np.clip((fold-parameters['fold']['delta_min'])/
                         (parameters['fold']['delta_max']-parameters['fold']['delta_min']),0.,1.)
        exposure=fraction*fraction*(3.-2.*fraction) if tr['stowed_shield_enable'] else 1.
        centers=[geometry[centerkey],geometry[side+'_secondary_hinge_b']+Q@np.array([L/2.,0.,0.])]
        areas=np.array([W*H,L*H,L*W]);cd=np.array([tr['strut_CD_axial'],tr['strut_CD_normal_y'],tr['strut_CD_normal_z']])
        for center in centers:
            points=center+nodes[:,None]*L*Q[:,0]
            velocity=(nu_relative[:3]+np.cross(nu_relative[3:],points)+(1.+2.*nodes[:,None])*rate)@Q
            depth=eta[2]+points@normal-parameters['surface']['waterline_depth']
            a,b=sorted([abs(normal@Q[:,1])*W/2.,abs(normal@Q[:,2])*H/2.],reverse=True)
            if a+b<1e-12:wet=(depth>=0.).astype(float)
            elif b<1e-12:wet=np.clip(.5+depth/(2.*a),0.,1.)
            else:
                tail=np.maximum(a+b-np.abs(depth),0.)**2/(8.*a*b)
                wet=np.where(np.abs(depth)<=a-b,.5+depth/(2.*a),np.where(depth>0.,1.-tail,tail))
                wet=np.clip(wet,0.,1.)
            if not parameters['surface']['enable']:wet=np.ones(3)
            local=-.5*parameters['env']['rho']*tr['strut_area_scale']*cd*areas*np.abs(velocity)*velocity
            forces=(local@Q.T)*(weights*wet*exposure)[:,None]
            total+=np.r_[forces.sum(axis=0),np.cross(points,forces).sum(axis=0)]
    return total
