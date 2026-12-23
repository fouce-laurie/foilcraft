"""Exact small mathematical kernels shared by V8 dynamics and controllers."""
import numpy as np

def skew(v):
    x, y, z = np.asarray(v, dtype=float).reshape(3)
    return np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]], dtype=float)

def rotation_321(phi, theta, psi):
    """Body-to-NED rotation for the model's yaw-pitch-roll convention."""
    cr, sr = np.cos(phi), np.sin(phi)
    ct, st = np.cos(theta), np.sin(theta)
    cy, sy = np.cos(psi), np.sin(psi)
    return np.array([[ct*cy, sr*st*cy-cr*sy, cr*st*cy+sr*sy],
                     [ct*sy, sr*st*sy+cr*cy, cr*st*sy-sr*cy],
                     [-st, sr*ct, cr*ct]])

def euler_rate_matrix(phi, theta, cos_theta_min=1e-4):
    """Map body rates [p,q,r] to Euler angle rates; V8 clamps near singularity."""
    c, s = np.cos(phi), np.sin(phi)
    ct = np.cos(theta)
    if abs(ct) < cos_theta_min:
        ct = np.copysign(cos_theta_min, ct if ct else 1.0)
    tt = np.sin(theta) / ct
    return np.array([[1, s*tt, c*tt], [0, c, -s], [0, s/ct, c/ct]])

def ballast_flow(mass, commands, capacities, rates):
    """V8 net fill-minus-drain mass rates with boundary saturation."""
    mass = np.asarray(mass, dtype=float).reshape(2)
    commands = np.clip(np.asarray(commands, dtype=float).reshape(4), 0, 1)
    cap = np.asarray(capacities, dtype=float).reshape(2)
    rates = np.asarray(rates, dtype=float).reshape(4)
    drain = commands[:2] * rates[:2]
    fill = commands[2:] * rates[2:]
    mdot = fill - drain
    mdot = np.where((mass <= 0) & (mdot < 0), 0., mdot)
    mdot = np.where((mass >= cap) & (mdot > 0), 0., mdot)
    next_mass = np.clip(mass + mdot, 0, cap)
    flow = np.r_[np.maximum(-mdot, 0.), np.maximum(mdot, 0.)]
    return mdot, next_mass, flow

def rigid_mass_matrix(mass, cg_b, inertia_origin_b):
    """Build symmetric V8 rigid-body mass matrix from origin inertia."""
    cg = np.asarray(cg_b, dtype=float).reshape(3)
    io = np.asarray(inertia_origin_b, dtype=float).reshape(3, 3)
    mrb = np.block([[mass*np.eye(3), -mass*skew(cg)],
                    [mass*skew(cg), io]])
    return 0.5 * (mrb + mrb.T)
