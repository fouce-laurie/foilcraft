"""Onboard V14 fixed-wing point loads, including source free-surface polar.

Pure NumPy port; one pressure centre per fixed side wing is used in control.
The plant keeps its independent distributed quadrature.
"""

import numpy as np

cross3 = np.cross

from .v14_polar import foil_lookup_coefficients



def _v(value, size, name):
    a = np.asarray(value, dtype=float).reshape(-1)
    if a.size != size or not np.isfinite(a).all():
        raise ValueError(f"{name} must contain {size} finite values")
    return a


def _point_wrench(*, v_origin, omega, point_b, rotation_wing_to_body,
                  relative_point_velocity_b, foil, hydro, tables, coefficients,
                  rho, immersion, depth_m, surface):
    """Port V14 ``foil_wrench_point`` for one distributed load sample."""
    chord, span, thickness = map(float, (foil["chord"], foil["span"], foil["thickness"]))
    area = (float(foil["area_each"]) if foil.get("area_each_user_override", False)
            else chord*span)
    if not np.isfinite([chord, span, thickness, area, rho, immersion, depth_m]).all():
        raise ValueError("foil dimensions and load inputs must be finite")
    if chord <= 0. or span <= 0. or thickness < 0. or area < 0. or rho <= 0.:
        raise ValueError("foil dimensions, area and water density are invalid")
    if not 0. <= immersion <= 1.:
        raise ValueError("sample immersion must lie in [0, 1]")
    r = _v(point_b, 3, "point_b")
    Q = np.asarray(rotation_wing_to_body, dtype=float).reshape(3, 3)
    if not np.isfinite(Q).all():
        raise ValueError("rotation_wing_to_body must be finite")
    v0, w = _v(v_origin, 3, "v_origin"), _v(omega, 3, "omega")
    vr = _v(relative_point_velocity_b, 3, "relative_point_velocity_b")
    vl = Q.T@(v0+cross3(w, r)+vr)
    speed = float(np.linalg.norm(vl))
    speed_xz = float(np.hypot(vl[0], vl[2]))
    tau = np.zeros(6)
    lift_drag_alpha = np.zeros(3)
    if not hydro.get("enable", True) or area == 0. or speed < 1e-9 or immersion == 0.:
        return tau, lift_drag_alpha, {"speed_mps": speed, "speed_xz_mps": speed_xz,
                                     "immersion": immersion, "active": False}

    # V14 treats lateral flow as an independent span drag before the 2-D polar.
    span_force = Q@np.array([0., -.5*rho*area*immersion*float(hydro["Cy"])*
                              vl[1]*abs(vl[1]), 0.])
    tau += np.r_[span_force, cross3(r, span_force)]
    if speed_xz < 1e-9:
        return tau, lift_drag_alpha, {"speed_mps": speed, "speed_xz_mps": speed_xz,
                                    "immersion": immersion, "active": True}

    incidence = (float(hydro["incidence"])+float(coefficients.get("incidence_rad", 0.))+
                 np.arctan2(vl[2], vl[0]))
    alpha = float(np.arctan2(np.sin(incidence), abs(np.cos(incidence))))
    cl, cd, xcp, post_stall = foil_lookup_coefficients(alpha, hydro, tables)
    min_speed = float(coefficients["min_speed_m_s"])
    width = max(float(coefficients["speed_blend_width_m_s"]), 1e-6)
    gate_arg = float(np.clip((speed_xz-min_speed)/width, 0., 1.))
    speed_gate = gate_arg*gate_arg*(3.-2.*gate_arg)
    q = .5*rho*speed_xz**2

    H = float(depth_m) if surface["enabled"] else np.nan
    if np.isfinite(H):
        mu = max(H, 0.)/chord
        depth_scale = max(float(coefficients["near_surface_depth_scale"]), 1e-6)
        lift_min = float(coefficients["near_surface_lift_min"])
        drag_surface = float(coefficients["near_surface_drag_surface"])
        drag_depth = float(coefficients["near_surface_drag_depth"])
        kl = float(np.clip(1.-(1.-lift_min)*np.exp(-mu/depth_scale), lift_min, 1.))
        kd = 1.+(drag_surface-1.)*np.exp(-mu/max(drag_depth, 1e-6))
        near_drag_weight = np.exp(-mu/max(float(coefficients["near_surface_drag_blend_depth"]), 1e-6))
    else:
        mu, kl, kd, near_drag_weight = np.nan, 1., 1., 0.

    # Optional empirical free-surface polar follows the V14 source equations.
    if np.isfinite(H) and surface.get("empirical_polar_enable", False):
        gravity = float(coefficients["gravity_mps2"])
        depth_k = float(surface["depth_coefficient"])
        wave_scale = float(surface["wave_drag_scale"])
        if gravity <= 0. or depth_k <= 0. or wave_scale < 0.:
            raise ValueError("empirical free-surface parameters are invalid")
        froude2 = speed_xz**2/(gravity*chord)
        kb = (depth_k*mu**2+1.)/(depth_k*mu**2+2.)
        kf = 1.-np.exp(-.298-.433*np.sqrt(froude2)-.544*mu)
        aspect = span/chord
        ri = 1.+(1.+mu/(.2+.14*aspect))**-2
        induced = min(max(float(hydro["K"]), 0.)*cl**2,
                      max(cd-float(hydro["CD0"]), 0.))
        alpha_stall = float(hydro["alpha_stall"])
        t = float(np.clip((abs(alpha)-alpha_stall)/max(np.pi/2.-alpha_stall, 1e-6), 0., 1.))
        attached = 1.-t*t*(3.-2.*t)
        kl = 1.+attached*(kb*kf-1.)
        cd = max(float(hydro["CD0"])+attached*induced*(kl**2*ri-1.), 0.)
        half_t = max(thickness/2., 1e-8*chord)
        emerged_gate = float(np.clip((max(H, 0.)-half_t)/half_t, 0., 1.))
        emerged_gate = emerged_gate**2*(3.-2.*emerged_gate)
        if froude2 > 1e-14 and emerged_gate > 0.:
            cd += (wave_scale*attached*emerged_gate*.5*(cl*kl)**2/froude2*
                   np.exp(-2.*mu/froude2))
        kd = 1.

    underwater_drag = float(bool(coefficients["underwater_drag_enable"]))
    drag_weight = float(np.clip(underwater_drag+(1.-underwater_drag)*near_drag_weight, 0., 1.))
    drag = drag_weight*q*area*immersion*cd*kd*speed_gate
    lift = q*area*immersion*cl*kl*speed_gate
    e_drag = -np.array([vl[0], 0., vl[2]])/speed_xz
    e_lift = np.array([vl[2], 0., -vl[0]])/speed_xz
    force = Q@(lift*e_lift+drag*e_drag)
    force_point = r.copy()
    if np.isfinite(xcp) and hydro.get("use_pressure_center_table", True):
        force_point += Q@np.array([float(coefficients["mac_le_offset_m"])+xcp, 0., 0.])
    couple = Q@np.array([0., q*area*immersion*chord*float(hydro["CM0"])*speed_gate, 0.])
    tau += np.r_[force, cross3(force_point, force)+couple]
    lift_drag_alpha[:] = [lift, drag, alpha]
    return tau, lift_drag_alpha, {"speed_mps": speed, "speed_xz_mps": speed_xz,
        "alpha_rad": alpha, "CL": cl, "CD": cd, "xcp_from_mac_m": xcp,
        "near_surface_lift_factor": kl, "near_surface_drag_factor": kd,
        "speed_gate": speed_gate, "depth_m": H, "mu": mu,
        "post_stall": post_stall, "lift_N": lift, "drag_N": drag,
        "force_b_N": force, "wrench_b": tau, "active": True}



def side_wing_load(eta, velocity, omega, center, rotation, foil, hydro, wet, parameters):
    """Evaluate the source section law at one frozen pressure centre."""
    from .rigid_body import rotation_321
    h=parameters['hydro'];s=parameters['surface']
    normal=rotation_321(*eta[3:6])[2]
    depth=float(eta[2]+normal@center-s['waterline_depth'])
    coeff=dict(incidence_rad=0.,min_speed_m_s=h['min_speed'],
        speed_blend_width_m_s=h['foil_speed_blend_width'],
        near_surface_depth_scale=h['glide_KL_depth'],near_surface_lift_min=h['glide_KL_min'],
        near_surface_drag_surface=h['glide_KD_surface'],near_surface_drag_depth=h['glide_KD_depth'],
        near_surface_drag_blend_depth=parameters['unified']['near_surface_drag_depth'],
        gravity_mps2=parameters['env']['g'],underwater_drag_enable=h['underwater_drag_enable'],
        mac_le_offset_m=h.get('foil',{}).get('mac_le_offset',0.))
    surface=dict(enabled=s['enable'],empirical_polar_enable=s['foil_empirical_enable'],
                 depth_coefficient=s['foil_depth_coefficient'],wave_drag_scale=s['foil_wave_drag_scale'])
    tau,_,detail=_point_wrench(v_origin=velocity,omega=omega,point_b=center,
        rotation_wing_to_body=rotation,relative_point_velocity_b=np.zeros(3),
        foil=foil,hydro=hydro,tables=h,coefficients=coeff,rho=parameters['env']['rho'],
        immersion=wet,depth_m=depth,surface=surface)
    return tau,detail
