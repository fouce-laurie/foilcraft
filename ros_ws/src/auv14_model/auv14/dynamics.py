"""Continuous V8 six degree of freedom model.

Equations and conventions follow ``native/auv_dynamics_kernel.m``. Optional
force terms are represented as named components in diagnostics to make parity
gaps visible while the migration ledger advances.
"""
import numpy as np
from .rigid_body import rotation_321,euler_rate_matrix,skew
from .geometry import geometry_state,mass_properties
from .buoyancy import lookup_buoyancy,mesh_buoyancy

def _clip(x,a,b): return np.minimum(np.maximum(x,a),b)
def _smooth(x): x=_clip(x,0,1); return x*x*(3-2*x)
def _wrap_half_pi(a): return np.arctan2(np.sin(a),abs(np.cos(a)))
def _unit(x):
    x=np.asarray(x,float); n=np.linalg.norm(x); return x/n if n>1e-12 else np.array([1.,0,0])

def _fraction(eta,r,R,size,P):
    Rbn=rotation_321(*eta[3:6]); z=eta[2]+Rbn[2]@r; half=.5*np.sum(np.abs((Rbn@R)[2])*np.asarray(size))
    return float(_clip((z+half-P['surface']['waterline_depth'])/max(2*half,1e-6),0,1))

def _foil(v0,omega,r,R,hydro,foil,inc,imm,P,H=None,rdot=None,normal_b=None):
    if hydro.get("v14") is not None:
        from .v14_nominal import main_wing_load
        return main_wing_load(v0,omega,r,R,hydro,foil,inc,imm,P,H,
            np.zeros(3) if rdot is None else rdot,normal_b)
    rdot=np.zeros(3) if rdot is None else np.asarray(rdot); vc=np.asarray(v0)+np.cross(omega,r)+rdot; vl=R.T@vc
    V=np.linalg.norm(vl); Vxz=np.hypot(vl[0],vl[2]); S=foil['span']*foil['chord']; result={'lift_N':0.,'drag_N':0.,'alpha_rad':0.,'CL':0.,'CD':0.,'immersion':imm}
    if not hydro['enable'] or V<1e-9 or Vxz<1e-9 or imm<=0:return np.zeros(6),result
    alpha=_wrap_half_pi(hydro['incidence']+inc+np.arctan2(vl[2],vl[0])); h=P['hydro']; at=np.asarray(h['foil_alpha_deg']); ct=np.asarray(h['foil_CL']); post=False
    if h['foil_table_enable'] and len(at)>=2:
        limit=min(np.max(at),-np.min(at)); ad=np.rad2deg(alpha); query=np.clip(ad,-limit,limit)
        if h['foil_table_enforce_symmetry']:
            cl=np.sign(ad)*.5*(np.interp(abs(query),at,ct)-np.interp(-abs(query),at,ct))
        else:cl=np.interp(query,at,ct)
        ast=np.deg2rad(limit)
    else: ast=hydro['alpha_stall']; cl=hydro['CL_alpha']*np.clip(alpha,-ast,ast)
    cl=float(np.clip(cl,-hydro['CL_max'],hydro['CL_max']))
    if abs(alpha)>ast:
        s,c=np.sin(ast),np.cos(ast); a2=(abs(cl)-h['foil_CD90']*s*c)*s/max(c*c,1e-9); a=abs(alpha)
        cl=np.sign(alpha)*(.5*h['foil_CD90']*np.sin(2*a)+a2*c*c/max(np.sin(a),1e-9)); cl=float(np.clip(cl,-hydro['CL_max'],hydro['CL_max'])); post=True
    atd=np.asarray(h['foil_CD_alpha_deg']); ctd=np.asarray(h['foil_CD']); acd=ast
    if h['foil_table_enable'] and len(atd)>=2:
        atd,ix=np.sort(atd),np.argsort(atd); ctd=ctd[ix]; lim=min(np.max(atd),-np.min(atd)); qd=np.clip(np.rad2deg(alpha),-lim,lim)
        cd=float(np.interp(abs(qd),atd,ctd) if h['foil_table_enforce_symmetry'] else np.interp(qd,atd,ctd)); acd=np.deg2rad(lim)
    else:cd=hydro['CD0']+hydro['K']*cl**2
    if abs(alpha)>acd:
        b2=(cd-h['foil_CD90']*np.sin(acd)**2)/max(np.cos(acd),1e-9); cd=max(h['foil_CD90']*np.sin(abs(alpha))**2+b2*np.cos(abs(alpha)),0); post=True
    speed_gate=_smooth((Vxz-h['min_speed'])/max(h['foil_speed_blend_width'],1e-6)); q=.5*P['env']['rho']*V**2
    if H is not None:
        mu=max(H,0)/max(foil['chord'],1e-6); KL=1-(1-h['glide_KL_min'])*np.exp(-mu/max(h['glide_KL_depth'],1e-6)); KD=1+(h['glide_KD_surface']-1)*np.exp(-mu/max(h['glide_KD_depth'],1e-6))
    else:mu=np.nan;KL=KD=1
    lift=q*S*imm*cl*KL*speed_gate; drag=q*S*imm*cd*KD*speed_gate; edir=-vl/max(V,1e-12); elift=np.array([vl[2],0,-vl[0]])/max(Vxz,1e-12)
    fl=lift*elift+drag*edir; fl[1]-=.5*P['env']['rho']*S*imm*hydro['Cy']*vl[1]*abs(vl[1]); F=R@fl
    tau=np.r_[F,np.cross(r,F)+R@np.array([0,q*S*imm*foil['chord']*hydro['CM0']*speed_gate,0])]
    result.update(lift_N=lift,drag_N=drag,alpha_rad=alpha,CL=cl,CD=cd,post_stall=post,mu=mu)
    return tau,result

def _propeller_submergence(eta, Rbn, point, axis, diameter, P):
    """V14 Minsaas thrust loss from shaft depth and geometric disk wet area."""
    if not P['surface']['enable']:
        return {'disk_wet_fraction': 1., 'beta_T': 1., 'beta_Q': 1.,
                'shaft_depth_m': np.nan, 'submergence_ratio': np.nan}
    position_n = np.asarray(eta[:3]) + Rbn @ np.asarray(point)
    axis_n = _unit(Rbn @ _unit(axis))
    shaft_depth = float(position_n[2] - P['surface']['waterline_depth'])
    radius = max(float(diameter), 0.) / 2.
    ratio = shaft_depth / max(radius, 1e-12)
    vertical_radius = radius * np.sqrt(max(0., 1. - axis_n[2]**2))
    if vertical_radius < 1e-12:
        wet = float(shaft_depth >= 0.)
    else:
        u = float(np.clip(shaft_depth / vertical_radius, -1., 1.))
        wet = float((np.arccos(-u) + u*np.sqrt(max(0., 1.-u*u))) / np.pi)
    loss = P['prop_loss']
    if ratio < loss['zero_depth_ratio']:
        beta = 0.
    elif ratio >= loss['full_depth_ratio']:
        beta = 1.
    else:
        beta = float(np.clip(1. - loss['coefficient'] *
                             max(0., 1. - loss['depth_coefficient']*ratio)**loss['exponent'],
                             0., 1.))
    if wet == 0.:
        beta = 0.
    if not P['transition']['prop_immersion_enable']:
        beta = 1.
    return {'disk_wet_fraction': wet, 'beta_T': beta,
            'beta_Q': beta**loss['torque_exponent'],
            'shaft_depth_m': shaft_depth, 'submergence_ratio': ratio}

def _prop(nur,nu,point,point_rate,axis,diameter,rpm,P,submergence,settings=None):
    cfg=P['prop'] if settings is None else settings; axis=_unit(axis); n=rpm/60; T=Q=J=0.; KT=cfg['KT0']
    direct=cfg.get('direct_thrust_enable',False)
    if cfg.get('enable',True) and direct:T=cfg.get('direct_thrust_N',0.);J=KT=np.nan
    elif cfg.get('enable',True) and abs(n)>1e-8:
        v=nur[:3]+np.cross(nu[3:],point)+point_rate; va=v@axis; vt=np.linalg.norm(v-va*axis); eff=va+np.sign(n)*cfg.get('oblique_inflow_factor',0)*vt
        J=np.clip(eff/(n*max(diameter,1e-6)),-cfg['J_max'],cfg['J_max']); KT=np.clip(cfg['KT0']+cfg['KT1']*J+cfg['KT2']*J**2,cfg['KT_min'],cfg['KT_max'])
        T=cfg['thrust_scale']*P['env']['rho']*diameter**4*KT*n*abs(n); Q=cfg['torque_scale']*P['env']['rho']*diameter**5*cfg['KQ0']*n*abs(n)
        if n<0:T*=cfg['reverse_efficiency'];Q*=cfg['reverse_efficiency']
        T=float(np.clip(T,cfg['T_min'],cfg['T_max'])); T=0 if abs(T)<cfg['deadband'] else T
        if cfg.get('counter_rotating_enable',False):Q*=cfg.get('residual_torque_fraction',0)
    # Match V14: clip fully immersed thrust first, then apply Minsaas.
    # The correction also applies to direct-thrust mode; torque uses its own exponent.
    T*=submergence['beta_T']; Q*=submergence['beta_Q']
    F=T*axis; return np.r_[F,np.cross(point,F)-Q*axis],T,Q,J,KT

def _rudder(v0,omega,r,delta,rud,imm,P,H=None,rdot=None):
    tau=np.zeros(6)
    if not rud.get('enable',True) or imm<=0:return tau
    axis=_unit(rud['axis_b']); chord=np.asarray(rud['chord0_b'],float); chord=_unit(chord-axis*(chord@axis)); normal=_unit(np.cross(axis,chord)); v=np.asarray(v0)+np.cross(omega,r)+(0 if rdot is None else rdot); vp=v-axis*(v@axis); speed=np.linalg.norm(vp)
    if speed<P['hydro']['min_speed']:return tau
    alpha=_wrap_half_pi(delta-np.arctan2(vp@normal,vp@chord)); cy=np.clip(rud['CL_alpha']*alpha,-rud['CY_max'],rud['CY_max']); q=.5*P['env']['rho']*speed**2; KL=KD=1.
    if H is not None:
        mu=max(H,0)/max(rud['chord'],1e-6); KL=1-(1-P['hydro']['glide_KL_min'])*np.exp(-mu/max(P['hydro']['glide_KL_depth'],1e-6)); KD=1+(P['hydro']['glide_KD_surface']-1)*np.exp(-mu/max(P['hydro']['glide_KD_depth'],1e-6))
    lift=q*rud['area']*imm*cy*KL; drag=q*rud['area']*imm*(rud['CD0']+rud['induced_drag_factor']*cy**2)*KD; edir=-vp/speed; elift=_unit(-np.cross(axis,edir)); F=drag*edir+lift*elift
    return np.r_[F,np.cross(r,F)]

def _drag(rho,cd,area,v,omega,r,rdot=None):
    vl=v+np.cross(omega,r)+(np.zeros(3) if rdot is None else rdot); speed=np.linalg.norm(vl)
    if area<=0 or speed<1e-9:return np.zeros(6)
    F=-.5*rho*cd*area*speed*vl; return np.r_[F,np.cross(r,F)]

def _submerged_state(eta, geom, P, cmd, full_volume):
    """Return the same submerged volume, center and immersion used by V8."""
    if P['buoy']['mesh_enable']:
        Vsub, rb, imm, meta = mesh_buoyancy(eta, P)
        return Vsub, rb, imm, float(np.clip(imm, 0, 1)), meta
    if P['buoy']['csv_enable'] and not P['buoy']['linear_enable']:
        Vsub, rb, imm, meta = lookup_buoyancy(eta, P)
        return Vsub, rb, imm, float(np.clip(imm, 0, 1)), meta

    volumes=P['buoy']['volume']; names=('hull','front_arm','front_wing','rear_arm','rear_wing','prop')
    V=np.array([volumes[k] for k in names]+[P['midwing']['volume_each']]*2+[0.,0.])
    if P['ballast']['external_displacement_volume_enable']:
        V[8:10]=[P['vbs']['front']['area']*cmd['tank_front'],
                 P['vbs']['rear']['area']*cmd['tank_rear']]
    pos=[P['geom']['hull']['center_b'],geom['r_fa'],geom['r_fw'],geom['r_ra'],geom['r_rw'],
         geom['r_prop'],geom['r_mid_port'],geom['r_mid_starboard'],
         P['vbs']['front']['position_b'],P['vbs']['rear']['position_b']]
    mats=[np.eye(3),geom['R_f_arm'],geom['R_wf'],geom['R_r_arm'],geom['R_wr'],geom['R_prop'],
          geom['R_mid_port'],geom['R_mid_starboard'],np.eye(3),np.eye(3)]
    sizes=[[P['geom']['hull'][k] for k in ('L','W','H')],
           [P['geom']['front']['arm'][k] for k in ('L','W','H')],
           [P['geom']['front']['wing'][k] for k in ('chord','span','thickness')],
           [P['geom']['rear']['arm'][k] for k in ('L','W','H')],
           [P['geom']['rear']['wing'][k] for k in ('chord','span','thickness')],
           [P['geom']['prop'][k] for k in ('length','housing_diameter','housing_diameter')]]
    sizes += [[P['geom']['midwing'][k] for k in ('chord','span','thickness')]]*2
    sizes += [[P['vbs']['characteristic_height']]*3]*2
    submerged=np.ones(10) if not P['surface']['enable'] else np.array(
        [_fraction(eta,pos[i],mats[i],sizes[i],P) for i in range(10)])
    if P['buoy']['linear_enable']:
        hull_height=P['buoy']['linear_hull_height']
        hout=np.clip(hull_height*(1-submerged[0]),0,hull_height)
        lam=1-hout/max(hull_height,1e-12)
        force=np.clip(P['buoy']['linear_min_force']+lam*(P['buoy']['linear_max_force']-
            P['buoy']['linear_min_force']),min(P['buoy']['linear_min_force'],P['buoy']['linear_max_force']),
            max(P['buoy']['linear_min_force'],P['buoy']['linear_max_force']))
        Vsub=force/max(P['env']['rho']*P['env']['g'],1e-12)
        rb=np.asarray(P['buoy']['linear_cb_b'])
        imm=Vsub/max(P['buoy']['linear_max_force']/(P['env']['rho']*P['env']['g']),1e-12)
    else:
        Vsub=float(V@submerged)
        rb=(np.asarray(pos,float).T@(V*submerged))/Vsub if Vsub>1e-12 else np.asarray(P['buoy']['hull_cb_b'])
        imm=float(np.clip(Vsub/max(full_volume,1e-12),0,1))
    return Vsub, rb, imm, float(np.clip(submerged[0],0,1)), \
        {'source':'component_box_fallback','full_volume':full_volume}

def _relative_joint_momentum(geom, rates, P):
    """V14-compatible relative momentum of the two folding assemblies."""
    r=np.column_stack((geom['r_fa'],geom['r_fw'],geom['r_ra'],geom['r_rw'],
                       geom['r_prop'],geom['r_fixed_prop']))
    d=np.column_stack((geom['rdot_fa'],.5*(geom['rdot_fwl']+geom['rdot_fwr']),
                       geom['rdot_ra'],.5*(geom['rdot_rwl']+geom['rdot_rwr']),
                       geom['rdot_prop'],geom['rdot_fixed_prop']))
    masses=np.array([P['mass']['front_arm'],P['mass']['front_wing'],
                     P['mass']['rear_arm'],P['mass']['rear_wing'],
                     P['mass']['prop'],P['fixed_prop']['mass_kg']],float)
    inertias=[
        geom['R_f_arm']@np.asarray(P['mass']['inertia_front_arm'])@geom['R_f_arm'].T,
        geom['R_mass_wf']@np.asarray(P['mass']['inertia_front_wing'])@geom['R_mass_wf'].T,
        geom['R_r_arm']@np.asarray(P['mass']['inertia_rear_arm'])@geom['R_r_arm'].T,
        geom['R_mass_wr']@np.asarray(P['mass']['inertia_rear_wing'])@geom['R_mass_wr'].T,
        np.asarray(P['mass']['inertia_prop'],float),
        geom['R_fixed_prop']@np.asarray(P['fixed_prop']['inertia_b'])@geom['R_fixed_prop'].T]
    spin=np.array([0.,-rates[0]*bool(P['geom']['front']['wing']['chord_follows_arm']),
                   0.,rates[1]*bool(P['geom']['rear']['wing']['chord_follows_arm']),0.,0.])
    h=np.zeros(6)
    for k in range(6):
        momentum=masses[k]*d[:,k]
        h+=np.r_[momentum,np.cross(r[:,k],momentum)+inertias[k]@np.array([0.,spin[k],0.])]
    return h

def _joint_reaction(nu, cmd, geom, P, fold_rates, fold_accels, mass_parameters):
    """Port of V14 auv_force_joint_reaction for V8's lumped moving masses."""
    q=np.array([cmd['fold_f'],cmd['fold_r']],float)
    v=np.asarray(fold_rates,float).reshape(2).copy()
    a=np.asarray(fold_accels,float).reshape(2).copy()
    for k in range(2):
        if ((q[k]<=P['fold']['delta_min'] and a[k]<0.) or
            (q[k]>=P['fold']['delta_max'] and a[k]>0.)):
            a[k]=0.
    if not np.any(v) and not np.any(a):
        return np.zeros(6),np.zeros((6,6)),np.zeros(6)
    step=1e-5
    qp=np.clip(q+step*v+.5*step**2*a,P['fold']['delta_min'],P['fold']['delta_max'])
    qm=np.clip(q-step*v+.5*step**2*a,P['fold']['delta_min'],P['fold']['delta_max'])
    vp=v+step*a; vm=v-step*a
    gp=geometry_state(qp[0],qp[1],P,*vp)
    gm=geometry_state(qm[0],qm[1],P,*vm)
    cp=dict(cmd,fold_f=qp[0],fold_r=qp[1])
    cm=dict(cmd,fold_f=qm[0],fold_r=qm[1])
    Mdot=(mass_properties(gp,mass_parameters,command=cp)['MRB']-
          mass_properties(gm,mass_parameters,command=cm)['MRB'])/(2*step)
    h=_relative_joint_momentum(geom,v,P)
    hdot=(_relative_joint_momentum(gp,vp,P)-_relative_joint_momentum(gm,vm,P))/(2*step)
    transport=np.r_[np.cross(nu[3:],h[:3]),
                    np.cross(nu[:3],h[:3])+np.cross(nu[3:],h[3:])]
    return -Mdot@nu-hdot-transport,Mdot,h

def state_transition(state, command, dt, params=None, ballast=None, return_diagnostics=True,
                     fold_rates=None, fold_accels=None, evaluation_cache=None):
    """Compute V8 state derivative from the current 12-state and 12-input vectors.

    Commands: front/rear fold deg, rpm, rudder deg, front/rear total incidence
    deg, port/starboard midwing deg, glide deployment/rudder, tank strokes.
    """
    P=default_parameters() if params is None else params
    if P.get('native_v14',{}).get('enable',False):
        from .v14_native import state_transition as original_v14
        return original_v14(state,command,dt,P,ballast,return_diagnostics,fold_rates,fold_accels,evaluation_cache)
    x=np.asarray(state,float).reshape(12); u=np.asarray(command,float).reshape(12)
    if not np.isfinite(x).all() or not np.isfinite(u).all() or not np.isfinite(dt) or dt<=0:raise ValueError('state, command and dt must be finite; dt>0')
    if P.get('drainage',{}).get('enable',False):
        P['drainage']['normal_b']=rotation_321(*x[3:6])[2].tolist()
    eta=x[:6]; nu=x[6:]; Rbn=rotation_321(*eta[3:]); Te=euler_rate_matrix(eta[3],eta[4],P['model']['cos_theta_min']); etadot=np.r_[Rbn@nu[:3],Te@nu[3:]]
    curr=Rbn.T@np.asarray(P['env']['current_n']); nur=np.r_[nu[:3]-curr,nu[3:]]
    hf,hr=P['hydro']['front'],P['hydro']['rear']; rlim=P['rudder']['delta_limit']; glim=P['glide_tail']['delta_limit']
    cmd={'fold_f':np.deg2rad(np.clip(u[0],np.rad2deg(P['fold']['delta_min']),np.rad2deg(P['fold']['delta_max']))),'fold_r':np.deg2rad(np.clip(u[1],np.rad2deg(P['fold']['delta_min']),np.rad2deg(P['fold']['delta_max']))),'rpm':np.clip(u[2],P['prop']['rpm_min'],P['prop']['rpm_max']),'rudder':np.deg2rad(np.clip(u[3],-np.rad2deg(rlim),np.rad2deg(rlim))),'inc_f':np.deg2rad(np.clip(u[4],hf['total_incidence_min_deg'],hf['total_incidence_max_deg']))-hf['incidence'],'inc_r':np.deg2rad(np.clip(u[5],hr['total_incidence_min_deg'],hr['total_incidence_max_deg']))-hr['incidence'],'glide_deploy':np.clip(u[8],0,1),'glide_rudder':np.deg2rad(np.clip(u[9],-np.rad2deg(glim),np.rad2deg(glim))),'tank_front':np.clip(u[10],P['vbs']['front']['stroke_min'],P['vbs']['front']['stroke_max']),'tank_rear':np.clip(u[11],P['vbs']['rear']['stroke_min'],P['vbs']['rear']['stroke_max'])}
    if fold_rates is None:
        tr=P['transition']
        fold_rates=[tr['fold_rate_f'] if np.isfinite(tr['fold_rate_f']) else 0.,
                    tr['fold_rate_r'] if np.isfinite(tr['fold_rate_r']) else 0.]
    fold_rates=np.asarray(fold_rates,float).reshape(2)
    if not np.isfinite(fold_rates).all():raise ValueError('fold_rates must be finite')
    cmd['fold_rate_f'],cmd['fold_rate_r']=fold_rates
    # A control allocation evaluates several actuator candidates at one frozen
    # measured state. Its caller owns this cache and discards it every cycle.
    # Never reuse it after changing state, folds, tank strokes or model data.
    def reuse(key, calculate):
        if evaluation_cache is None:return calculate()
        if key not in evaluation_cache:evaluation_cache[key]=calculate()
        return evaluation_cache[key]
    geom=reuse('geometry',lambda:geometry_state(cmd['fold_f'],cmd['fold_r'],P,*fold_rates))
    # Mass helper reads default ballast states; expose an explicit copy for dynamic tank states.
    mp=P
    if ballast is not None:
        front,rear=np.asarray(ballast,float).reshape(2)
        mp=dict(P,ballast=dict(P['ballast'],mass_front=front,mass_rear=rear))
    m=reuse('mass',lambda:mass_properties(geom,mp,command=cmd)); mass=m['mass']; rg=m['cg_b']; io=m['inertia_origin_b']; MRB=m['MRB']
    if fold_accels is None:
        tr=P['transition']
        fold_accels=[tr.get('fold_accel_f',0.),tr.get('fold_accel_r',0.)]
    fold_accels=np.asarray(fold_accels,float).reshape(2)
    if not np.isfinite(fold_accels).all():raise ValueError('fold_accels must be finite')
    Vsub,rb,imm,f_hull,bmeta=reuse('submerged',lambda:_submerged_state(eta,geom,P,cmd,m['external_volume']))
    sizes=[np.array([P['geom'][s]['wing'][k] for k in ('chord','span','thickness')]) for s in ('front','rear')]
    imw=[]
    for r,R,size in [(geom['r_fwl'],geom['R_wfl'],sizes[0]/[1,2,1]),(geom['r_fwr'],geom['R_wfr'],sizes[0]/[1,2,1]),(geom['r_rwl'],geom['R_wrl'],sizes[1]/[1,2,1]),(geom['r_rwr'],geom['R_wrr'],sizes[1]/[1,2,1])]:imw.append(_fraction(eta,r,R,size,P))
    foldmean=.5*(cmd['fold_f']+cmd['fold_r']); U=P['unified']; foldw=_smooth((foldmean-P['mode']['hydrofoil_fold_min'])/max(U['fold_transition_width'],1e-6)); deploy=_smooth((foldmean-U['main_foil_activation_start'])/max(U['main_foil_activation_full']-U['main_foil_activation_start'],U['fold_transition_width'])); foilw=U['main_foil_folded_effectiveness']+(1-U['main_foil_folded_effectiveness'])*deploy
    hull_under=_smooth((f_hull-U['hull_immersion_low'])/max(U['hull_immersion_high']-U['hull_immersion_low'],1e-6)) if P['surface']['enable'] else 1
    MA_scale=max(U['added_mass_floor']+(1-U['added_mass_floor'])*imm,
                 P['transition']['MA_mass_floor'])
    MA=np.asarray(P['hydro']['MA'])*MA_scale
    MA_dot=np.zeros((6,6)); immersion_rate=0.
    tr=P['transition']
    component_added_mass=bool(P['hydro'].get('v14_nominal_enable') and P.get('added_mass'))
    if tr['MA_dot_enable'] and not component_added_mass:
        if tr['MA_dot_auto_enable']:
            h=max(float(tr['MA_dot_fd_step']),1e-7)
            eta_plus=eta+h*etadot; eta_minus=eta-h*etadot
            plus_cmd=dict(cmd); minus_cmd=dict(cmd)
            plus_cmd['fold_f']=np.clip(cmd['fold_f']+h*fold_rates[0],P['fold']['delta_min'],P['fold']['delta_max'])
            plus_cmd['fold_r']=np.clip(cmd['fold_r']+h*fold_rates[1],P['fold']['delta_min'],P['fold']['delta_max'])
            minus_cmd['fold_f']=np.clip(cmd['fold_f']-h*fold_rates[0],P['fold']['delta_min'],P['fold']['delta_max'])
            minus_cmd['fold_r']=np.clip(cmd['fold_r']-h*fold_rates[1],P['fold']['delta_min'],P['fold']['delta_max'])
            plus_geom=geometry_state(plus_cmd['fold_f'],plus_cmd['fold_r'],P,*fold_rates)
            minus_geom=geometry_state(minus_cmd['fold_f'],minus_cmd['fold_r'],P,*fold_rates)
            plus_volume=reuse('plus_volume',lambda:mass_properties(plus_geom,mp,command=plus_cmd)['external_volume'])
            minus_volume=reuse('minus_volume',lambda:mass_properties(minus_geom,mp,command=minus_cmd)['external_volume'])
            plus_imm=reuse('plus_immersion',lambda:_submerged_state(eta_plus,plus_geom,P,plus_cmd,plus_volume)[2])
            minus_imm=reuse('minus_immersion',lambda:_submerged_state(eta_minus,minus_geom,P,minus_cmd,minus_volume)[2])
            immersion_rate=float((plus_imm-minus_imm)/(2*h))
            if not np.isfinite(immersion_rate):immersion_rate=0.
            scale_rate=(1-U['added_mass_floor'])*immersion_rate
            if imm<=tr['MA_mass_floor'] and scale_rate<0:scale_rate=0.
            if imm>=1 and scale_rate>0:scale_rate=0.
            MA_dot=scale_rate*np.asarray(P['hydro']['MA'])
        configured=np.asarray(tr.get('MA_dot',np.zeros((6,6))),float)
        if configured.shape==(6,6):MA_dot=MA_dot+configured
    if component_added_mass:
        from .v14_added_mass import nominal_added_mass_matrices
        MA,MA_dot=reuse('component_added_mass',lambda:nominal_added_mass_matrices(
            x,geom,P,cmd,fold_rates))
    M=MRB+MA
    tau_joint,MRB_dot,joint_momentum=reuse('joint',lambda:_joint_reaction(
        nu,cmd,geom,P,fold_rates,fold_accels,mp))
    grav=Rbn.T@np.array([0,0,mass*P['env']['g']]); buoyforce=Rbn.T@np.array([0,0,-P['env']['rho']*P['env']['g']*Vsub]); neutral=0
    if P['buoy']['full_submerged_neutral_enable'] and not P['surface']['hydrofoil_only_enable']:neutral=_smooth((imm-P['buoy']['neutral_blend_start'])/max(1-P['buoy']['neutral_blend_start'],1e-6))
    if neutral: buoyforce=(1-neutral)*buoyforce+neutral*Rbn.T@np.array([0,0,-mass*P['env']['g']])
    tau_restore=np.r_[grav+buoyforce,np.cross(rg,grav)+np.cross(rb,buoyforce)]
    rref=np.asarray(P['hydro']['hull_damping_reference_b']); H=np.block([[np.eye(3),-skew(rref)],[np.zeros((3,3)),np.eye(3)] ])
    if P['hydro'].get('v14_nominal_enable'):
        heave_ref=P['geom']['hull']['center_b']
        H[2,3:]=[heave_ref[1],-heave_ref[0],0.]
    nuh=H@nur; D=np.diag(P['hydro']['hull_damping_fraction']*(np.asarray(P['hydro']['Dlin_diag'])+np.asarray(P['hydro']['Dquad_diag'])*abs(nuh))); tau_damp=-f_hull*H.T@D@nuh
    components={'restoring':tau_restore,'hull_damping':tau_damp}
    components['joint_reaction']=tau_joint
    current_transport=MA@np.r_[-np.cross(nu[3:],curr),np.zeros(3)]
    components['current_transport']=current_transport
    components['added_mass_rate']=-MA_dot@nur
    # The stern propeller remains submerged after the hull starts foiling.
    # Using hull immersion here incorrectly cut thrust to zero as soon as the
    # hull cleared the surface, before the propeller itself left the water.
    prop_cfg=P['prop']; prop_geom=P['geom']['prop']; prop_size=[prop_geom['length'],prop_geom['diameter'],prop_geom['diameter']]
    prop_pod_imm=_fraction(eta,geom['r_prop'],geom['R_prop'],prop_size,P)
    prop_loss=_propeller_submergence(eta,Rbn,geom['r_prop'],np.asarray(prop_cfg['axis_b']),prop_geom['diameter'],P)
    prop,t,q,j,kt=_prop(nur,nu,geom['r_prop'],geom['rdot_prop'],np.asarray(prop_cfg['axis_b']),prop_geom['diameter'],cmd['rpm'],P,prop_loss);components['propeller']=prop
    # Upper motor uses its own waterline immersion; never preserve full thrust
    # after its propeller has emerged from the water.
    fp=P['fixed_prop']; fixed_cfg={**P['prop'],**fp,'direct_thrust_enable':fp['direct_thrust_enable'],'direct_thrust_N':fp['direct_thrust_N']}
    fimm=_fraction(eta,geom['r_fixed_prop'],geom['R_fixed_prop'],
        [fp['length'],fp['housing_diameter'],fp['housing_diameter']],P)
    fixed_axis=geom['R_fixed_prop']@np.asarray(fp['axis_b'])
    fixed_loss=_propeller_submergence(eta,Rbn,geom['r_fixed_prop'],np.asarray(fp['axis_b']),fp['diameter'],P)
    fixed,tf,qf,jf,ktf=_prop(nur,nu,geom['r_fixed_prop'],geom['rdot_fixed_prop'],
        fixed_axis,fp['diameter'],fp['rpm'],P,fixed_loss,fixed_cfg)
    components['fixed_propeller']=fixed
    axis=_unit(fixed_axis); vf=nur[:3]+np.cross(nu[3:],geom['r_fixed_prop'])+geom['rdot_fixed_prop']; va=axis*(vf@axis); vc=vf-va; aa=np.pi*(fp['housing_diameter']/2)**2*fimm; ac=fp['length']*fp['housing_diameter']*fimm; Fdrag=-.5*P['env']['rho']*(fp['CD_axial']*aa*np.linalg.norm(va)*va+fp['CD_cross']*ac*np.linalg.norm(vc)*vc) if fp['drag_enable'] else np.zeros(3); components['fixed_propeller_drag']=np.r_[Fdrag,np.cross(geom['r_fixed_prop'],Fdrag)]
    HF=eta[2]+(Rbn@geom['r_fw'])[2]-P['surface']['waterline_depth']; HA=eta[2]+(Rbn@geom['r_rw'])[2]-P['surface']['waterline_depth']; wing_tau=np.zeros(6); wing_aux=[]
    independent=np.asarray(P.get('takeoff',{}).get('main_foil_total_incidence_deg',[]),float).reshape(-1)
    inci=[cmd['inc_f'],cmd['inc_f'],cmd['inc_r'],cmd['inc_r']]
    if len(independent)==4:
        inci=[np.deg2rad(np.clip(independent[i],P['hydro']['front' if i<2 else 'rear']['total_incidence_min_deg'],P['hydro']['front' if i<2 else 'rear']['total_incidence_max_deg']))-P['hydro']['front' if i<2 else 'rear']['incidence'] for i in range(4)]
    else:
        rd=np.deg2rad(np.clip(P.get('takeoff',{}).get('main_foil_roll_delta_deg',0),-P.get('takeoff',{}).get('main_foil_roll_delta_limit_deg',6),P.get('takeoff',{}).get('main_foil_roll_delta_limit_deg',6))); inci=[inci[0]+rd,inci[1]-rd,inci[2]+rd,inci[3]-rd]
    for i,(r,R,hydro,foil,inc,immw,Hd,rdot) in enumerate([(geom['r_fwl'],geom['R_wfl'],P['hydro']['front'],P['geom']['front']['wing'],inci[0],imw[0]*foilw,HF,geom['rdot_fwl']),(geom['r_fwr'],geom['R_wfr'],P['hydro']['front'],P['geom']['front']['wing'],inci[1],imw[1]*foilw,HF,geom['rdot_fwr']),(geom['r_rwl'],geom['R_wrl'],P['hydro']['rear'],P['geom']['rear']['wing'],inci[2],imw[2]*foilw,HA,geom['rdot_rwl']),(geom['r_rwr'],geom['R_wrr'],P['hydro']['rear'],P['geom']['rear']['wing'],inci[3],imw[3]*foilw,HA,geom['rdot_rwr'])]):
        half={**foil,'span':foil['span']/2}; tw,aw=reuse(('wing',i,float(inc)),lambda:_foil(nur[:3],nu[3:],r,R,hydro,half,inc,immw,P,Hd,rdot,Rbn.T@np.array([0.,0.,1.]))); wing_tau+=tw; wing_aux.append(aw)
    components['main_foils']=wing_tau
    mid_tau=np.zeros(6); mid_aux=[]
    for key,rmid,Rmid in [('port',geom['r_mid_port'],geom['R_mid_port']),('starboard',geom['r_mid_starboard'],geom['R_mid_starboard'])]:
        gm=P['geom']['midwing']; hm=P['hydro']['midwing']
        im=_fraction(eta,rmid,Rmid,[gm['chord'],gm['span'],gm['thickness']],P)
        if P['hydro'].get('v14_nominal_enable') and 'foil_empirical_enable' in P['surface']:
            from .v14_side_wing import side_wing_load
            tm,am=reuse(('midwing',key),lambda:side_wing_load(eta,nur[:3],nu[3:],rmid,Rmid,gm,hm,im,P))
        else:
            tm,am=reuse(('midwing',key),lambda:_foil(nur[:3],nu[3:],rmid,Rmid,hm,gm,0.,im,P,None))
        mid_tau+=tm;mid_aux.append(am)
    components['midwings']=mid_tau
    rud=P['rudder']; f_rud=_fraction(eta,geom['r_rudder'],np.eye(3),[rud['chord'],rud['span'],.01],P); foldwidth=max(U['fold_transition_width'],1e-6); underwater_fold=1-_smooth((foldmean-P['mode']['underwater_fold'])/max(P['mode']['hydrofoil_fold_min']-P['mode']['underwater_fold'],foldwidth)); glide_speed=_smooth((abs(nur[0])-P['glide']['Umin'])/max(U['glide_speed_blend_width'],1e-6)); glidew=float(np.clip(cmd['glide_deploy']*foldw*glide_speed,0,1)); rudw=float(np.clip(1-glidew,0,1));
    if P['hydro'].get('v14_nominal_enable'):
        from .v14_nominal import rudder_weights
        rudw,glidew=rudder_weights(cmd['fold_f'],cmd['fold_r'],imm,P)
        from .v14_nominal import rudder_frame
        frame=rudder_frame(rud['axis_b'],rud['chord0_b'],cmd['rudder'])
        f_rud=_fraction(eta,geom['r_rudder'],frame,[rud['chord'],0.,rud['span']],P)
    tau_rud=_rudder(nur[:3],nu[3:],geom['r_rudder'],cmd['rudder'],rud,f_rud*rudw,P,eta[2]+(Rbn@geom['r_rudder'])[2]-P['surface']['waterline_depth'] if P['hydro'].get('v14_nominal_enable') else None)
    components['rudder']=tau_rud
    # Glide tail force is the same rudder model transformed with the moving rear assembly.
    gt={**P['glide_tail'],'enable':P['glide_tail']['enable'],'axis_b':geom['R_glide']@P['glide_tail']['axis_b'],'chord0_b':geom['R_glide']@P['glide_tail']['chord0_b']}; fgt=_fraction(eta,geom['r_glide_tail'],geom['R_glide'],[gt['chord'],.01,.01],P); tau_glide=_rudder(nur[:3],nu[3:],geom['r_glide_tail'],cmd['glide_rudder'],gt,fgt*glidew,P,eta[2]+(Rbn@geom['r_glide_tail'])[2]-P['surface']['waterline_depth'] if P['hydro'].get('v14_nominal_enable') else None,geom['rdot_glide_tail'])
    if P['hydro'].get('v14_nominal_enable'):
        frame=rudder_frame(gt['axis_b'],gt['chord0_b'],cmd['glide_rudder'])
        fgt=_fraction(eta,geom['r_glide_tail'],frame,[gt['chord'],0.,gt['span']],P)
        tau_glide=_rudder(nur[:3],nu[3:],geom['r_glide_tail'],cmd['glide_rudder'],gt,fgt*glidew,P,
            eta[2]+(Rbn@geom['r_glide_tail'])[2]-P['surface']['waterline_depth'],geom['rdot_glide_tail'])
    components['glide_tail']=tau_glide
    tau_strut=np.zeros(6); tr=P['transition']
    if tr['strut_drag_enable']:
        for side,key,Rarm,rpoint,immv in [('front','front',geom['R_f_arm'],geom['r_fa'],_fraction(eta,geom['r_fa'],geom['R_f_arm'],[P['geom']['front']['arm'][k] for k in ('L','W','H')],P)),('rear','rear',geom['R_r_arm'],geom['r_ra'],_fraction(eta,geom['r_ra'],geom['R_r_arm'],[P['geom']['rear']['arm'][k] for k in ('L','W','H')],P))]:
            vl=nur[:3]+np.cross(nu[3:],rpoint); axisarm=_unit(Rarm@np.array([1.,0,0])); va=axisarm*(vl@axisarm); vc=vl-va; arm=P['geom'][side]['arm']; Aax=tr['strut_area_scale']*arm['W']*arm['H']*immv; Across=tr['strut_area_scale']*arm['L']*max(arm['W'],arm['H'])*immv; force=-.5*P['env']['rho']*(tr['strut_CD_axial']*Aax*np.linalg.norm(va)*va+tr['strut_CD_cross']*Across*np.linalg.norm(vc)*vc); tau_strut+=np.r_[force,np.cross(rpoint,force)]
    if P['hydro'].get('v14_nominal_enable') and tr['strut_drag_enable']:
        from .v14_nominal import strut_load
        tau_strut=reuse('strut',lambda:strut_load(eta,nur,geom,P,[cmd['fold_f'],cmd['fold_r']]))
    components['strut_drag']=tau_strut
    motor=np.zeros(6)
    if tr['motor_drag_enable']:
        axisp=_unit(P['prop']['axis_b']); vl=nur[:3]+np.cross(nu[3:],geom['r_prop'])+geom['rdot_prop']; va=axisp*(vl@axisp); vc=vl-va; aa=tr['motor_area']*prop_pod_imm; ac=prop_geom['length']*prop_geom['housing_diameter']*prop_pod_imm; force=-.5*P['env']['rho']*(tr['motor_CD']*aa*np.linalg.norm(va)*va+tr['motor_CD_cross']*ac*np.linalg.norm(vc)*vc); motor=np.r_[force,np.cross(geom['r_prop'],force)]
    components['motor_drag']=motor
    fbody=_fraction(eta,P['air']['position_b'],np.eye(3),[1,1,1],P) if P['surface']['enable'] else 1.; components['air_drag']=_drag(P['env']['rho_air'],P['air']['CD'],P['air']['reference_area']*max(1-fbody,0),nu[:3],nu[3:],P['air']['position_b']) if P['air']['enable'] else np.zeros(6)
    tank=np.zeros(6)
    if P['ballast']['use_tank_wrench']:
        for side,stroke in [('front',cmd['tank_front']),('rear',cmd['tank_rear'])]:
            vtank=P['vbs'][side]['area']*(stroke-P['vbs'][side]['stroke_neutral']); force=Rbn.T@np.array([0.,0.,P['env']['rho']*P['env']['g']*vtank]); tank[:3]+=force; tank[3:]+=np.cross(P['vbs'][side]['position_b'],force)
    components['tank_wrench']=tank
    if P.get('drainage',{}).get('enable',False):
        components['drainage_pump_jet']=np.asarray(P['drainage'].get('pump_wrench_b',[0.]*6),float)
    retained=np.zeros(6)
    if tr['retained_water_enable']:
        rm=tr['retained_water_mass_max']*4*imm*(1-imm); force=Rbn.T@np.array([0.,0.,rm*P['env']['g']]); retained=np.r_[force,np.cross(tr['retained_water_position_b'],force)]
    components['retained_water']=retained
    surf=np.zeros(6); surfact=0.; is_geom=P['buoy']['mesh_enable'] or (P['buoy']['csv_enable'] and not P['buoy']['linear_enable'])
    S=P['surface']
    if not is_geom and S['surface_support_enable'] and S['engineering_waterplane_enable']:
        contact=_smooth((f_hull-S['waterplane_contact_low'])/max(S['waterplane_contact_high']-S['waterplane_contact_low'],1e-9)); depthexit=_smooth((eta[2]-S['waterplane_full_depth'])/max(S['waterplane_off_depth']-S['waterplane_full_depth'],1e-9));surfact=float(np.clip(contact*(1-depthexit),0,1))
        desired_fz=-S['surface_support_Kz']*(eta[2]-S['surface_target_depth']); restore_n=Rbn@(grav+Rbn.T@np.array([0,0,-P['env']['rho']*P['env']['g']*Vsub])); force_b=Rbn.T@np.array([0,0,desired_fz-restore_n[2]])
        desired_m=np.array([-S['surface_roll_stiffness']*eta[3],S['surface_pitch_trim_moment']-S['surface_pitch_stiffness']*(eta[4]-S['surface_target_pitch']),0]); surf=surfact*np.r_[force_b,desired_m-tau_restore[3:]]
    components['surface_hydrostatics']=surf
    ext=np.asarray(P.get('test',{}).get('external_wrench_b',np.zeros(6)),float).reshape(6); components['external_test_wrench']=ext
    CRB=np.block([[np.zeros((3,3)),-mass*skew(nu[:3])-mass*skew(nu[3:])@skew(rg)],[-mass*skew(nu[:3])+mass*skew(rg)@skew(nu[3:]),-skew(io@nu[3:])]])
    mom=MA@nur; CA=np.block([[np.zeros((3,3)),-skew(mom[:3])],[-skew(mom[:3]),-skew(mom[3:])]])
    tau=sum(components.values()); nudot=np.linalg.solve(M,tau-CRB@nu-CA@nur); deriv=np.r_[etadot,nudot]
    diag={'tau_model_total':tau,'nu_dot':nudot,'geometry':geom,'center_of_gravity_b':rg,'center_of_buoyancy_model_b':rb,'submerged_volume_m3':Vsub,'immersion':imm,'immersion_rate':immersion_rate,'MA_dot':MA_dot,'MRB_dot':MRB_dot,'joint_momentum':joint_momentum,'current_b':curr,'immersion_by_component':np.array([f_hull,*imw]),'buoyancy_meta':bmeta,'forces':components,'foil_diagnostics':wing_aux,'midwing_diagnostics':mid_aux,'gravity_force_b':grav,'buoyancy_force_model_b':buoyforce,'propeller_thrust_N':t,'propeller_torque_Nm':q,'propeller_immersion':prop_loss['disk_wet_fraction'],'propeller_pod_immersion':prop_pod_imm,'fixed_propeller_thrust_N':tf,'fixed_propeller_torque_Nm':qf,'fixed_propeller_immersion':fimm,'mass_kg':mass,'fold_deg':np.rad2deg([cmd['fold_f'],cmd['fold_r']]),'foil_total_incidence_deg':np.rad2deg(inci)}
    diag.update(propeller_thrust_factor=prop_loss['beta_T'],
                propeller_torque_factor=prop_loss['beta_Q'],
                propeller_shaft_depth_m=prop_loss['shaft_depth_m'],
                propeller_submergence_ratio=prop_loss['submergence_ratio'],
                fixed_propeller_disk_wet_fraction=fixed_loss['disk_wet_fraction'],
                fixed_propeller_thrust_factor=fixed_loss['beta_T'],
                fixed_propeller_torque_factor=fixed_loss['beta_Q'],
                fixed_propeller_shaft_depth_m=fixed_loss['shaft_depth_m'],
                fixed_propeller_submergence_ratio=fixed_loss['submergence_ratio'])
    return (deriv,diag) if return_diagnostics else deriv

from .parameters import default_parameters
