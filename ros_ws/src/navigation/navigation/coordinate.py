"""NED 世界系与 FRD 艇体系之间的三维点/位移转换。

沿用 uv_control.coordinate 的 Rz(yaw)·Ry(pitch)·Rx(roll) 约定。
ROS 四元数按 (x, y, z, w) 输入，角度由 ROS 姿态表示，不使用度数。
"""

import math


def _unit_quaternion(quaternion):
    if len(quaternion) != 4 or not all(math.isfinite(v) for v in quaternion):
        raise ValueError('quaternion must contain four finite values')
    length = math.sqrt(sum(v * v for v in quaternion))
    if length < 1e-12:
        raise ValueError('quaternion norm is zero')
    return tuple(v / length for v in quaternion)


def _rotate(vector, quaternion):
    """用单位四元数将艇体系向量旋转到 NED 世界系。"""
    x, y, z, w = quaternion
    vx, vy, vz = vector
    # q * v * q^-1 的展开形式，避免引入额外数学依赖。
    tx = 2.0 * (y * vz - z * vy)
    ty = 2.0 * (z * vx - x * vz)
    tz = 2.0 * (x * vy - y * vx)
    return (
        vx + w * tx + y * tz - z * ty,
        vy + w * ty + z * tx - x * tz,
        vz + w * tz + x * ty - y * tx,
    )


def body_to_world_vector(vector, quaternion):
    """艇体系位移/速度 → 世界系；不叠加艇体原点平移。"""
    return _rotate(vector, _unit_quaternion(quaternion))


def world_to_body_vector(vector, quaternion):
    """世界系位移/速度 → 艇体系；使用旋转矩阵的逆。"""
    x, y, z, w = _unit_quaternion(quaternion)
    return _rotate(vector, (-x, -y, -z, w))


def body_to_world_point(point, origin, quaternion):
    """艇体系点 → NED 世界系点，p_w = t + R p_b。"""
    rotated = body_to_world_vector(point, quaternion)
    return tuple(a + b for a, b in zip(origin, rotated))


def world_to_body_point(point, origin, quaternion):
    """NED 世界系点 → 艇体系点，p_b = R^-1 (p_w - t)。"""
    return world_to_body_vector(tuple(a - b for a, b in zip(point, origin)), quaternion)
