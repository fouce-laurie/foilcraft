"""Fold-dependent component geometry and lumped mass properties."""
import numpy as np
from .rigid_body import rigid_mass_matrix

def _ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])

def _rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])

def _dry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[-s,0,c],[0,0,0],[-c,0,-s]])

def geometry_state(fold_front, fold_rear, params, fold_rate_front=0., fold_rate_rear=0.):
    """Port of MATLAB `geometry_state`; vectors are in the body frame."""
    g = params["geom"]
    f, r = g["front"], g["rear"]
    af = fold_front + f["arm"]["zero_angle"]
    ar = fold_rear + r["arm"]["zero_angle"]
    Rf = _ry(-af)
    Rr = _ry(ar) @ np.diag([-1., 1., -1.])
    dRf = _dry(-af) * (-fold_rate_front)
    dRr = _dry(ar) @ np.diag([-1.,1.,-1.]) * fold_rate_rear
    Rwf = Rf if f["wing"]["chord_follows_arm"] else np.eye(3)
    Rwr = _ry(fold_rear) if r["wing"]["chord_follows_arm"] else np.eye(3)
    out = {"R_f_arm":Rf,"R_r_arm":Rr,"R_wf":Rwf,"R_wr":Rwr,"R_prop":np.eye(3),
           "front_hinge_b":np.array(f["hinge_b"]),"rear_hinge_b":np.array(r["hinge_b"])}
    out["r_fa"] = out["front_hinge_b"] + Rf @ np.array([f["arm"]["L"]/2,0,0])
    out["rdot_fa"] = dRf @ np.array([f["arm"]["L"]/2,0,0])
    tip = out["front_hinge_b"] + Rf @ np.array([f["arm"]["L"]+f["wing"]["offset_tip_local"][0],0,f["wing"]["offset_tip_local"][2]]) + np.array(f["wing"]["offset_tip_b"])
    for side, sign in (("l",-1),("r",1)):
        out[f"r_fw{side}"] = tip + Rf @ np.array([0,sign*f["wing"]["half_span"],0])
        out[f"rdot_fw{side}"] = dRf @ (np.array([f["arm"]["L"]+f["wing"]["offset_tip_local"][0],0,f["wing"]["offset_tip_local"][2]]) + np.array([0,sign*f["wing"]["half_span"],0]))
    out["r_fw"] = .5*(out["r_fwl"]+out["r_fwr"])
    out["R_wfl"] = out["R_wfr"] = Rwf
    # V14 keeps fixed wing installation in rigid-body inertia geometry. The
    # V8 hydro model applies this same angle as its incidence offset, so keep
    # separate rotations to avoid counting it twice in foil aerodynamics.
    out["R_mass_wf"] = Rwf @ _ry(params["hydro"]["front"]["incidence"])
    out["r_ra"] = out["rear_hinge_b"] + Rr @ np.array([r["arm"]["L"]/2,0,0])
    out["rdot_ra"] = dRr @ np.array([r["arm"]["L"]/2,0,0])
    tip = out["rear_hinge_b"] + Rr @ np.array([r["arm"]["L"]+r["wing"]["offset_tip_local"][0],0,r["wing"]["offset_tip_local"][2]]) + np.array(r["wing"]["offset_tip_b"])
    for side, sign in (("l",-1),("r",1)):
        out[f"r_rw{side}"] = tip + Rr @ np.array([0,sign*r["wing"]["half_span"],0])
        out[f"rdot_rw{side}"] = dRr @ (np.array([r["arm"]["L"]+r["wing"]["offset_tip_local"][0],0,r["wing"]["offset_tip_local"][2]]) + np.array([0,sign*r["wing"]["half_span"],0]))
    out["r_rw"] = .5*(out["r_rwl"]+out["r_rwr"])
    out["R_wrl"] = out["R_wrr"] = Rwr
    out["R_mass_wr"] = Rwr @ _ry(params["hydro"]["rear"]["incidence"])
    out["r_prop"] = out["rear_hinge_b"] + Rr @ np.array([r["arm"]["L"]+g["prop"]["offset_rear_tip_local"][0],0,g["prop"]["offset_rear_tip_local"][2]]) + np.array(g["prop"]["offset_rear_tip_b"])
    out["rdot_prop"] = dRr @ np.array([r["arm"]["L"]+g["prop"]["offset_rear_tip_local"][0],0,g["prop"]["offset_rear_tip_local"][2]])
    out["r_rudder"] = np.array(params["rudder"]["position_b"]); out["rdot_rudder"] = np.zeros(3)
    gl = np.array([r["arm"]["L"],0,0]) + np.array(params["glide_tail"]["offset_rear_tip_local"])
    if params['hydro'].get('v14_nominal_enable'):
        gl=np.array([params['glide_tail']['mount_fraction']*r['arm']['L'],0.,0.])+np.asarray(params['glide_tail']['mount_offset_local'])
    out["r_glide_tail"] = out["rear_hinge_b"] + Rr @ gl; out["rdot_glide_tail"] = dRr @ gl; out["R_glide"] = Rr
    m = params["midwing"]
    out["r_mid_port"] = np.array(m["position_port_b"]); out["r_mid_starboard"] = np.array(m["position_starboard_b"])
    out["R_mid_port"] = _rx(-m["mount_angle"]) @ _ry(m["fixed_incidence_port"])
    out["R_mid_starboard"] = _rx(m["mount_angle"]) @ _ry(m["fixed_incidence_starboard"])
    for prefix, section, hinge in (("front",f,out["front_hinge_b"]),("rear",r,out["rear_hinge_b"])):
        out[f"{prefix}_secondary_hinge_b"] = np.array(g[prefix]["secondary_hinge_b"])
        out[f"{prefix}_rod_tip_b"] = hinge + (Rf if prefix=="front" else Rr) @ np.array([section["arm"]["L"],0,0])
        out[f"{prefix}_secondary_tip_b"] = out[f"{prefix}_secondary_hinge_b"] + (Rf if prefix=="front" else Rr) @ np.array([section["arm"]["L"],0,0])
    # V14 mounts the paired upper motor at a body-fixed longitudinal offset
    # from the folding motor. Both centers translate with the linkage, while
    # both thrust axes remain parallel to body X as the linkage folds.
    fixed_offset = np.asarray(
        params["fixed_prop"].get("offset_from_folding_b", [0., 0., -0.18]),
        dtype=float)
    out["r_fixed_prop"] = out["r_prop"] + fixed_offset
    out["fixed_prop_mount_b"] = out["r_prop"].copy()
    out["R_fixed_prop"] = out["R_prop"].copy()
    out["rdot_fixed_prop"] = out["rdot_prop"].copy()
    return out

def mass_properties(geom, params, ballast_mass=None, command=None):
    """Port of V8 point-mass aggregation, parallel-axis inertia and MRB."""
    p=params; b=p["ballast"]
    if ballast_mass is None:
        ballast_mass=(b["mass_front"],b["mass_rear"])
        caps=[]
        for side in ("front","rear"):
            tank=p["vbs"][side]
            caps.append(p["env"]["rho"]*np.pi*tank["radius"]**2*tank["stroke_max"])
        ballast_mass=tuple(cap if not np.isfinite(mass) else np.clip(mass,0,cap) for mass,cap in zip(ballast_mass,caps))
    drainage=p.get('drainage',{}).get('enable',False)
    water_positions=water_inertias=None
    if drainage:
        from .drainage import water_properties
        ballast_mass=tuple(p['env']['rho']*np.asarray(p['drainage']['volumes_m3']))
        dry_masses=np.asarray([p['mass'][k] for k in ('hull','front_arm','front_wing','rear_arm','rear_wing','prop')]+[p['midwing']['mass_each']]*2+[p['fixed_prop']['mass_kg']])
        dry_positions=np.asarray([p['mass']['hull_cg_b'],geom['r_fa'],geom['r_fw'],geom['r_ra'],geom['r_rw'],geom['r_prop'],geom['r_mid_port'],geom['r_mid_starboard'],geom['r_fixed_prop']])
        dry_cg=dry_masses@dry_positions/dry_masses.sum()
        normal=p['drainage'].get('normal_b',[0.,0.,1.])
        water_positions,water_inertias=water_properties(p,normal,dry_cg)
    masses=np.array([p["mass"][k] for k in ("hull","front_arm","front_wing","rear_arm","rear_wing","prop")]+
                    [p["midwing"]["mass_each"]]*2+list(ballast_mass)+[p["fixed_prop"]["mass_kg"]],dtype=float)
    positions=[p["mass"]["hull_cg_b"],geom["r_fa"],geom["r_fw"],geom["r_ra"],geom["r_rw"],geom["r_prop"],geom["r_mid_port"],geom["r_mid_starboard"],b["position_front_b"],b["position_rear_b"],geom["r_fixed_prop"]]
    rotations=[np.eye(3),geom["R_f_arm"],geom["R_mass_wf"],geom["R_r_arm"],geom["R_mass_wr"],geom["R_prop"],geom["R_mid_port"],geom["R_mid_starboard"],np.eye(3),np.eye(3),geom["R_fixed_prop"]]
    keys=("inertia_body","inertia_front_arm","inertia_front_wing","inertia_rear_arm","inertia_rear_wing","inertia_prop")
    inertias=[p["mass"][k] for k in keys]+[p["mass"]["inertia_midwing"]]*2+[np.zeros((3,3)).tolist()]*2+[p["fixed_prop"]["inertia_b"]]
    if drainage:
        positions[8],positions[9]=water_positions
        inertias[8],inertias[9]=water_inertias
    xyz=np.asarray(positions,dtype=float).T; m=masses.sum(); cg=xyz@masses/m; io=np.zeros((3,3))
    for i,mi in enumerate(masses):
        ri=xyz[:,i]; Il=rotations[i]@np.asarray(inertias[i],dtype=float)@rotations[i].T
        io+=Il+mi*((ri@ri)*np.eye(3)-np.outer(ri,ri))
    vol=p["buoy"]["volume"]
    vtot=sum(vol[k] for k in ("hull","front_arm","front_wing","rear_arm","rear_wing","prop"))+2*p["midwing"]["volume_each"]
    if b.get('external_displacement_volume_enable',False):
        command=command or {}; vtot+=p['vbs']['front']['area']*command.get('tank_front',p['vbs']['front']['stroke_neutral'])+p['vbs']['rear']['area']*command.get('tank_rear',p['vbs']['rear']['stroke_neutral'])
    return {"mass":m,"cg_b":cg,"inertia_origin_b":io,"MRB":rigid_mass_matrix(m,cg,io),"external_volume":vtot}
