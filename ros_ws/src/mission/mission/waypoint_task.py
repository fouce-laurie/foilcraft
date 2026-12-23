"""航点任务的纯逻辑：NED 距离、模态匹配与索引推进。"""

import math


class WaypointTask:
    def __init__(self, mission_id, waypoints):
        if not mission_id or not waypoints or len(waypoints) > 1000:
            raise ValueError('任务 ID 和 1~1000 个航点必填')
        for waypoint in waypoints:
            values = (waypoint.north_m, waypoint.east_m, waypoint.down_m,
                      waypoint.acceptance_radius_m)
            if not all(math.isfinite(value) for value in values):
                raise ValueError('航点包含非有限坐标')
            if waypoint.acceptance_radius_m <= 0:
                raise ValueError('航点到达半径必须大于零')
            if waypoint.required_mode not in ('AUV', 'FOIL'):
                raise ValueError('航点所需模态必须为 AUV 或 FOIL')
        self.mission_id = mission_id
        self.waypoints = tuple(waypoints)
        self.index = 0
        self.route_start = None  # 由任务管理器根据导航位置记录航线起点。

    @property
    def complete(self):
        return self.index >= len(self.waypoints)

    @property
    def current(self):
        return None if self.complete else self.waypoints[self.index]

    def reached(self, position, active_mode):
        target = self.current
        if target is None or target.required_mode != active_mode:
            return False
        distance = math.dist(position,
                             (target.north_m, target.east_m, target.down_m))
        if distance <= target.acceptance_radius_m:
            self.index += 1
            return True
        # 两种模态都使用三维球形到达范围，不能分别判断水平和深度误差。
        return False
