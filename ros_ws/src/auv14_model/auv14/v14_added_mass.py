"""V14 component added-mass equations for the onboard nominal model.

Ported from the local, source-checked V14 Python inertia primitives. This
module needs only NumPy and has no simulator, ROS or truth-data dependency.
The 14 physical parts retain their own wet fractions and fold geometry;
scaling one fully submerged matrix by hull immersion loses these couplings.
"""

from functools import lru_cache

import numpy as np


def _rotation_321(roll, pitch, yaw):
    cr, sr = np.cos(roll), np.sin(roll)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    return np.array([[cy*cp, cy*sp*sr-sy*cr, cy*sp*cr+sy*sr],
                     [sy*cp, sy*sp*sr+cy*cr, sy*sp*cr-cy*sr],
                     [-sp, cp*sr, cp*cr]])


def skew(vector):
    x, y, z = np.asarray(vector, dtype=float).reshape(3)
    return np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])


def rigid_body_matrix(masses, positions_b, rotations_local_to_body,
                      local_inertias):
    """Port V14 mass-property assembly at the fixed body origin.

    The input arrays list every dry component (or dry plus retained water).
    Inertias are about each component's own reference point. Positions are
    body-frame centres of mass. Returns the symmetric 6x6 rigid-body matrix
    and the aggregate mass, CG, and origin inertia used by V14 Coriolis terms.
    """
    m = np.asarray(masses, dtype=float).reshape(-1)
    r = np.asarray(positions_b, dtype=float).reshape(-1, 3)
    Q = np.asarray(rotations_local_to_body, dtype=float).reshape(-1, 3, 3)
    I = np.asarray(local_inertias, dtype=float).reshape(-1, 3, 3)
    if not (len(m) == len(r) == len(Q) == len(I)) or len(m) == 0:
        raise ValueError("component mass-property arrays must have matching nonzero length")
    if not np.isfinite(np.r_[m, r.ravel(), Q.ravel(), I.ravel()]).all() or np.any(m < 0.) or m.sum() <= 0.:
        raise ValueError("component mass properties must be finite with positive total mass")
    total = float(m.sum())
    cg = (r.T@m)/total
    I_origin = np.zeros((3, 3))
    for mi, ri, qi, ii in zip(m, r, Q, I):
        ilocal_body = qi@ii@qi.T
        I_origin += ilocal_body+mi*((ri@ri)*np.eye(3)-np.outer(ri, ri))
    M = np.block([[total*np.eye(3), -total*skew(cg)],
                  [total*skew(cg), I_origin]])
    M = .5*(M+M.T)
    return M, {"mass_total": total, "center_of_gravity_b": cg,
               "inertia_about_origin": I_origin}


@lru_cache(maxsize=256)
def _ellipsoid_added_mass_cached(dimensions, rho, simpson_intervals):
    """Compute the shape integral once for each immutable source parameter set."""
    dims = np.asarray(dimensions, dtype=float).reshape(3)
    n = int(simpson_intervals)
    if not np.isfinite(np.r_[dims, rho]).all() or np.any(dims <= 0.) or rho <= 0.:
        raise ValueError("ellipsoid dimensions and fluid density must be positive")
    if n < 2 or n % 2:
        raise ValueError("Simpson interval count must be a positive even integer")
    a = dims/2.
    s = float(np.min(a))
    alpha = np.zeros(3)
    for k in range(1, n):
        t = k/n
        lam = s*s*(t/(1.-t))**2
        derivative = 2.*s*s*t/(1.-t)**3
        integrand = np.prod(a)*derivative/((a*a+lam)*np.sqrt(np.prod(a*a+lam)))
        weight = 4. if k % 2 else 2.
        alpha += weight*integrand/(3.*n)
    alpha *= 2./alpha.sum()
    fluid_mass = float(rho)*4.*np.pi*np.prod(a)/3.
    result = np.zeros(6)
    result[:3] = fluid_mass*alpha/(2.-alpha)
    pairs = ((1, 2), (2, 0), (0, 1))
    for axis, (i, j) in enumerate(pairs):
        difference = a[i]**2-a[j]**2
        if abs(difference) > 1e-7*max(a[i]**2, a[j]**2):
            shape = alpha[j]-alpha[i]
            denominator = 2.*difference-(a[i]**2+a[j]**2)*shape
            result[axis+3] = fluid_mass/5.*difference**2*shape/denominator
    if not np.isfinite(result).all() or np.any(result < -1e-10):
        raise ArithmeticError("ellipsoid integral produced invalid added mass")
    result = np.maximum(result, 0.)
    result.setflags(write=False)
    return result


def ellipsoid_added_mass(dimensions, rho, simpson_intervals=256):
    """Port V14's Lamb-shape triaxial ellipsoid added-mass integral.

    ``dimensions`` are full x/y/z lengths. Return the six diagonal added
    inertia terms at the ellipsoid centre: translational kg followed by
    rotational kg m². Simpson quadrature and the exact sum rule match the V14
    helper; no empirical coefficient is substituted.
    """
    dims = np.asarray(dimensions, dtype=float).reshape(3)
    key = tuple(float(value) for value in dims)
    # Copy protects the cached invariant from callers that mutate results.
    return _ellipsoid_added_mass_cached(key, float(rho), int(simpson_intervals)).copy()


def transport_added_mass(local_matrix, rotation_local_to_body, position_b):
    """Translate and rotate an inertia matrix to the fixed body origin."""
    local = np.asarray(local_matrix, dtype=float).reshape(6, 6)
    Q = np.asarray(rotation_local_to_body, dtype=float).reshape(3, 3)
    r = np.asarray(position_b, dtype=float).reshape(3)
    J = np.block([[Q.T, -Q.T@skew(r)], [np.zeros((3, 3)), Q.T]])
    M = J.T@local@J
    return .5*(M+M.T)


def immersion_fraction(center_depth_m, half_height_m, *, surface_enabled=True,
                       smoothing_m=.02, residual_fraction=0.):
    """V14 cubic smooth wet fraction and residual added-mass multiplier."""
    if not np.isfinite([center_depth_m, half_height_m, smoothing_m,
                        residual_fraction]).all() or smoothing_m < 0.:
        raise ValueError("immersion inputs must be finite")
    if not surface_enabled:
        wet = 1.
    else:
        half = max(float(half_height_m), float(smoothing_m)/2.)
        v = np.clip((float(center_depth_m)+half)/(2.*half), 0., 1.)
        wet = float(v*v*(3.-2.*v))
    residual = float(np.clip(residual_fraction, 0., 1.))
    return wet, residual+(1.-residual)*wet


@lru_cache(maxsize=512)
def _strip_transport_cached(position, rotation, dimensions, axis, density, n):
    """Body-frame strip transports depend on mechanism pose, not body pose."""
    r=np.asarray(position); Q=np.asarray(rotation).reshape(3,3)
    dims=np.asarray(dimensions); density=np.asarray(density)
    ds=dims[axis]/n
    section=dims.copy(); section[axis]=ds
    skew_axis=skew(np.eye(3)[:,axis])
    offsets=(2.*np.arange(1,n+1)-1.-n)*dims[axis]/(2.*n)
    points=r+offsets[:,None]*Q[:,axis]
    local=ds*np.diag(density)
    local[3:,3:]+=ds**3/12.*skew_axis.T@np.diag(density[:3])@skew_axis
    skews=np.zeros((n,3,3))
    skews[:,0,1],skews[:,0,2]=-points[:,2],points[:,1]
    skews[:,1,0],skews[:,1,2]=points[:,2],-points[:,0]
    skews[:,2,0],skews[:,2,1]=-points[:,1],points[:,0]
    transforms=np.zeros((n,6,6))
    transforms[:,:3,:3]=Q.T; transforms[:,3:,3:]=Q.T
    transforms[:,:3,3:]=-Q.T@skews
    parts=transforms.transpose(0,2,1)@local@transforms
    parts=.5*(parts+parts.transpose(0,2,1))
    # Cached arrays are shared internally and must never be mutated by a caller.
    for value in (points,section,parts):value.flags.writeable=False
    return points,section,parts


def strip_added_mass(center_b, rotation_local_to_body, dimensions,
                     longitudinal_axis, density_per_length, body_rotation_ned,
                     center_depth_origin_m, *, strip_count=12,
                     surface_enabled=True, smoothing_m=.02,
                     residual_fraction=0., component_scale=1.):
    """Port V14 strip integration for a rod/wing's quasi-static added mass.

    ``density_per_length`` contains six local [translation, rotation]
    coefficients per metre. ``longitudinal_axis`` is 0/1/2 in local axes.
    ``body_rotation_ned`` maps body vectors to NED. The model omits unsteady
    waves, interference, impacts, and cross-strip correlation exactly as the
    source implementation does.
    """
    r = np.asarray(center_b, dtype=float).reshape(3)
    Q = np.asarray(rotation_local_to_body, dtype=float).reshape(3, 3)
    dims = np.asarray(dimensions, dtype=float).reshape(3)
    density = np.asarray(density_per_length, dtype=float).reshape(6)
    R = np.asarray(body_rotation_ned, dtype=float).reshape(3, 3)
    axis = int(longitudinal_axis)
    n = int(strip_count)
    values = np.concatenate((r,Q.ravel(),dims,density,R.ravel(),
        [center_depth_origin_m,smoothing_m,residual_fraction,component_scale]))
    if not np.isfinite(values).all() or np.any(dims <= 0.) or np.any(density < 0.) or axis not in (0, 1, 2) or n < 1:
        raise ValueError("invalid strip added-mass inputs")
    points,section,parts=_strip_transport_cached(tuple(r),tuple(Q.ravel()),
        tuple(dims),axis,tuple(density),n)
    vertical = R[2, :]@Q
    half_height = float(np.abs(vertical)@section/2.)
    depth = float(center_depth_origin_m)+points@R[2, :]
    if surface_enabled:
        half = max(half_height, float(smoothing_m)/2.)
        value = np.clip((depth+half)/(2.*half), 0., 1.)
        wet = value*value*(3.-2.*value)
    else:
        wet = np.ones(n)
    residual = float(np.clip(residual_fraction, 0., 1.))
    scales = residual+(1.-residual)*wet
    # Retain every strip and recompute current immersion weights. The cached
    # transport includes no current wetting, body attitude, density changes,
    # or approximate/quantized geometry key.
    M = np.sum(scales[:, None, None]*parts, axis=0)
    return component_scale*.5*(M+M.T), float(np.sum(wet/n))


def assemble_added_mass_components(components, body_rotation_ned,
                                  center_depth_origin_m, *,
                                  surface_enabled=True, smoothing_m=.02):
    """Assemble V14 ellipsoid and strip components into the 6x6 matrix.

    Each component mapping contains ``kind`` (``ellipsoid`` or ``strip``),
    ``position_b``, ``rotation_local_to_body``, ``dimensions``, fluid ``rho``,
    ``component_scale``, and optional ``residual_fraction``. Strip entries
    also require ``longitudinal_axis``, ``density_per_length`` and may specify
    ``strip_count``. Results preserve the per-component matrices and wet
    fractions for comparison against V14 diagnostics.
    """
    R = np.asarray(body_rotation_ned, dtype=float).reshape(3, 3)
    total = np.zeros((6, 6))
    parts, wet = [], []
    for spec in components:
        kind = spec["kind"]
        pos = np.asarray(spec["position_b"], dtype=float).reshape(3)
        Q = np.asarray(spec.get("rotation_local_to_body", np.eye(3)), dtype=float).reshape(3, 3)
        dims = np.asarray(spec["dimensions"], dtype=float).reshape(3)
        scale = float(spec.get("component_scale", 1.))
        residual = float(spec.get("residual_fraction", 0.))
        if kind == "ellipsoid":
            vertical = R[2, :]@Q
            half = float(np.sqrt(np.sum((vertical*dims/2.)**2)))
            depth = float(center_depth_origin_m+R[2, :]@pos)
            f, mass_scale = immersion_fraction(depth, half,
                                               surface_enabled=surface_enabled,
                                               smoothing_m=smoothing_m,
                                               residual_fraction=residual)
            local = np.diag(ellipsoid_added_mass(dims, spec["rho"]))
            matrix = transport_added_mass(mass_scale*local, Q, pos)*scale
        elif kind == "strip":
            matrix, f = strip_added_mass(
                pos, Q, dims, spec["longitudinal_axis"], spec["density_per_length"],
                R, center_depth_origin_m,
                strip_count=spec.get("strip_count", 12),
                surface_enabled=surface_enabled, smoothing_m=smoothing_m,
                residual_fraction=residual, component_scale=scale)
        else:
            raise ValueError(f"unsupported added-mass component kind: {kind}")
        parts.append(matrix)
        wet.append(f)
        total += matrix
    total = .5*(total+total.T)
    return total, np.asarray(parts), np.asarray(wet)


def _added_mass_cache_key(components):
    """Freeze a small component description for exact full-wet memoization."""
    frozen = []
    for spec in components:
        frozen.append((
            spec["kind"],
            tuple(np.asarray(spec["position_b"], dtype=float).reshape(3)),
            tuple(np.asarray(spec.get("rotation_local_to_body", np.eye(3)),
                             dtype=float).reshape(9)),
            tuple(np.asarray(spec["dimensions"], dtype=float).reshape(3)),
            float(spec.get("rho", 0.)),
            float(spec.get("component_scale", 1.)),
            float(spec.get("residual_fraction", 0.)),
            int(spec.get("longitudinal_axis", 0)),
            tuple(np.asarray(spec.get("density_per_length", np.zeros(6)),
                             dtype=float).reshape(6)),
            int(spec.get("strip_count", 0)),
        ))
    return tuple(frozen)


@lru_cache(maxsize=128)
def _fully_wet_added_mass_cached(key):
    """Cache the 14-component matrix for an unchanged, fully wet layout."""
    components = []
    for (kind, position, rotation, dimensions, rho, scale, residual,
         axis, density, strip_count) in key:
        spec = {"kind": kind, "position_b": position,
                "rotation_local_to_body": np.asarray(rotation).reshape(3, 3),
                "dimensions": dimensions, "rho": rho,
                "component_scale": scale, "residual_fraction": residual}
        if kind == "strip":
            spec.update(longitudinal_axis=axis, density_per_length=density,
                        strip_count=strip_count)
        components.append(spec)
    total, parts, wet = assemble_added_mass_components(
        components, np.eye(3), 0., surface_enabled=False)
    for value in (total, parts, wet):
        value.setflags(write=False)
    return total, parts, wet


def _components_fully_wet(components, body_rotation_ned, center_depth_origin_m,
                          smoothing_m):
    """Check the same strip/ellipsoid bounds used by immersion_fraction."""
    Rz = np.asarray(body_rotation_ned, dtype=float).reshape(3, 3)[2]
    smoothing_half = max(float(smoothing_m), 0.)/2.
    for spec in components:
        position = np.asarray(spec["position_b"], dtype=float).reshape(3)
        Q = np.asarray(spec.get("rotation_local_to_body", np.eye(3)),
                       dtype=float).reshape(3, 3)
        dimensions = np.asarray(spec["dimensions"], dtype=float).reshape(3)
        vertical = Rz@Q
        center_depth = float(center_depth_origin_m+Rz@position)
        if spec["kind"] == "ellipsoid":
            extent = float(np.sqrt(np.sum((vertical*dimensions/2.)**2)))
        else:
            section = dimensions.copy()
            section[int(spec["longitudinal_axis"])] /= int(spec.get("strip_count", 12))
            extent = float(np.abs(vertical)@section/2.)
            extent += float(abs(vertical[int(spec["longitudinal_axis"])]) *
                            max(dimensions[int(spec["longitudinal_axis"])]-
                                section[int(spec["longitudinal_axis"])], 0.)/2.)
        if center_depth-extent < smoothing_half:
            return False
    return True


def v14_added_mass(state, geometry, params):
    """Assemble the source V14 14-part added-mass layout in Python.

    ``params`` uses the V14 ``P`` field layout and ``geometry`` uses the
    output field names from ``auv_geometry``. This reproduces the source part
    ordering and stowed-rod shielding. Water-surface added mass is always
    enabled here, as in V14; sea current only changes the separate Coriolis
    relative velocity and does not change this quasi-static matrix.
    """
    x = np.asarray(state, dtype=float).reshape(-1)
    if x.size < 6 or not np.isfinite(x[:6]).all():
        raise ValueError("state must contain finite NED position and attitude")
    p = params
    R = _rotation_321(*x[3:6])
    rho = float(p["env"]["rho"])
    A = p["added_mass"]
    scale = np.asarray(A.get("component_scale", np.ones(14)), dtype=float).reshape(14)
    residual = float(A.get("residual_fraction", 0.))
    specs = []

    def ellipsoid(position, rotation, dims, part_index):
        specs.append({"kind": "ellipsoid", "position_b": position,
                      "rotation_local_to_body": rotation, "dimensions": dims,
                      "rho": rho, "component_scale": scale[part_index],
                      "residual_fraction": residual})

    def strip(position, rotation, dims, axis, density, part_index):
        specs.append({"kind": "strip", "position_b": position,
                      "rotation_local_to_body": rotation, "dimensions": dims,
                      "rho": rho, "longitudinal_axis": axis,
                      "density_per_length": density,
                      "strip_count": int(A["strip_count"]),
                      "component_scale": scale[part_index],
                      "residual_fraction": residual})

    g = p["geom"]
    hull = g["hull"]
    ellipsoid(hull["center_b"], np.eye(3), [hull["L"], hull["W"], hull["H"]], 0)
    # Rod pairs: front primary/secondary and rear primary/secondary.
    for side, pindex, hinges, rotation_key in (
            ("front", 1, ("front_hinge_b", "front_secondary_hinge_b"), "R_f_arm"),
            ("rear", 3, ("rear_hinge_b", "rear_secondary_hinge_b"), "R_r_arm")):
        arm = g[side]["arm"]
        Q = np.asarray(geometry[rotation_key], dtype=float)
        density = rho*np.pi*np.array([0., (arm["H"]/2.)**2,
                                      (arm["W"]/2.)**2,
                                      (arm["W"]**2-arm["H"]**2)**2/128., 0., 0.])
        for j, hinge_key in enumerate(hinges):
            hinge = np.asarray(geometry[hinge_key], dtype=float)
            center = hinge+Q@np.array([arm["L"]/2., 0., 0.])
            strip(center, Q, [arm["L"], arm["W"], arm["H"]], 0,
                  density, pindex+j)

    # 4 main wings, then the two fixed side wings, in V14 order.
    for side, centers, rotations, first_index in (
            ("front", ("r_fwl", "r_fwr"), ("R_wfl", "R_wfr"), 5),
            ("rear", ("r_rwl", "r_rwr"), ("R_wrl", "R_wrr"), 7)):
        wing = g[side]["wing"]
        c, t, span = wing["chord"], wing["thickness"], wing["span"]
        density = rho*np.pi*np.array([(t/2.)**2, 0., (c/2.)**2,
                                      0., c**4/128., 0.])
        for j, (center_key, rotation_key) in enumerate(zip(centers, rotations)):
            strip(geometry[center_key], geometry[rotation_key],
                  [c, span/2., t], 1, density, first_index+j)
    wing = g["midwing"]
    c, span, t = wing["chord"], wing["span"], wing["thickness"]
    density = rho*np.pi*np.array([(t/2.)**2, 0., (c/2.)**2,
                                  0., c**4/128., 0.])
    for j, (center_key, rotation_key) in enumerate((
            ("r_mid_port", "R_mid_port"), ("r_mid_starboard", "R_mid_starboard"))):
        strip(geometry[center_key], geometry[rotation_key],
              [c, span, t], 1, density, 9+j)

    # Lower moving pod and upper pod, both following the rear mechanism.
    pod = g["prop"]
    ellipsoid(geometry["r_prop"], geometry["R_prop"],
              [pod["length"], pod["housing_diameter"], pod["housing_diameter"]], 11)
    fixed = p["fixed_prop"]
    ellipsoid(geometry["r_fixed_prop"], geometry["R_fixed_prop"],
              [fixed["length"], fixed["housing_diameter"], fixed["housing_diameter"]], 12)
    rudder = p["rudder"]
    fin_rotation = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
    fin_t = A["fin_thickness"]
    fin_c = rudder["chord"]
    fin_density = rho*np.pi*np.array([(fin_t/2.)**2, 0., (fin_c/2.)**2,
                                      0., fin_c**4/128., 0.])
    strip(rudder["position_b"], fin_rotation,
          [fin_c, rudder["span"], fin_t], 1, fin_density, 13)

    z = float(x[2]-p["surface"]["waterline_depth"])
    smoothing = float(A["surface_smoothing"])
    if _components_fully_wet(specs, R, z, smoothing):
        cached = _fully_wet_added_mass_cached(_added_mass_cache_key(specs))
        total, parts, wet = (cached[0].copy(), cached[1].copy(), cached[2].copy())
    else:
        total, parts, wet = assemble_added_mass_components(
            specs, R, z, surface_enabled=True, smoothing_m=smoothing)

    # The source shields the two front rods together and two rear rods
    # together when stowed. Exposure smoothstep is explicitly uncalibrated.
    if p["transition"].get("stowed_shield_enable", False):
        fold = p["fold"]
        front_angle = np.arctan2(-geometry["R_f_arm"][0, 2],
                                   geometry["R_f_arm"][0, 0])-g["front"]["arm"]["zero_angle"]
        rear_angle = np.arctan2(-geometry["R_r_arm"][0, 2],
                                 -geometry["R_r_arm"][0, 0])-g["rear"]["arm"]["zero_angle"]
        denominator = max(float(fold["delta_max"]-fold["delta_min"]), np.finfo(float).eps)
        for idx, angle in ((1, front_angle), (2, front_angle),
                           (3, rear_angle), (4, rear_angle)):
            s = np.clip((angle-fold["delta_min"])/denominator, 0., 1.)
            exposure = s*s*(3.-2.*s)
            parts[idx] *= exposure
            wet[idx] *= exposure
        total = parts.sum(axis=0)
        total = .5*(total+total.T)
    return total, np.moveaxis(parts, 0, 2), wet


def nominal_added_mass_matrices(state, geometry, params, command, fold_rates):
    """Same-state MA and its source directional derivative for allocation.

    Only pose and measured fold rates are propagated for the finite difference.
    This cacheable calculation does not advance the vehicle or its water state.
    """
    from .geometry import geometry_state
    x=np.asarray(state,float)
    base,_,_=v14_added_mass(x,geometry,params)
    tr=params['transition']
    rate=np.asarray(tr.get('MA_dot',np.zeros((6,6))),float).copy()
    if not tr['MA_dot_enable']:return base,np.zeros((6,6))
    if not tr['MA_dot_auto_enable']:return base,rate
    h=max(float(tr['MA_dot_fd_step']),1e-7)
    omega=x[9:12];angular_speed=float(np.linalg.norm(omega))
    velocity=_rotation_321(*x[3:6])@x[6:9]
    angles=np.array([command['fold_f'],command['fold_r']])
    limits=[params['fold']['delta_min'],params['fold']['delta_max']]
    def matrix_at(t):
        future=x.copy();future[:3]+=t*velocity
        if angular_speed>0.:
            K=skew(omega/angular_speed);angle=t*angular_speed
            rotation=_rotation_321(*x[3:6])@(np.eye(3)+np.sin(angle)*K+(1.-np.cos(angle))*(K@K))
            future[3:6]=[np.arctan2(rotation[2,1],rotation[2,2]),
                np.arctan2(-rotation[2,0],np.hypot(rotation[0,0],rotation[1,0])),
                np.arctan2(rotation[1,0],rotation[0,0])]
        q=np.clip(angles+t*fold_rates,*limits)
        return v14_added_mass(future,geometry_state(q[0],q[1],params),params)[0]
    plus=matrix_at(h)
    at_limit=np.any(angles-h*fold_rates<limits[0]) or np.any(angles-h*fold_rates>limits[1]) or np.any(angles+h*fold_rates<limits[0]) or np.any(angles+h*fold_rates>limits[1])
    derivative=((-3.*base+4.*plus-matrix_at(2.*h))/(2.*h)
                if at_limit else (plus-matrix_at(-h))/(2.*h))
    return base,rate+.5*(derivative+derivative.T)

