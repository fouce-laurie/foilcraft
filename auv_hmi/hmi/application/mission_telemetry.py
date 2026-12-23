"""Navigation fixes, confirmed mission execution and coordinates shared by both map views."""

from math import cos, isfinite, pi, radians, sin, sqrt
from time import monotonic

from PySide6.QtCore import QObject, QTimer, Signal

from hmi.application.mission_guidance import MissionGuidance, checked_origin
from hmi.application.mission_plan import waypoint_id

FIX_TIMEOUT_S = 15


def wgs_position(lon, lat, basis='WGS84'):
    """Invert the GCJ display offset for the local WGS84 canvas, never alter stored input."""
    if basis == 'WGS84' or not (72.004 <= lon <= 137.8347 and 0.8293 <= lat <= 55.8271):
        return lon, lat
    x, y = lon, lat
    for _ in range(3):
        a, b = x - 105, y - 35
        waves = (40 / 3) * (sin(6 * a * pi) + sin(2 * a * pi))
        dy = (
            -100
            + 2 * a
            + 3 * b
            + 0.2 * b * b
            + 0.1 * a * b
            + 0.2 * sqrt(abs(a))
            + waves
            + (20 * sin(b * pi) + 40 * sin(b * pi / 3) + 160 * sin(b * pi / 12) + 320 * sin(b * pi / 30))
            * 2
            / 3
        )
        dx = (
            300
            + a
            + 2 * b
            + 0.1 * a * a
            + 0.1 * a * b
            + 0.1 * sqrt(abs(a))
            + waves
            + (20 * sin(a * pi) + 40 * sin(a * pi / 3) + 150 * sin(a * pi / 12) + 300 * sin(a * pi / 30))
            * 2
            / 3
        )
        phi = radians(y)
        k = 1 - 0.00669342162296594323 * sin(phi) ** 2
        x = lon - dx * 180 * sqrt(k) / (6378245 * cos(phi) * pi)
        y = lat - dy * 180 * k**1.5 / (6378245 * (1 - 0.00669342162296594323) * pi)
    return x, y


def number(value):
    return type(value) in (int, float) and isfinite(value)


def execution_report(data):
    if not isinstance(data, dict):
        raise ValueError('任务反馈格式无效')
    if data.get('clear') is True:
        return None
    task = data.get('task')
    if not isinstance(task, str) or not task.strip() or len(task) > 80:
        raise ValueError('请填写任务标识')

    def identifier(value):
        return waypoint_id(str(value))

    def identifiers(key):
        values = data.get(key, [])
        if not isinstance(values, list) or len(values) > 5000:
            raise ValueError('航点反馈列表无效')
        return set(map(identifier, values))

    reached, pending = identifiers('reached'), identifiers('pending')
    target = identifier(data['target']) if data.get('target') not in (None, '') else None
    if reached & pending or target in reached:
        raise ValueError('当前、已到达和待到达航点的状态冲突')
    radius = data.get('radius')
    if radius is not None and (not number(radius) or radius < 0):
        raise ValueError('有效半径须为非负数，留空则使用航点配置')
    return dict(
        task=task.strip(),
        route=identifier(data.get('route')),
        target=target,
        reached=sorted(reached),
        pending=sorted(pending - {target}),
        radius=radius,
    )


class MissionTelemetry(QObject):
    fix_lost = Signal()
    navigation_changed = Signal()
    task_changed = Signal()
    execution_changed = Signal()
    plan_changed = Signal(object)

    def __init__(self, parent):
        super().__init__(parent)
        self.track = []  # None separates fixes across outages.
        self.active = False
        self.origin = self.task_source = None
        self.task_id = 0
        self.position = self.heading = self.execution = self.last_fix = None
        self.fix_source = None
        self.guidance = MissionGuidance(self)
        self.guidance.changed.connect(self.navigation_changed)
        self.execution_source = ''
        self.plan = []
        self.expiry = QTimer(self, interval=1000 * FIX_TIMEOUT_S, singleShot=True)
        self.expiry.timeout.connect(self.lose_fix)

    def start(self, origin, source):
        self.origin = checked_origin(origin)
        self.task_source = source
        self.task_id += 1
        self.active = True
        self.track[:] = [self.origin]
        self.guidance.reset()
        self.task_changed.emit()

    def end(self):
        if self.active:
            self.active = False
            self.guidance.expiry.stop()
            self.guidance.expire()
            self.task_changed.emit()

    def cancel_start(self):
        """The start frame could not be sent on this link."""
        self.active = False
        self.origin = self.task_source = None
        self.track.clear()
        self.guidance.reset()
        self.task_changed.emit()

    def fix(self, lon, lat, source='真实'):
        now = monotonic()
        if self.last_fix is not None and (now - self.last_fix >= FIX_TIMEOUT_S or self.fix_source != source):
            self.lose_fix()
        self.last_fix = now
        self.fix_source = source
        point = (lon, lat)
        self.position = point
        if self.active and source == self.task_source and self.track[-1] != point:
            self.track.append(point)
        self.expiry.start()
        self.navigation_changed.emit()

    def lose_fix(self):
        self.expiry.stop()
        if self.active and self.track[-1] is not None:
            self.track.append(None)
        self.position = self.heading = self.last_fix = self.fix_source = None
        self.fix_lost.emit()
        self.navigation_changed.emit()

    def bearing(self, angle):
        self.heading = float(angle) % 360 if number(angle) and 0 <= angle <= 360 else None
        self.navigation_changed.emit()

    def report(self, data, source):
        if source == '模拟' and self.execution_source == '真实':
            raise ValueError('任务执行状态正在使用真实遥测')
        value = execution_report(data)
        self.execution_source = source
        if self.guidance.source == source and (value is None or (
                self.guidance.task is not None and value['task'] != self.guidance.task)):
            self.guidance.reset()
        if value != self.execution:
            self.execution = value
            self.execution_changed.emit()

    def set_plan(self, paths):
        if paths != self.plan:
            self.plan = paths
            self.plan_changed.emit(paths)

    def navigation(self):
        segments = []
        line = []
        for point in self.track:
            if point is None:
                if line:
                    segments.append(line)
                line = []
            else:
                line.append(point)
        if line:
            segments.append(line)
        return dict(task_id=self.task_id, segments=segments, position=self.position, heading=self.heading)
