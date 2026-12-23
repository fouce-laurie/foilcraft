"""Map presentation of decoded mission telemetry (metres, WGS84 longitude/latitude)."""

from functools import lru_cache
from math import atan2, cos, degrees, hypot, isfinite, radians, sin, sqrt

from PySide6.QtCore import QObject, QTimer, Signal

GUIDANCE = ('无效', '有效', '到点', '等待', '异常')
ARRIVAL = ('未到达', '进入半径', '已到达', '等待')
PATH_TYPES = ('直线', '曲线', '盘旋')
LOS_MODES = tuple('LOS ' + kind for kind in PATH_TYPES)
GUIDANCE_TIMEOUT_S = 15
WGS84_RADIUS = 6378137.0
WGS84_FLATTENING = 1 / 298.257223563
WGS84_E2 = WGS84_FLATTENING * (2 - WGS84_FLATTENING)


def finite(value):
    return type(value) in (int, float) and isfinite(value)


def coords(value, size):
    return isinstance(value, (tuple, list)) and len(value) == size and all(map(finite, value))


def checked_origin(value):
    if not coords(value, 2) or abs(value[0]) > 180 or abs(value[1]) > 90:
        raise ValueError('任务原点需要有效的 WGS84 经度和纬度')
    return tuple(value)


@lru_cache(maxsize=8192)
def ned_to_wgs(origin, north, east, down=0):
    """Local WGS84 tangent plane → Earth-centred coordinates → longitude and latitude."""
    if north == east == down == 0:
        return origin
    a, f, e2 = WGS84_RADIUS, WGS84_FLATTENING, WGS84_E2
    lon, lat = map(radians, origin)
    c, s = cos(lat), sin(lat)
    normal = a / sqrt(1 - e2 * s * s)
    radial = (normal - down) * c - north * s
    x = radial * cos(lon) - east * sin(lon)
    y = radial * sin(lon) + east * cos(lon)
    z = (normal * (1 - e2) - down) * s + north * c
    horizontal = hypot(x, y)
    theta = atan2(z, horizontal * (1 - f))
    latitude = atan2(z + e2 * a / (1 - f) * sin(theta)**3, horizontal - e2 * a * cos(theta)**3)
    return degrees(atan2(y, x)), degrees(latitude)


def wgs_to_ne(origin, point):
    """Project a WGS84 surface position onto the north/east axes at origin."""
    def earth_position(position):
        lon, lat = map(radians, position)
        normal = WGS84_RADIUS / sqrt(1 - WGS84_E2 * sin(lat)**2)
        radial = normal * cos(lat)
        return radial * cos(lon), radial * sin(lon), normal * (1 - WGS84_E2) * sin(lat)

    lon, lat = map(radians, origin)
    dx, dy, dz = (end - start for start, end in zip(earth_position(origin), earth_position(point)))
    north = dz * cos(lat) - (dx * cos(lon) + dy * sin(lon)) * sin(lat)
    east = dy * cos(lon) - dx * sin(lon)
    return north, east


def enum_text(value, names):
    if type(value) is int:
        return names[value] if 0 <= value < len(names) else f'未知({value})'
    return value if isinstance(value, str) and value else '待回报'


def guide_mode(value):
    if isinstance(value, str):
        name = value.removeprefix('LOS').strip()
        return 'LOS ' + name if name in PATH_TYPES else value
    return f'模式 {value}' if type(value) is int else '待回报'


def identifier(value, field):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.strip():
        text = value.strip()
        return int(text) if text.isascii() and text.isdecimal() else text
    raise ValueError(f'{field}需要有效编号')


def marker_state(current, stale):
    arrival, status = current['arrival'], current['guidance']
    if status not in ('异常', '无效') and (arrival == '已到达' or (arrival == '待回报' and status == '到点')):
        return 'reached'
    if stale or status == '无效':
        return 'inactive'
    if status == '异常':
        return 'fault'
    if arrival == '等待' or status == '等待':
        return 'waiting'
    return 'inside' if arrival == '进入半径' else 'target'


class PathPages:
    def __init__(self, total, revision):
        self.total = total
        self.revision = revision
        self.pages = {}
        self.line = ()
        self.repeated = set()

    def put(self, index, points):
        if self.pages.get(index) == points:
            if len(self.pages) == self.total:
                self.repeated.add(index)
                if len(self.repeated) == self.total:
                    self.repeated.clear()
            return False
        if index in self.pages:
            # Keep only unchanged pages actually received again since the last complete response.
            self.pages = {i: self.pages[i] for i in self.repeated if i != index}
            self.repeated.clear()
            self.line = ()
        self.pages[index] = points
        if len(self.pages) == self.total:
            self.line = tuple(p for i in range(self.total) for p in self.pages[i])
        return True


class MissionGuidance(QObject):
    changed = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.origin = self.task = self.source = self.current = None
        self.legs = {}     # Target waypoint → (path id, type, start, end).
        self.reached = {}  # Confirmed endpoints in the task's local frame.
        self.pages = {}    # Path id → verified, ordered points and any pending pages.
        self._lines = None
        self.stale = False
        self.expiry = QTimer(self, interval=1000 * GUIDANCE_TIMEOUT_S, singleShot=True)
        self.expiry.timeout.connect(self.expire)

    def reset(self):
        self.expiry.stop()
        self.origin = self.task = self.source = self.current = self._lines = None
        self.legs.clear()
        self.reached.clear()
        self.pages.clear()
        self.stale = False
        self.changed.emit()

    def expire(self):
        self.stale = True
        self.changed.emit()

    def discard_path(self, path, *, partial_only=True):
        pages = self.pages.get(path)
        if pages is None:
            return False
        pages.repeated.clear()
        if partial_only and len(pages.pages) == pages.total:
            return False
        del self.pages[path]
        self._lines = None
        self.changed.emit()
        return True

    def set_origin(self, origin):
        origin = checked_origin(origin)
        if self.origin != origin:
            self.origin = origin
            self._lines = None
            self.changed.emit()

    def _scope(self, data, source):
        if source not in ('模拟', '真实') or (source == '模拟' and self.source == '真实'):
            return False
        task = data.get('task', self.task if source == self.source else None)
        if task is not None:
            task = str(identifier(task, '任务'))
        origin = checked_origin(data['origin']) if data.get('origin') is not None else None
        if self.source and (source != self.source or (self.task is not None and task != self.task)):
            self.reset()
        self.task, self.source = task, source
        if origin is not None:
            self.set_origin(origin)
        return True

    def report(self, data, source):
        if not isinstance(data, dict) or data.get('path_id') is None or data.get('waypoint') is None:
            raise ValueError('引导反馈需要路径编号和目标航点号')
        current = {k: data.get(k) for k in ('waypoint', 'path_id', 'start_n', 'start_e', 'end_n', 'end_e',
                                             'look_n', 'look_e', 'cross_track', 'look_distance', 'waypoint_distance')}
        current['waypoint'] = identifier(current['waypoint'], '目标航点')
        current['path_id'] = identifier(current['path_id'], '路径')
        for k in ('start_n', 'start_e', 'end_n', 'end_e', 'look_n', 'look_e', 'cross_track', 'look_distance', 'waypoint_distance'):
            if current[k] is not None and (not finite(current[k]) or (k.endswith('distance') and current[k] < 0)):
                raise ValueError(f'引导字段 {k} 的米制数值无效')
        current.update(guidance=enum_text(data.get('guidance'), GUIDANCE), path_type=enum_text(data.get('path_type'), PATH_TYPES),
                       arrival=enum_text(data.get('arrival'), ARRIVAL), mode=guide_mode(data.get('mode_name', data.get('guidance_mode'))))
        if not self._scope(data, source):
            return
        was_stale, self.stale = self.stale, False
        self.expiry.start()
        if self.current == current and not was_stale:
            return
        self.current = current
        key, path = current['waypoint'], current['path_id']
        end = (current['end_n'], current['end_e'])
        if marker_state(current, False) == 'reached' and None not in end:
            self.reached[key] = end
        elif current['arrival'] in ('未到达', '进入半径') and current['guidance'] == '有效':
            self.reached.pop(key, None)
        leg = (path, current['path_type'], current['start_n'], current['start_e'], current['end_n'], current['end_e'])
        old = self.legs.get(key)
        if leg != old:
            self.legs[key] = leg
            if old and old[0] != path and not any(l[0] == old[0] for l in self.legs.values()):
                self.pages.pop(old[0], None)
            self._lines = None
        self.changed.emit()

    def path(self, data, source):
        if not isinstance(data, dict):
            raise ValueError('路径点列表格式无效')
        path = data.get('path_id')  # Associate before submitting; the active leg may have advanced.
        points = data.get('points')
        if path is None or not isinstance(points, (list, tuple)):
            raise ValueError('路径点列表需要已关联的路径编号和 N/E/D 点列')
        path = identifier(path, '路径')
        index, total = data.get('sequence', 0), data.get('total', 1)
        count = data.get('point_count', len(points))
        if (type(index) is not int or type(total) is not int or not 0 <= index < total <= 255
                or type(count) is not int or not 0 <= count <= len(points)
                or ('sequence' in data or 'total' in data) and count > 9):
            raise ValueError('路径分段序号或本段有效点数不匹配')
        points = points[:count]
        if not all(isinstance(p, (tuple, list)) and len(p) == 3 and coords(p[:2], 2)
                   and (p[2] is None or finite(p[2])) for p in points):
            raise ValueError('路径点需要米制北、东坐标，下坐标可待定标')
        if not self._scope(data, source):
            return
        revision = data.get('revision')
        pages = self.pages.get(path)
        if pages is None or (total, revision) != (pages.total, pages.revision):
            pages = self.pages[path] = PathPages(total, revision)
        if pages.put(index, tuple(map(tuple, points))):
            self._lines = None
            self.changed.emit()

    def target_lines(self):
        if self._lines is None:
            lines = []
            if self.origin is not None:
                drawn = set()
                for path, pages in self.pages.items():
                    if len(pages.line) >= 2:
                        lines.append([ned_to_wgs(self.origin, n, e) for n, e, _down in pages.line])
                        drawn.add(path)
                for path, kind, sn, se, en, ee in self.legs.values():
                    if path not in drawn and kind == '直线' and None not in (sn, se, en, ee) and (sn, se) != (en, ee):
                        lines.append([ned_to_wgs(self.origin, sn, se), ned_to_wgs(self.origin, en, ee)])
            self._lines = lines
        return self._lines

    def display(self, position, fix_source):
        c = self.current
        notice = '等待 WGS84 任务原点' if self.origin is None and (c or self.pages) else ''
        view = dict(aim=None, mode=None, markers=[], tip='', notice=notice, scope=(self.source, self.task), leg=None)
        if c is None:
            return view
        view['leg'] = (c['path_id'], c['waypoint'])
        status = '遥测过期' if self.stale else c['guidance']
        title = f'{self.source} · 路径 {c["path_id"]} · 目标航点 {c["waypoint"]} · {c["path_type"]} · {c["mode"]} · {status}'
        details = [c['arrival']] if c['arrival'] != '待回报' else []
        for k, label in (('cross_track', '横向偏差'), ('look_distance', '前视距离'), ('waypoint_distance', '距航点（三维）')):
            if c[k] is not None:
                fmt = '+g' if k == 'cross_track' else 'g'
                details.append(f'{label} {c[k]:{fmt}} m')
        pages = self.pages.get(c['path_id'])
        if pages and len(pages.pages) < pages.total:
            details.append(f'路径点已收 {len(pages.pages)}/{pages.total} 包')
        elif c['path_type'] in ('曲线', '盘旋') and not (pages and len(pages.line) >= 2):
            details.append('等待路径点')
        if self.origin is not None:
            for waypoint, end in self.reached.items():
                if waypoint != c['waypoint']:
                    view['markers'].append(dict(id=waypoint, point=ned_to_wgs(self.origin, *end), state='reached',
                                                tip=f'航点 {waypoint} · 已到达'))
            state = marker_state(c, self.stale)
            if None not in (c['end_n'], c['end_e']):
                view['markers'].append(dict(id=c['waypoint'], point=ned_to_wgs(self.origin, c['end_n'], c['end_e']),
                                            state=state))
            # A LOS vector needs a reported LOS mode, a live fix and the actual look-ahead point.
            if status == '有效' and c['mode'] in LOS_MODES and state not in ('reached', 'waiting'):
                if None in (c['look_n'], c['look_e']):
                    details.append('等待前视点')
                elif position is None or fix_source != self.source:
                    details.append('等待同来源的有效艇位')
                else:
                    view['aim'] = ned_to_wgs(self.origin, c['look_n'], c['look_e'])
                    view['mode'] = c['mode']
        view['tip'] = '\n'.join(filter(None, (title, ' · '.join(details))))
        return view
