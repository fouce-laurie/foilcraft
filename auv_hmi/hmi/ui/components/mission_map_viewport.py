"""地图视口、在线/离线共用的航线图例和显示参数。"""
from hmi.application.mission_telemetry import number, wgs_position
from hmi.ui.components.mission_symbols import SymbolLegend, stroke
from colorsys import hsv_to_rgb
from itertools import pairwise
from math import sqrt

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtPositioning import QGeoCoordinate
from PySide6.QtWidgets import QAbstractItemView, QFrame, QLabel, QListWidget, QListWidgetItem, QStackedWidget, QVBoxLayout


# 截图中胶东半岛的中心和左右边界跨度。按可用宽度换算，适配窗口和系统缩放。
HOME_CENTER = (121.06, 37.05)
HOME_LONGITUDE_SPAN = 6.13
EXPANDED_SCALE = sqrt(2)  # 高德的半个缩放级别，离线投影也使用同一倍率。
LEG_FONT_STOPS = ((3, 7), (18, 12))  # (缩放级别, 航段距离字号 px)，两端以外保持端点字号。
# 同址起终点只有在两行都到达后才显示完成勾。None 沿用规划符号。
MARKER_STATE_PRIORITY = ('target', 'pending', None, 'reached')
_PALETTE = ('#88A8C6', '#ffb858', '#95e38b', '#d6a3ff', '#ff849c', '#5ce3c4', '#a9b8ff', '#f4dd6e')


def route_color(number):
    index = int(number) - 1
    if 0 <= index < len(_PALETTE):
        return _PALETTE[index]
    rgb = hsv_to_rgb((index * 0.61803398875) % 1, 0.53, 0.98)
    return '#' + ''.join(f'{round(channel * 255):02x}' for channel in rgb)


def _route_legs(paths, coordinates):
    """只测量实际画出的航段。原始装订坐标保留各自的坐标系。"""
    positions = [wgs_position(*point) for point in coordinates]
    geos = [QGeoCoordinate(lat, lon) for lon, lat in positions]
    # 沿用地图的六位小数同址规则，折返航段共用一个中点读数。
    keys = [(round(lon, 6), round(lat, 6)) for lon, lat in positions]
    seen = set()
    legs = []
    for path in paths:
        for start, end in pairwise(path):
            key = frozenset((keys[start], keys[end]))
            if len(key) == 1 or key in seen:
                continue
            seen.add(key)
            meters = geos[start].distanceTo(geos[end])
            label = f'{meters:.1f} m' if meters < 1000 else f'{meters / 1000:.3f} km'
            legs.append(dict(start=start, end=end, meters=meters, label=label))
    return legs


def route_scene(routes, execution=None):
    scene = []
    for route in routes:
        points = route.waypoints
        rows = {point.number: index for index, point in enumerate(points)}
        # 将连续的有效连接合成一条折线。预留号尚无坐标时不画该段。
        paths = []
        for index, point in enumerate(points):
            target = rows.get(point.next_number)
            if target is None or target == index:
                continue
            if paths and paths[-1][-1] == index:
                paths[-1].append(target)
            else:
                paths.append([index, target])
        coordinates = [p.coordinates() for p in points]
        start, end = route.endpoint_indices()
        markers = [dict(rows=[i], role='normal') for i in range(len(points)) if i not in (start, end)]
        if start is not None:
            a, b = coordinates[start], coordinates[end]
            if a[2] != b[2]:
                a, b = wgs_position(*a), wgs_position(*b)
            if all(round(x, 6) == round(y, 6) for x, y in zip(a[:2], b[:2])):
                endpoint_rows = [start] if start == end else [start, end]
                markers.append(dict(rows=endpoint_rows, role='both'))
            else:
                markers.extend((dict(rows=[start], role='start'), dict(rows=[end], role='end')))
        statuses = [None] * len(points)
        target = None
        radii = [p.arrival_radius for p in points]
        if execution and execution['route'] == route.number:
            for key, status in [('pending', 'pending'), ('reached', 'reached')]:
                for point_id in execution[key]:
                    if point_id in rows:
                        statuses[rows[point_id]] = status
            target = rows.get(execution['target'])
            if target is not None:
                statuses[target] = 'target'
                if execution['radius'] is not None:
                    radii[target] = execution['radius']
        for marker in markers:
            states = [statuses[i] for i in marker['rows']]
            marker['state'] = next(state for state in MARKER_STATE_PRIORITY if state in states)
            # 重合的起终点共用标记。执行期间只取当前航点，避免重新显示已关闭的圈。
            indices = [target] if target in marker['rows'] else marker['rows']
            marker['radius'] = next((radii[i] for i in indices
                                     if points[i].task_radius != 0 and number(radii[i]) and radii[i] > 0), None)
        scene.append(dict(statuses=statuses,
                          id=route.number, name=route.name, color=route_color(route.number),
                          points=coordinates, markers=markers, paths=paths, legs=_route_legs(paths, coordinates)))
    return scene


class MapViewport(QStackedWidget):
    """将图例锚在地图上，仅图例自身占用鼠标事件。"""

    def __init__(self, offline):
        super().__init__(offline.parentWidget())
        self.setObjectName('missionMapViewport')
        self.setMinimumSize(offline.minimumSize())
        self.legend = QFrame(self)
        self.legend.setObjectName('routeLegend')
        layout = QVBoxLayout(self.legend)
        layout.setContentsMargins(8, 5, 8, 5)
        layout.setSpacing(2)
        title = QLabel('航线图例', self.legend)
        title.setObjectName('routeLegendTitle')
        title.setToolTip('起点为圆靶，终点为方块，起终同点为菱形。白色外圈表示选中。')
        layout.addWidget(title)
        self.entries = QListWidget(self.legend)
        self.entries.setObjectName('routeLegendEntries')
        self.entries.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.entries.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.entries.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.entries.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.entries.setIconSize(QSize(23, 13))
        self.entries.setSpacing(0)
        layout.addWidget(self.entries)
        self.legend.setStyleSheet('''
            QFrame#routeLegend { background: rgba(8, 25, 44, 226); border: 1px solid #45627c; border-radius: 5px; }
            QLabel#routeLegendTitle { background: transparent; color: #b4cddd; font-size: 12px; font-weight: 600; }
            QListWidget#routeLegendEntries { background: transparent; border: none; font-size: 13px; color: #d5e6f3; padding: 0; }
            QListWidget#routeLegendEntries::item { min-height: 0px; border: none; margin: 0; padding: 0px 2px; }
        ''')
        self.symbols = SymbolLegend(self)
        self.symbols.place()
        self.metadata = None
        self.currentChanged.connect(lambda _: self._place_legend())

    def set_legend(self, scene, active):
        metadata = [(r['id'], r['name'], r['color'], r['id'] == active) for r in scene]
        if metadata == self.metadata:
            return
        self.metadata = metadata
        scroll = self.entries.verticalScrollBar().value()
        self.entries.clear()
        for number, name, color, current in metadata:
            sample = QPixmap(23, 13)
            sample.fill(Qt.GlobalColor.transparent)
            with QPainter(sample) as painter:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.setPen(stroke(color, 1.8, [6, 5]))
                painter.drawLine(1, 6, 21, 6)

            item = QListWidgetItem(QIcon(sample), f'{number}  {name}', self.entries)
            item.setToolTip(item.text())
            font = item.font()
            font.setBold(current)
            item.setFont(font)
            metrics = self.entries.fontMetrics()
            item.setSizeHint(QSize(30 + metrics.horizontalAdvance(item.text()), max(22, metrics.height() + 5)))
        self._place_legend()
        self.entries.verticalScrollBar().setValue(scroll)

    def _place_legend(self):
        width = min(max(142, self.entries.sizeHintForColumn(0) + 44), max(142, self.width() // 3), 290)
        row_height = max(21, self.entries.sizeHintForRow(0))
        height = min(35 + self.entries.count() * row_height, max(64, self.height() // 2))
        self.legend.setGeometry(self.width() - width - 12, 10, width, height)
        self.legend.raise_()
        self.symbols.place()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place_legend()
