"""不依赖 ROS 的导航计算，方便用普通 Python 检查每一步。

采用简单的“速度推算 + 位置观测修正”，不是完整惯导 EKF。
INS 给姿态和角速度，DVL 给对地线速度，GNSS 修正水平位置，深度计修正 down。
不积分原始加速度，因此不用在这里猜测加速度是否已经去掉重力。
"""

import math
from .coordinate import body_to_world_vector


def finite_numbers(values):
    for value in values:
        if not math.isfinite(value):
            return False
    return True


def fresh(stamp, now, timeout):
    # 不接受零时间、未来时间，也不靠“刚收到”掩盖旧测量。
    age = now - stamp
    return stamp > 0.0 and age >= 0.0 and age <= timeout


def geodetic_to_ecef(latitude, longitude, altitude):
    """WGS84 经纬度和椭球高 -> 地心直角坐标，单位米。"""
    latitude = math.radians(latitude)
    longitude = math.radians(longitude)
    earth_radius = 6378137.0
    eccentricity_squared = 6.69437999014e-3
    sin_latitude = math.sin(latitude)
    radius = earth_radius / math.sqrt(1.0 - eccentricity_squared * sin_latitude * sin_latitude)
    x = (radius + altitude) * math.cos(latitude) * math.cos(longitude)
    y = (radius + altitude) * math.cos(latitude) * math.sin(longitude)
    z = (radius * (1.0 - eccentricity_squared) + altitude) * sin_latitude
    return [x, y, z]


def geodetic_to_ned(latitude, longitude, origin_latitude, origin_longitude, origin_altitude):
    """水平定位投影到固定原点。高度沿用原点，不使用GPS高度替代深度计。

    适用于局部作业区；天线杆臂由上游适配器补偿至艇体原点。
    """
    origin = geodetic_to_ecef(origin_latitude, origin_longitude, origin_altitude)
    point = geodetic_to_ecef(latitude, longitude, origin_altitude)
    dx = point[0] - origin[0]
    dy = point[1] - origin[1]
    dz = point[2] - origin[2]
    latitude_rad = math.radians(origin_latitude)
    longitude_rad = math.radians(origin_longitude)
    north = -math.sin(latitude_rad) * math.cos(longitude_rad) * dx
    north = north - math.sin(latitude_rad) * math.sin(longitude_rad) * dy
    north = north + math.cos(latitude_rad) * dz
    east = -math.sin(longitude_rad) * dx + math.cos(longitude_rad) * dy
    return [north, east]


class FusionState:
    def __init__(self, max_step_sec, drift_variance_per_sec, max_fix_jump_m, max_depth_jump_m):
        self.max_step_sec = max_step_sec
        self.drift_variance_per_sec = drift_variance_per_sec
        self.max_fix_jump_m = max_fix_jump_m
        self.max_depth_jump_m = max_depth_jump_m
        self.position = [0.0, 0.0, 0.0]
        self.variance = [1000000.0, 1000000.0, 1000000.0]
        self.horizontal_ready = False
        self.depth_ready = False
        self.last_time = None
        self.last_fix_stamp = 0.0
        self.last_depth_stamp = 0.0
        self.minimum_fix_time = 0.0
        self.position_source = ''
        self.detail = '等待水平定位和深度初始化'

    def interrupt(self, now):
        # 缺速度/姿态的空白时间不能当成艇静止。
        # 恢复后需要新的位置观测，不用旧GPS包装出新位置。
        if self.horizontal_ready or self.depth_ready:
            self.minimum_fix_time = now
        self.horizontal_ready = False
        self.depth_ready = False
        self.last_time = None

    def correct_axis(self, index, measurement, measurement_variance):
        # 不确定性越大的估计，越应相信新测量。
        old_variance = self.variance[index]
        weight = old_variance / (old_variance + measurement_variance)
        error = measurement - self.position[index]
        self.position[index] = self.position[index] + weight * error
        self.variance[index] = max(1e-9, (1.0 - weight) * old_variance)

    def update(self, now, orientation, velocity, fix, depth):
        if self.last_time is not None:
            dt = now - self.last_time
            if dt < 0.0 or dt > self.max_step_sec:
                # 时钟倒退时旧测量时间也失效，需要新会话的数据。
                if dt < 0.0:
                    self.last_fix_stamp = 0.0
                    self.last_depth_stamp = 0.0
                self.interrupt(now)
                self.minimum_fix_time = now
                self.detail = '时间跳变，等待重新定位'
                return False
        else:
            dt = 0.0
        self.last_time = now
        world_velocity = body_to_world_vector(velocity['linear'], orientation['quaternion'])

        # 先预测：距离 = 速度 × 时间。只有已初始化的轴才允许推算。
        # 方差为工程近似；把相关误差和姿态误差归入保守的漂移增长项。
        velocity_variance = max(velocity['variance'])
        for index in range(3):
            ready = self.horizontal_ready
            if index == 2:
                ready = self.depth_ready
            if ready:
                self.position[index] = self.position[index] + world_velocity[index] * dt
                self.variance[index] = self.variance[index] + velocity_variance * dt * dt
                self.variance[index] = self.variance[index] + self.drift_variance_per_sec * dt

        self.detail = '速度推算；仅对新测量进行位置修正'
        # 同一个GNSS样本只能修正一次。RTK和GPS也不能在同一时刻重复加权。
        if fix is not None and fix['stamp'] > self.last_fix_stamp:
            if fix['stamp'] >= self.minimum_fix_time:
                error_north = fix['position'][0] - self.position[0]
                error_east = fix['position'][1] - self.position[1]
                jump = math.hypot(error_north, error_east)
                if not self.horizontal_ready:
                    self.position[0] = fix['position'][0]
                    self.position[1] = fix['position'][1]
                    self.variance[0] = fix['variance'][0]
                    self.variance[1] = fix['variance'][1]
                    self.horizontal_ready = True
                elif jump <= self.max_fix_jump_m:
                    self.correct_axis(0, fix['position'][0], fix['variance'][0])
                    self.correct_axis(1, fix['position'][1], fix['variance'][1])
                else:
                    self.detail = '拒绝水平定位跳点，继续速度推算'
                    fix = None
                if fix is not None:
                    self.last_fix_stamp = fix['stamp']
                    self.position_source = fix['source']

        if depth is not None and depth['stamp'] > self.last_depth_stamp:
            if depth['stamp'] >= self.minimum_fix_time:
                jump = abs(depth['down'] - self.position[2])
                if not self.depth_ready:
                    self.position[2] = depth['down']
                    self.variance[2] = depth['variance']
                    self.depth_ready = True
                elif jump <= self.max_depth_jump_m:
                    self.correct_axis(2, depth['down'], depth['variance'])
                else:
                    self.detail = '拒绝深度跳点，继续速度推算'
                    depth = None
                if depth is not None:
                    self.last_depth_stamp = depth['stamp']

        if not self.horizontal_ready or not self.depth_ready:
            self.detail = '等待新的水平定位和深度初始化'
            return False
        return True
