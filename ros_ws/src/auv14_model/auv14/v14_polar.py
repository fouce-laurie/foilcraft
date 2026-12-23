"""Onboard V14 section polar lookup; source-derived NumPy equations.

This is the coefficient-selection part of ``auv_force_side_wings.m``. It does
not invent polar data: the caller passes the V14 hydro values and table arrays.
"""

import numpy as np


def _table(axis, values, query, name):
    x = np.asarray(axis, dtype=float).reshape(-1)
    y = np.asarray(values, dtype=float).reshape(-1)
    if x.size < 2 or x.size != y.size or not np.isfinite(np.r_[x, y, query]).all():
        raise ValueError(f"{name} table must contain at least two finite paired samples")
    order = np.argsort(x, kind="stable")
    x, y = x[order], y[order]
    if np.any(np.diff(x) <= 0.):
        raise ValueError(f"{name} table angle axis must be strictly increasing")
    return float(np.interp(float(query), x, y))


def foil_lookup_coefficients(alpha_rad, hydro, tables):
    """Return ``(CL, CD, xcp_m, post_stall)`` using V14 table rules.

    ``hydro`` maps V14 ``P.hydro.midwing`` fields (``alpha_stall``,
    ``CL_alpha``, ``CL_max``, ``CD0``, ``K``, and optional
    ``use_common_table``). ``tables`` maps V14 ``P.hydro`` fields such as
    ``foil_alpha_deg``, ``foil_CL``, ``foil_CD_alpha_deg``, ``foil_CD``,
    ``foil_xcp_alpha_deg``, ``foil_xcp_from_mac_m``, ``foil_CD90``,
    ``foil_table_enable`` and ``foil_table_enforce_symmetry``.

    The returned pressure center is measured from MAC in metres, matching the
    source model. A ``NaN`` center means use the caller's geometric reference.
    No Stonefish length scaling or polar calibration is performed here.
    """
    alpha = float(alpha_rad)
    if not np.isfinite(alpha):
        raise ValueError("alpha_rad must be finite")
    required = ("alpha_stall", "CL_alpha", "CL_max", "CD0", "K")
    if any(key not in hydro for key in required):
        raise ValueError("hydro must provide V14 alpha_stall, CL_alpha, CL_max, CD0, and K")
    alpha_stall, cl_slope, cl_limit, cd0, induced_k = map(float,
        (hydro[k] for k in required))
    if (not np.isfinite([alpha_stall, cl_slope, cl_limit, cd0, induced_k]).all() or
            alpha_stall <= 0. or cl_limit <= 0. or cd0 < 0. or induced_k < 0.):
        raise ValueError("V14 foil hydro coefficients must be finite and physically bounded")

    table_enabled = bool(tables.get("foil_table_enable", False))
    use_table = (table_enabled and bool(hydro.get("use_common_table", True)) and
                 len(np.asarray(tables.get("foil_alpha_deg", [])).reshape(-1)) >= 2 and
                 len(np.asarray(tables.get("foil_alpha_deg", [])).reshape(-1)) ==
                 len(np.asarray(tables.get("foil_CL", [])).reshape(-1)))
    symmetry = bool(tables.get("foil_table_enforce_symmetry", False))
    alpha_deg = float(np.rad2deg(alpha))
    post_stall = False

    if use_table:
        axis = np.asarray(tables["foil_alpha_deg"], dtype=float).reshape(-1)
        values = np.asarray(tables["foil_CL"], dtype=float).reshape(-1)
        if not np.isfinite(np.r_[axis, values]).all():
            raise ValueError("V14 CL table must be finite")
        limit_deg = min(float(np.max(axis)), -float(np.min(axis)))
        if limit_deg <= 0.:
            raise ValueError("V14 CL table must cover positive and negative angles")
        query_deg = float(np.clip(alpha_deg, -limit_deg, limit_deg))
        if symmetry:
            magnitude = abs(query_deg)
            cl = np.sign(alpha_deg)*.5*(_table(axis, values, magnitude, "CL")-
                                         _table(axis, values, -magnitude, "CL"))
        else:
            cl = _table(axis, values, query_deg, "CL")
        alpha_cl = np.deg2rad(limit_deg)
    else:
        alpha_cl = alpha_stall
        cl = cl_slope*np.clip(alpha, -alpha_cl, alpha_cl)
    cl = float(np.clip(cl, -cl_limit, cl_limit))
    cd90 = float(tables.get("foil_CD90", np.nan))
    if abs(alpha) > alpha_cl:
        if not np.isfinite(cd90) or cd90 < 0.:
            raise ValueError("finite nonnegative foil_CD90 is required beyond CL table/stall limit")
        sine, cosine = np.sin(alpha_cl), np.cos(alpha_cl)
        a2 = (abs(cl)-cd90*sine*cosine)*sine/max(cosine*cosine, 1e-9)
        magnitude = abs(alpha)
        cl = float(np.clip(np.sign(alpha)*(.5*cd90*np.sin(2.*magnitude)+
                          a2*cosine**2/max(np.sin(magnitude), 1e-9)), -cl_limit, cl_limit))
        post_stall = True

    cd_table_axis = np.asarray(tables.get("foil_CD_alpha_deg", []), dtype=float).reshape(-1)
    cd_table = np.asarray(tables.get("foil_CD", []), dtype=float).reshape(-1)
    use_cd_table = use_table and cd_table_axis.size >= 2 and cd_table_axis.size == cd_table.size
    if use_cd_table:
        if not np.isfinite(np.r_[cd_table_axis, cd_table]).all():
            raise ValueError("V14 CD table must be finite")
        limit_cd_deg = min(float(np.max(cd_table_axis)), -float(np.min(cd_table_axis)))
        if limit_cd_deg <= 0.:
            raise ValueError("V14 CD table must cover positive and negative angles")
        query_deg = float(np.clip(alpha_deg, -limit_cd_deg, limit_cd_deg))
        if symmetry:
            magnitude = abs(query_deg)
            cd = .5*(_table(cd_table_axis, cd_table, magnitude, "CD")+
                     _table(cd_table_axis, cd_table, -magnitude, "CD"))
        else:
            cd = _table(cd_table_axis, cd_table, query_deg, "CD")
        cd = max(float(cd), 0.)
        alpha_cd = np.deg2rad(limit_cd_deg)
    else:
        alpha_cd = alpha_cl
        edge_cl = float(np.clip(cl_slope*alpha_cd, -cl_limit, cl_limit))
        cd = cd0+induced_k*(cl**2 if abs(alpha) <= alpha_cd else edge_cl**2)
    if abs(alpha) > alpha_cd:
        if not np.isfinite(cd90) or cd90 < 0.:
            raise ValueError("finite nonnegative foil_CD90 is required beyond CD table/stall limit")
        cosine = np.cos(alpha_cd)
        b2 = (cd-cd90*np.sin(alpha_cd)**2)/max(cosine, 1e-9)
        cd = max(float(cd90*np.sin(abs(alpha))**2+b2*np.cos(abs(alpha))), 0.)
        post_stall = True

    xcp = np.nan
    x_axis = np.asarray(tables.get("foil_xcp_alpha_deg", []), dtype=float).reshape(-1)
    x_values = np.asarray(tables.get("foil_xcp_from_mac_m", []), dtype=float).reshape(-1)
    if x_axis.size >= 2 and x_axis.size == x_values.size:
        xcp = _table(x_axis, x_values,
                     float(np.clip(alpha_deg, np.min(x_axis), np.max(x_axis))), "xcp")
    if not np.isfinite([cl, cd]).all():
        raise ValueError("V14 foil polar produced a non-finite coefficient")
    return cl, cd, float(xcp), post_stall

