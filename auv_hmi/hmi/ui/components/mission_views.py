"""任务屏的离线航点画布和摄像头空态。"""

import json
from math import ceil, cos, hypot, log2, log10, radians

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFontMetricsF, QPainter, QPainterPath, QPen, QPolygonF, QTransform
from PySide6.QtPositioning import QGeoCoordinate
from PySide6.QtWidgets import QApplication, QWidget

from hmi.application.mission_telemetry import wgs_position
from hmi.ui.components.mission_symbols import AMBER, TRACK, bow, mark, stroke
from hmi.ui.components.console_chrome import ASSETS, gradient
from hmi.ui.components.instruments import text
from hmi.ui.components.mission_map_viewport import EXPANDED_SCALE, HOME_CENTER, HOME_LONGITUDE_SPAN, LEG_FONT_STOPS
from hmi.ui.theme.typography import themed_font


# 与航段距离使用同一个地球模型。离线投影的横向比例还取决于航点纬度。
METERS_PER_LATITUDE_DEGREE = QGeoCoordinate(0, 0).distanceTo(QGeoCoordinate(1, 0))
TARGET_LINE = '#82eda0'
LOS_ARROW = '#ffcf60'
GUIDE_GLYPHS = {'target': '◆', 'inside': '◎', 'reached': '✓', 'waiting': 'Ⅱ', 'inactive': '–', 'fault': '!'}


class RouteMap(QWidget):
    """离线示意画布，坐标为 WGS84。"""

    waypoint_clicked = Signal(str, int)
    coordinates_picked = Signal(float, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(460, 245)
        self.routes = []
        self.active = None
        self.center = HOME_CENTER
        self.land = QPainterPath()
        data = json.loads((ASSETS / 'maps' / 'jiaodong-land.json').read_text(encoding='utf-8'))
        for ring in data['rings']:
            self.land.addPolygon(QPolygonF([QPointF(lon, lat) for lon, lat in ring]))
            self.land.closeSubpath()
        self.fit_route = False
        self.layout_scale = 1.0
        self._press = None
        self._dragging = False
        self.selected = -1
        self.position = None
        self.nav = {"segments": [], "position": None, "heading": None}
        self.target_lines = []
        self.zoom = 1.0
        self.show_contours = False
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def set_routes(self, scene, active, selected):
        self.routes = scene
        self.active = active
        self.selected = selected
        self.update()

    def set_position(self, longitude, latitude):
        self.position = longitude, latitude
        self.update()

    def _route_points(self, route):
        return [self.map_point(*wgs_position(*point)) for point in route['points']]

    def set_expanded(self, expanded):
        self.layout_scale = EXPANDED_SCALE if expanded else 1.0
        if self.fit_route:
            self.scale_view(0)
        self.update()

    def scale_view(self, factor):
        area = self.plot_area()
        max_zoom = 256 * 2**20 / 360 * HOME_LONGITUDE_SPAN / area.width()
        if factor:
            self.zoom = min(max_zoom, max(0.4, self.zoom * factor))
        else:
            self.zoom = 1.0
            self.center = HOME_CENTER
            points = [p for line in self.target_lines for p in line]
            if self.fit_route:
                points.extend(wgs_position(*p) for route in self.routes if route['id'] == self.active for p in route['points'])
                if not self.position:
                    points.append((0., 0.))
            aim = self.nav.get('guidance', {}).get('aim')
            if aim:
                points.append(aim)
            if points:
                if self.position:
                    points.append(self.position)
                east, north = zip(*points)
                self.center = ((min(east) + max(east)) / 2, (min(north) + max(north)) / 2)
                vertical = (max(north) - min(north)) / cos(radians(self.center[1] if self.fit_route else HOME_CENTER[1])) * area.width() / area.height()
                span = max(max(east) - min(east), vertical, 1e-6)
                self.zoom = min(max_zoom, max(0.4, 0.70 * HOME_LONGITUDE_SPAN / (self.layout_scale * span)))
        self.update()

    def set_contours(self, checked):
        self.show_contours = checked
        self.update()

    def plot_area(self):
        # 两侧为坐标刻度留边，最右端经度标签也可以完整显示。
        return QRectF(self.rect()).adjusted(52, 11, -34, -27)

    def _projection(self):
        # 胶东近海的局部等距圆柱投影。使用一个随宽度变化的比例尺，视口变高不会拉伸岸线。
        x_scale = self.plot_area().width() * self.zoom * self.layout_scale / HOME_LONGITUDE_SPAN
        return x_scale, x_scale / cos(radians(self.center[1] if self.fit_route else HOME_CENTER[1]))

    def map_point(self, longitude, latitude):
        x_scale, y_scale = self._projection()
        return self.plot_area().center() + QPointF((longitude - self.center[0]) * x_scale,
                                                   (self.center[1] - latitude) * y_scale)

    def coordinates_at(self, position):
        delta = position - self.plot_area().center()
        x_scale, y_scale = self._projection()
        return self.center[0] + delta.x() / x_scale, self.center[1] - delta.y() / y_scale

    def _waypoint_at(self, position):
        if self.plot_area().contains(position):
            for route in reversed(self._drawing_order()):
                for i, point, _, _ in reversed(self._markers(route)):
                    if point is not None and (point - position).manhattanLength() <= 13 * self.layout_scale:
                        return route['id'], i
        return None

    def _hover_cursor(self, hit):
        shape = Qt.CursorShape.PointingHandCursor if hit is not None else Qt.CursorShape.CrossCursor
        if self.cursor().shape() != shape:
            self.setCursor(shape)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.plot_area().contains(event.position()):
            self._press = event.position()
            self._initial_center = self.center
            self._dragging = False
            event.accept()

    def mouseMoveEvent(self, event):
        if self._press is None:
            self._hover_cursor(self._waypoint_at(event.position()))
            return
        delta = event.position() - self._press
        if not self._dragging and delta.manhattanLength() < QApplication.startDragDistance():
            return
        self._dragging = True
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        x_scale, y_scale = self._projection()
        self.center = (max(-180., min(180., self._initial_center[0] - delta.x() / x_scale)),
                       max(-85., min(85., self._initial_center[1] + delta.y() / y_scale)))
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton or self._press is None:
            return
        self._press = None
        position = event.position()
        hit = self._waypoint_at(position)
        self._hover_cursor(hit)
        if self._dragging or not self.plot_area().contains(position):
            return
        if hit is not None:
            self.waypoint_clicked.emit(*hit)
            return
        lon, lat = self.coordinates_at(position)
        if -180 <= lon <= 180 and -90 <= lat <= 90:
            self.coordinates_picked.emit(lon, lat)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta:
            self.scale_view(1.25 if delta > 0 else 0.8)
            event.accept()

    def _drawing_order(self):
        return sorted(self.routes, key=lambda r: r['id'] == self.active)

    def _markers(self, route, points=None):
        points = self._route_points(route) if points is None else points
        markers = []
        for marker in route['markers']:
            chosen = route['id'] == self.active and self.selected in marker['rows']
            index = self.selected if chosen else marker['rows'][0]
            markers.append((index, points[index], marker['role'], chosen))
        return sorted(markers, key=lambda marker: marker[3])

    def set_navigation(self, navigation, target_lines=()):
        self.nav = navigation
        self.position = navigation['position']
        self.target_lines = target_lines
        guide = navigation.get('guidance', {})
        self.setToolTip('\n'.join(filter(None, (guide.get('tip'), guide.get('notice')))))
        self.update()

    def _paint_guidance(self, painter):
        guide = self.nav.get('guidance', {})
        scale = self.layout_scale
        painter.save()
        painter.setFont(themed_font('cn', 12 * scale))
        for marker in guide.get('markers', ()):
            point = self.map_point(*marker['point'])
            painter.setPen(stroke('#133b2d', 1))
            painter.setBrush(QColor(TARGET_LINE))
            painter.drawEllipse(point, 3 * scale, 3 * scale)
            painter.setPen(QColor(TARGET_LINE))
            painter.drawText(point + QPointF(5, -4) * scale, f'{GUIDE_GLYPHS[marker["state"]]} WP{marker["id"]}')
        if self.position and guide.get('aim'):
            start, end = self.map_point(*self.position), self.map_point(*guide['aim'])
            delta = end - start
            length = hypot(delta.x(), delta.y())
            if length > 0:
                direction = delta / length
                size = min(10 * scale, length)
                base = end - direction * size
                wing = QPointF(-direction.y(), direction.x()) * (size * .42)
                painter.setPen(stroke(LOS_ARROW, 2 * scale))
                painter.setBrush(QColor(LOS_ARROW))
                painter.drawLine(start, end)
                painter.drawPolygon(QPolygonF([end, base + wing, base - wing]))
                painter.drawText(end + QPointF(6, -4) * scale, guide['mode'])
        painter.restore()

    def _paint_radius(self, painter, point, meters):
        if meters is None or meters <= 0:
            return
        latitude = self.coordinates_at(point)[1]
        xscale, yscale = self._projection()
        lat_span = meters / METERS_PER_LATITUDE_DEGREE
        lon_span = lat_span / max(.001, cos(radians(latitude)))
        scale = self.layout_scale
        painter.save()
        painter.setPen(stroke(AMBER, 1.6 * scale, [5 * scale, 4 * scale]))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(point, lon_span * xscale, lat_span * yscale)
        painter.restore()

    def _paint_leg_labels(self, painter, legs):
        if not legs:
            return
        scale = self.layout_scale
        area = self.plot_area()
        # 当前视野换算为与在线底图相同的缩放级别，水下布局倍率单独叠加。
        level = log2(area.width() * self.zoom * 360 / (256 * HOME_LONGITUDE_SPAN))
        (low_zoom, small), (high_zoom, large) = LEG_FONT_STOPS
        fraction = max(0., min(1., (level - low_zoom) / (high_zoom - low_zoom)))
        size = (small + (large - small) * fraction) * scale
        painter.save()
        painter.setFont(themed_font('number', size))
        painter.setPen(QColor('#e4f0f8'))
        metrics = QFontMetricsF(painter.font())
        baseline = (metrics.ascent() - metrics.descent()) / 2
        for middle, label in legs:
            if area.contains(middle):
                origin = middle + QPointF(-metrics.horizontalAdvance(label) / 2, baseline)
                painter.drawText(origin, label)
        painter.restore()

    def _paint_routes(self, painter):
        scale = self.layout_scale
        markers = []
        legs = []
        for route in self._drawing_order():
            points = self._route_points(route)
            color = route['color']
            painter.setPen(stroke(color, 1.6*scale, [6*scale, 5*scale]))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for path in route['paths']:
                painter.drawPolyline(QPolygonF([points[i] for i in path]))
            for leg in route['legs']:
                middle = (points[leg['start']] + points[leg['end']]) * .5
                legs.append((middle, leg['label']))
            for marker in route['markers']:
                rows = marker['rows']
                chosen = route['id'] == self.active and self.selected in rows
                point = points[rows[0]]
                markers.append((chosen, point, marker['role'], marker['state'], color))
                self._paint_radius(painter, point, marker['radius'])
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(stroke(TARGET_LINE, 2.5 * scale, [10 * scale, 6 * scale]))
        for line in self.target_lines:
            painter.drawPolyline(QPolygonF([self.map_point(*point) for point in line]))
        painter.setPen(stroke(TRACK, 2.6 * scale))
        for line in self.nav['segments']:
            if len(line)>1:
                painter.drawPolyline(QPolygonF([self.map_point(*fix) for fix in line]))
        self._paint_leg_labels(painter, legs)
        for chosen, point, role, status, color in sorted(markers,key=lambda m:(m[3]=='target',m[0])):
            painter.save();painter.translate(point);painter.scale(scale,scale)
            mark(painter, role, status, color, chosen)
            painter.restore()
        self._paint_guidance(painter)
        if self.position:
            painter.save();painter.translate(self.map_point(*self.position));painter.scale(scale,scale)
            if self.nav['heading'] is not None:bow(painter,self.nav['heading'])
            else:
                painter.setPen(stroke(TRACK,2));painter.drawEllipse(QPointF(),3,3)
            painter.restore()

    def paintEvent(self, _event):
        area = self.plot_area()
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(self.rect(), QColor("#b009172a"))
            painter.fillRect(area, gradient(area.top(), area.bottom(), (0, "#12334d"), (1, "#091d35")))
            painter.save()
            painter.setClipRect(area)
            x_scale, y_scale = self._projection()
            transform = QTransform()
            transform.translate(area.center().x(), area.center().y())
            transform.scale(x_scale, -y_scale)
            transform.translate(-self.center[0], -self.center[1])
            land = transform.map(self.land)
            painter.setBrush(gradient(area.top(), area.bottom(), (0, "#2d5072"), (1, "#1c3248")))
            painter.setPen(QPen(QColor("#5fa2c1"), 1))
            painter.drawPath(land)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for index in range(1, 8):
                x = area.left() + area.width() * index / 8
                painter.setPen(QColor(126, 175, 169, 48))
                painter.drawLine(QPointF(x, area.top()), QPointF(x, area.bottom()))
            for index in range(1, 5):
                y = area.top() + area.height() * index / 5
                painter.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
            if self.show_contours:
                for index in range(3):
                    line = QPainterPath(self.map_point(120.29 + index * 0.015, 36.01))
                    line.cubicTo(self.map_point(120.31, 36.075 + index * 0.007),
                                 self.map_point(120.38 + index * 0.006, 36.08),
                                 self.map_point(120.435, 36.11))
                    painter.setPen(QPen(QColor("#5fa5ad"), 1, Qt.PenStyle.DashLine))
                    painter.drawPath(line)
            self._paint_routes(painter)
            painter.restore()
            painter.setPen(QColor("#37728d"))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(area)
            # Fitting a short received path can put several grid ticks within 0.01 degrees.
            lon_digits = min(6, max(2, ceil(log10(4 * x_scale / area.width()))))
            lat_digits = min(6, max(2, ceil(log10(4 * y_scale / area.height()))))
            for index in range(5):
                ratio = index / 4
                x = area.left() + ratio * area.width()
                longitude, _ = self.coordinates_at(QPointF(x, area.center().y()))
                text(painter, QRectF(x - 32, area.bottom() + 3, 64, 19), f"{longitude:.{lon_digits}f}°E", 11)
            for index in range(5):
                ratio = index / 4
                y = area.top() + area.height() * ratio
                _, latitude = self.coordinates_at(QPointF(area.center().x(), y))
                text(painter, QRectF(0, y - 8, 48, 16), f"{latitude:.{lat_digits}f}°N", 11)


class CameraViewport(QWidget):
    """摄像头区域预留图传显示位置。启动时显示明确的未连接空态。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(170)

    def paintEvent(self, _event):
        rect = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(rect, gradient(rect.top(), rect.bottom(), (0, "#ad102845"), (0.45, "#aa0a1b30"), (1, "#bb071323")))
            painter.setPen(QPen(QColor("#31587f"), 1))
            for dx in (-1, 1):
                for dy in (-1, 1):
                    x = rect.center().x() + dx * (rect.width() / 2 - 12)
                    y = rect.center().y() + dy * (rect.height() / 2 - 12)
                    painter.drawLine(QPointF(x, y), QPointF(x - dx * 22, y))
                    painter.drawLine(QPointF(x, y), QPointF(x, y - dy * 22))
            text(painter, QRectF(rect.left(), rect.center().y() - 17, rect.width(), 34), "摄像头未连接", 20, "#b7d5ee", True)
