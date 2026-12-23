"""公共控制分配。由 V14/V15 模型预测舵效，按行程和速率约束求解加权最小二乘。"""
import numpy as np
from scipy.optimize import lsq_linear,brentq
from auv14.rigid_body import rotation_321,euler_rate_matrix
from auv14.geometry import geometry_state,_ry
from auv14.dynamics import state_transition
from auv14.v14_native import runtime

def limits():
    _,packed,layout=runtime()
    def get(key):
        i,n=layout[key];return packed[i:i+n]
    install=get('geom.main_wing_installation_deg')
    flap=get('main_wings.flap.limit_deg')
    return np.r_[install-flap,-20.,-20.],np.r_[install+flap,20.,20.]

def attached_flow_limits(state,command,parameters,margin_deg=2.):
    """Restrict flap targets to the original model's attached-flow branch.

    The original fallback above alpha_limit has no static flap derivative.
    Local inversion cannot recover a flap already on that branch. Include
    measured mechanism motion and a bound on span/chord flow variation.
    These are controller limits; the original force law is unchanged.
    """
    cfg=parameters['native_v14']
    if cfg.get('model_version')==15:
        from auv14.v15_native import runtime as runtime_v15
        _,packed,layout=runtime_v15()
    else:
        _,packed,layout=runtime()
    def get(key):
        if key in cfg.get('parameter_overrides',{}):
            return np.broadcast_to(np.asarray(cfg['parameter_overrides'][key],float), (int(layout[key][1]),))
        offset,count=layout[key];return packed[offset:offset+count]
    x=np.asarray(state,float);u=np.asarray(command,float)
    folds=cfg.get('measured_fold_deg',u[:2])
    rates=cfg.get('measured_fold_rates_rad_s',[0.,0.])
    geom=geometry_state(*np.deg2rad(folds),parameters,*rates)
    relative=x[6:9]-rotation_321(*x[3:6]).T@np.asarray(parameters['env']['current_n'])
    installation=get('geom.main_wing_installation_deg')
    hinge=np.arccos(2*get('main_wings.flap_chord_ratio')-1)
    effectiveness=(1-(hinge-np.sin(hinge))/np.pi)*get('main_wings.flap_span_ratio')*get('main_wings.flap_efficiency')
    alpha_limit=get('main_wings.alpha_limit_rad')-np.deg2rad(margin_deg)
    zero=get('main_wings.alpha_zero_rad')
    lower,upper=limits();alpha=[];available=[]
    for i,key in enumerate(('fwl','fwr','rwl','rwr')):
        side='front' if i<2 else 'rear'
        wing=parameters['geom'][side]['wing']
        Q=geom['R_w'+key[0]+key[-1]]@_ry(np.deg2rad(installation[i]))
        flow=Q.T@(relative+np.cross(x[9:12],geom['r_'+key])+geom['rdot_'+key])
        angle=np.arctan2(flow[2],flow[0])-zero[i]
        omega=x[9:12].copy()
        if wing['chord_follows_arm']:omega[1]+=(-rates[0] if i<2 else rates[1])
        variation=np.linalg.norm(omega)*np.hypot(wing['chord'],wing['span']/2)/2
        spread=np.arcsin(min(variation/max(np.hypot(flow[0],flow[2]),1e-6),1.))
        lo=installation[i]+np.rad2deg((-alpha_limit[i]-angle+spread)/effectiveness[i])
        hi=installation[i]+np.rad2deg((alpha_limit[i]-angle-spread)/effectiveness[i])
        feasible=bool(flow[0]>.1 and max(lower[i],lo)<=min(upper[i],hi))
        if feasible:lower[i]=max(lower[i],lo);upper[i]=min(upper[i],hi)
        elif flow[0]>.1:
            # No attached target is reachable mechanically: move toward the
            # minimum effective incidence instead of following a zero Jacobian.
            recovery=float(np.clip(installation[i]-np.rad2deg(angle/effectiveness[i]),lower[i],upper[i]))
            lower[i]=upper[i]=recovery
        alpha.append(float(angle));available.append(feasible)
    # The original rudder clips CY rather than stalling. A local Jacobian is
    # also zero beyond that plateau, so bound deflection around the local flow
    # direction and recover toward it under the same servo slew constraint.
    axis=get('rudder.axis_b');axis=axis/np.linalg.norm(axis)
    chord=get('rudder.chord0_b');chord=chord-axis*np.dot(chord,axis)
    chord=chord/np.linalg.norm(chord);normal=np.cross(axis,chord)
    flow=relative+np.cross(x[9:12],get('rudder.position_b'))
    uc,un=np.dot(flow,chord),np.dot(flow,normal)
    if uc>.1:
        center=np.rad2deg(np.arctan2(un,uc))
        half=np.rad2deg(get('rudder.CY_max')[0]/get('rudder.CL_alpha')[0])-margin_deg
        lo,hi=max(lower[4],center-half),min(upper[4],center+half)
        if lo<=hi:lower[4],upper[4]=lo,hi
        else:lower[4]=upper[4]=np.clip(center,lower[4],upper[4])
    return lower,upper,{'wing_alpha_rad':alpha,'attached_target_available':available}

def allocate(state,command,parameters,actual,desired,dt,weights=(2.,4.,3.,2.),rate=90.,regularization=.01,rudder_rate=None,rudder_target=None,surge_acceleration=None,paired_thrust=False,*,foil_only=False):
    """With foil_only, optimize four wings and evaluate both rudders at neutral."""
    if foil_only and (rudder_target is not None or surge_acceleration is not None):
        raise ValueError("foil_only requires independent speed control and neutral rudders")
    x=np.asarray(state,float);u=np.asarray(command,float);p=dict(parameters,takeoff=dict(parameters.get('takeoff',{})),fixed_prop=dict(parameters.get('fixed_prop',{})));a0=np.asarray(actual,float)
    lower,upper=limits();a0=np.clip(a0,lower,upper)
    coupled=surge_acceleration is not None
    if coupled:
        # Normalize RPM to thousands so the speed column has a comparable
        # scale to surface degrees. Solve thrust and pitch together: changing
        # the lowered pod thrust after flap allocation adds an uncommanded
        # pitch moment and can excite a growing speed/height oscillation.
        a0=np.r_[a0,np.clip(u[2],0.,6800.)/1000.]
        lower=np.r_[lower,0.];upper=np.r_[upper,6.8]
        desired=np.r_[desired,float(surge_acceleration)]
        weights=(*weights,3.)
    rates=np.r_[np.full(4,rate),np.full(2,rate if rudder_rate is None else rudder_rate)]
    safe_lower,safe_upper,envelope=attached_flow_limits(x,u,p) if p['native_v14'].get('attached_flow_limits_enable',False) else (*limits(),{})
    if coupled:
        rates=np.r_[rates,6.8/dt]
        safe_lower=np.r_[safe_lower,0.];safe_upper=np.r_[safe_upper,6.8]
    # Keep the servo slew limit even when the current flap lies outside the
    # attached interval; recover toward its closest boundary over several ticks.
    lo=np.clip(safe_lower,a0-rates*dt,a0+rates*dt)
    hi=np.clip(safe_upper,a0-rates*dt,a0+rates*dt)
    lo=np.maximum(lo,lower);hi=np.minimum(hi,upper)
    if rudder_target is not None:
        # A lateral-state feedback loop may own the main rudder. Preserve
        # physical travel/slew even when the local CY derivative is zero.
        target=float(np.clip(rudder_target, max(lower[4],a0[4]-rates[4]*dt),
                             min(upper[4],a0[4]+rates[4]*dt)))
        lo[4]=hi[4]=target
    if foil_only:
        # Remove both columns before differencing and solving. A zero initial
        # guess alone would still let the solver use immersed rudders.
        a0,lo,hi,upper = a0[:4],lo[:4],hi[:4],upper[:4]
    R=rotation_321(*x[3:6]);E=euler_rate_matrix(*x[3:5]);nu=x[6:12];erate=E@nu[3:]
    eps=1e-6;Edot=(euler_rate_matrix(x[3]+eps*erate[0],x[4]+eps*erate[1])-euler_rate_matrix(x[3]-eps*erate[0],x[4]-eps*erate[1]))/(2*eps)
    cache={}
    def outputs(a):
        p['takeoff']['main_foil_total_incidence_deg']=a[:4].tolist()
        c=u.copy()
        c[3],c[9] = (0.,0.) if foil_only else a[4:6]
        if coupled:
            c[2]=a[6]*1000.
            if paired_thrust:p['fixed_prop']['rpm']=c[2]
        nd=state_transition(x,c,dt,p,None,False,evaluation_cache=cache)[6:12]
        result=np.r_[R[2]@(nd[:3]+np.cross(nu[3:],nu[:3])),E@nd[3:]+Edot@nu[3:]]
        return np.r_[result,nd[0]] if coupled else result
    w=np.sqrt(weights);a=a0.copy();success=True
    for _ in range(3):
        base=outputs(a);J=np.empty((len(desired),len(a)))
        for i in range(len(a)):
            size=.01 if i==6 else .25
            step=size if a[i]<upper[i]-size else -size
            probe=a.copy();probe[i]+=step;J[:,i]=(outputs(probe)-base)/step
        matrix=np.vstack([w[:,None]*J,regularization*np.eye(len(a))])
        rhs=np.r_[w*(np.asarray(desired)-base),-regularization*(a-a0)]
        fit=lsq_linear(matrix,rhs,bounds=(lo-a-1e-10,hi-a+1e-10),tol=1e-8,max_iter=50)
        candidate=np.clip(a+fit.x,lo,hi);success &= bool(fit.success)
        if np.linalg.norm(candidate-a)<1e-4:a=candidate;break
        a=candidate
    achieved=outputs(a)
    diagnostic={'desired_acceleration':np.asarray(desired)[:4],'achieved_acceleration':achieved[:4],
        'allocation_residual':achieved[:4]-np.asarray(desired)[:4],'solver_success':success,
        'surface_jacobian':J[:4,:6],'native_v14':True,**envelope}
    if coupled:
        diagnostic.update(propeller_rpm=float(a[6]*1000.),surge_desired_acceleration=float(desired[4]),
            surge_achieved_acceleration=float(achieved[4]),coupled_speed_allocation=True)
    # Keep the six-angle command interface for all callers.
    return (np.r_[a,0.,0.] if foil_only else a[:6]),diagnostic

def speed_rpm(state,command,parameters,dt,target_acceleration,minimum=0.,maximum=6800.,paired=False):
    p=dict(parameters,takeoff=dict(parameters.get('takeoff',{})),fixed_prop=dict(parameters.get('fixed_prop',{})));u=np.asarray(command,float).copy();cache={};values={}
    def residual(rpm):
        if rpm in values:return values[rpm]
        u[2]=rpm
        if paired:p['fixed_prop']['rpm']=rpm
        values[rpm]=float(state_transition(state,u,dt,p,None,False,evaluation_cache=cache)[6]-target_acceleration)
        return values[rpm]
    # Try a local bracket first; retain the original physical bounds and
    # root tolerance, with full-range fallback for startup/large transients.
    center=float(np.clip(command[2],minimum,maximum))
    lo=max(minimum,center-150.);hi=min(maximum,center+150.)
    if lo<hi and residual(lo)<=0<=residual(hi):
        return float(brentq(residual,lo,hi,xtol=.1,maxiter=30))
    low,high=residual(minimum),residual(maximum)
    if low>=0:return float(minimum)
    if high<=0:return float(maximum)
    return float(brentq(residual,minimum,maximum,xtol=.1,maxiter=30))
