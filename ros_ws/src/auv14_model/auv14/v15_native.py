"""V15 generated RHS and its MATLAB v7.3 full-attitude hydrostatic data."""
from functools import lru_cache
from pathlib import Path
import ctypes
import json

import numpy as np
from scipy.io import loadmat

from .parameters import _data_directory


@lru_cache(maxsize=1)
def runtime():
    from ament_index_python.packages import get_package_prefix

    prefix = Path(get_package_prefix('auv14_model'))
    lib = ctypes.CDLL(str(prefix / 'lib/libv15_control_rhs.so'))
    array = np.ctypeslib.ndpointer(dtype=np.float64, flags='C_CONTIGUOUS')
    lib.v15_rhs.argtypes = [array, ctypes.c_int, array, array, ctypes.c_double,
                            array, array, array, array, ctypes.c_char_p]
    lib.v15_rhs.restype = ctypes.c_int
    lib.v15_buoyancy.argtypes = [ctypes.c_char_p, array, ctypes.c_double,
                                ctypes.c_double, ctypes.c_int, array, ctypes.c_char_p]
    lib.v15_buoyancy.restype = ctypes.c_int
    data = _data_directory()
    packed = np.asarray(loadmat(data / 'v15_native_parameters.mat')['packed'], float).ravel()
    fields = json.loads((data / 'v15_native_layout.json').read_text())
    layout = {field['path']: (int(field['offset']), int(field['count'])) for field in fields}
    return lib, packed, layout


def evaluate(state, values, parameters, geometric, time=0.):
    lib, _, _ = runtime()
    state, values, parameters, geometric = (
        np.ascontiguousarray(vector, dtype=float).ravel()
        for vector in (state, values, parameters, geometric)
    )
    if state.size not in (14, 18, 22) or (values.size, parameters.size, geometric.size) != (27, 1821, 7):
        raise ValueError('Invalid V15 numerical ABI dimensions')
    derivative = np.empty_like(state)
    wrench, mass = np.empty(6), np.empty(36)
    error = ctypes.create_string_buffer(2048)
    if lib.v15_rhs(state, state.size, values, parameters, time, geometric, derivative, wrench, mass, error):
        raise ValueError(error.value.decode())
    return derivative, wrench, mass.reshape((6, 6), order='F')


@lru_cache(maxsize=1)
def _default_lookup_path():
    from ament_index_python.packages import get_package_share_directory
    return Path(get_package_share_directory('auv14_model')) / 'data/v15_buoyancy_lookup.mat'


def lookup_buoyancy(eta, parameters):
    from .buoyancy import _mesh

    lib, _, _ = runtime()
    buoy = parameters['buoy']
    path = str(buoy.get('v15_lookup_path') or _default_lookup_path()).encode()
    pose = np.ascontiguousarray(eta, dtype=float)[:6]
    if pose.size != 6 or not np.isfinite(pose).all():
        raise ValueError('Invalid V15 buoyancy pose')
    result = np.empty(14)
    error = ctypes.create_string_buffer(2048)
    if lib.v15_buoyancy(path, pose, parameters['surface']['waterline_depth'],
                        buoy['lookup_boundary_blend_deg'], parameters['geom']['lateral_symmetry_enable'],
                        result, error):
        raise ValueError(error.value.decode())
    scale, origin = buoy['mesh_length_scale'], buoy['body_origin_mesh']
    _, _, full_volume, center = _mesh(str(buoy['mesh_path']), scale, *origin)
    if (abs(full_volume - result[6]) > 1e-10 or np.max(np.abs(center - result[7:10])) > 1e-10 or
            np.max(np.abs(origin - result[10:13])) > 1e-12 or abs(scale - result[13]) > 1e-12):
        raise ValueError('V15 lookup and displacement mesh geometry disagree')
    return result[0], result[1:4], result[4], {
        'source': 'v15_full_attitude', 'full_volume': result[6],
        'inside_table_angles': True, 'submergence_height_m': result[5],
    }
