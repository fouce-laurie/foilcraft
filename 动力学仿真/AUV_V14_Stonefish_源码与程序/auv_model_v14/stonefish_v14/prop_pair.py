"""Reversible installation change using the model's existing pod offset.

The numeric kernels already consume this offset for geometry, immersion,
added mass and thrust moments. Keep their parameter layout unchanged.
"""
from copy import deepcopy
import numpy as np


def mount_state(parameters, saved=None):
    offset = np.asarray(parameters['geom']['prop']['offset_rear_tip_b'], dtype=float)
    if offset.shape != (3,) or not np.isfinite(offset).all():
        raise ValueError('推进器安装位置必须为三个有限坐标')
    if saved is None:
        return dict(enabled=False, original_offset_b=offset.tolist(), shift_b=[0., 0., 0.])
    enabled = saved.get('enabled')
    if type(enabled) is not bool:
        raise ValueError('双推进器下移开关必须为布尔值')
    base = np.asarray(saved['original_offset_b'], dtype=float)
    shift = np.asarray(saved['shift_b'], dtype=float)
    if base.shape != (3,) or shift.shape != (3,) or not np.isfinite([base, shift]).all():
        raise ValueError('双推进器安装会话坐标无效')
    if not enabled and np.any(shift != 0):
        raise ValueError('关闭下移开关时安装位移必须为零')
    if not np.allclose(base + shift, offset, rtol=0, atol=1e-12):
        raise ValueError('双推进器开关状态与保存的安装位置不一致')
    return dict(enabled=enabled, original_offset_b=base.tolist(), shift_b=shift.tolist())


def set_lowered(parameters, current, enabled):
    current = mount_state(parameters, current)
    relative = np.asarray(parameters['fixed_prop']['offset_from_folding_b'], dtype=float)
    distance = -float(relative[2])
    if enabled and (distance <= 0 or np.any(np.abs(relative[:2]) > 1e-12)):
        raise ValueError('整体下移要求上推进器位于下推进器正上方')
    shift = [0., 0., distance if enabled else 0.]
    result = deepcopy(parameters)
    result['geom']['prop']['offset_rear_tip_b'] = (
        np.asarray(current['original_offset_b']) + shift).tolist()
    saved = dict(enabled=bool(enabled), original_offset_b=current['original_offset_b'], shift_b=shift)
    return result, mount_state(result, saved)
