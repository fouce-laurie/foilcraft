"""总览屏的仪表、艇体标注和分段电量条。数值由屏幕控制器传入。"""

from math import isfinite
import re

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFrame, QLabel, QWidget

from hmi.ui.components.console_chrome import ASSETS, gradient
from hmi.ui.components.rpm_gauge import RpmGauge
from hmi.ui.components.vehicle_reference import VehicleReference
from hmi.ui.components.vehicle_callouts import ANGLE_KEYS, CALLOUTS, SELECTION_CALLOUT, layout_callouts, leader


from hmi.ui.theme.color_config import INK, battery_color
from hmi.ui.theme.typography import themed_font

MISSING_LEADER_OPACITY = 0.86
MIN_CALLOUT_SCALE = .82


class TelemetryReadout(QLabel):
    """读数为空或显示占位符时，同步淡化数值框和对应名称。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._caption = None

    def bind_caption(self, caption):
        self._caption = caption
        self._update_opacity()

    def setText(self, value):
        super().setText(value)
        self._update_opacity()

    def clear(self):
        self.setText("")

    _MEASUREMENT = re.compile(r"^([−+-]?\d+(?:\.\d+)?)\s*(°|kn|rad/s|r/min|m|s)$")

    def paintEvent(self, event):
        reading = self._MEASUREMENT.fullmatch(self.text().strip())
        if reading is None:
            super().paintEvent(event)
            return
        QFrame.paintEvent(self, event)
        value, unit = reading.groups()
        rect = QRectF(self.contentsRect()).adjusted(3, 0, -3, 0)
        number = QFont(self.font())
        unit_font = themed_font("number", 12)
        unit_width = QFontMetricsF(unit_font).horizontalAdvance(unit)
        gap = 3 if unit != "°" else 1
        metrics = QFontMetricsF(number)
        while number.pixelSize() > 9 and (metrics.horizontalAdvance(value) + gap + unit_width > rect.width()
                                           or metrics.height() > rect.height()):
            number.setPixelSize(number.pixelSize() - 1)
            metrics = QFontMetricsF(number)
        number_width = metrics.horizontalAdvance(value)
        x = rect.center().x() - (number_width + gap + unit_width) / 2
        baseline = rect.center().y() + (metrics.ascent() - metrics.descent()) / 2
        with QPainter(self) as painter:
            painter.setPen(QColor(INK.data))
            painter.setFont(number)
            painter.drawText(QPointF(x, baseline), value)
            painter.setPen(QColor(INK.unit))
            painter.setFont(unit_font)
            painter.drawText(QPointF(x + number_width + gap, baseline), unit)

    def _update_opacity(self):
        reading = self.text().strip()
        missing = reading in ("", "-")
        for label in (self, self._caption):
            if label is not None and label.property('missingReading') != missing:
                label.setProperty('missingReading', missing)
                label.style().unpolish(label)
                label.style().polish(label)
                label.update()


def text(painter, rect, value, size=12, color="#d9e9f6", bold=False, *, weight=None):
    role = "cn" if any("\u3400" <= ch <= "\u9fff" for ch in str(value)) else "number"
    if role == "number" and bold:
        role = "number_bold"
    if weight is None:
        weight = QFont.Weight.Bold if bold else QFont.Weight.Normal
    font = themed_font(role, min(size, rect.height()), weight)
    while font.pixelSize() > 7:
        if QFontMetricsF(font).horizontalAdvance(str(value)) <= rect.width():
            break
        font.setPixelSize(font.pixelSize() - 1)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(value))


def draw_callout_line(painter, rect, value, ratio, *, reading=False, available=True):
    if reading:
        text(painter, rect, value, 16 * ratio, INK.data if available else '#c9dce9', bold=True)
    else:
        text(painter, rect, value, 14 * ratio, '#e4eff8', weight=QFont.Weight.DemiBold)


class SafetyCalloutLabel(TelemetryReadout):
    """Draw the safety strip in the same coordinate scale and typefaces as the model annotations."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._annotation_scale = 1.0

    def set_annotation_scale(self, scale):
        if scale > 0 and scale != self._annotation_scale:
            self._annotation_scale = scale
            self.update()

    def paintEvent(self, event):
        QFrame.paintEvent(self, event)
        scale = self._annotation_scale
        with QPainter(self) as painter:
            painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
            painter.scale(scale, scale)
            box = painter.worldTransform().inverted()[0].mapRect(QRectF(self.contentsRect()))
            draw_callout_line(painter, box, self.text(), max(1., MIN_CALLOUT_SCALE / scale),
                              reading=self.property('displayRole') == 'value',
                              available=not self.property('missingReading'))


class AttitudeIndicator(QWidget):
    """按参考图绘制的矢量姿态仪，输入单位为度。"""

    # 坐标与 attitude_reference.svg 一致。相邻主刻度相差 10°，间距为 16.5。
    DIAL_SIZE = 240
    VIEWPORT_RADIUS = 74
    PITCH_PIXELS_PER_DEGREE = 1.65
    PITCH_DISPLAY_LIMIT = 25

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pitch = self.roll = None
        self.setMinimumSize(104, 104)
        self._dial = QSvgRenderer(str(ASSETS / "attitude_reference.svg"), self)
        # Qt 可以单独渲染有 ID 的组。使用原始边界可保留各层在同一坐标系中的位置。
        self._layer_bounds = {layer: self._dial.boundsOnElement(layer)
                              for layer in ("bezel", "horizon", "glass")}

    def set_attitude(self, pitch, roll):
        """传入有效遥测角度。缺少任一角度时，表盘回到待接收状态。"""
        if pitch is None or roll is None or not (isfinite(pitch) and isfinite(roll)):
            pitch = roll = None
        self.pitch, self.roll = pitch, roll
        self.update()

    def paintEvent(self, _event):
        side = min(self.width(), self.height())
        dial = QRectF(0, 0, self.DIAL_SIZE, self.DIAL_SIZE)
        center = dial.center()
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.translate((self.width() - side) / 2, (self.height() - side) / 2)
            painter.scale(side / self.DIAL_SIZE, side / self.DIAL_SIZE)
            self._dial.render(painter, "bezel", self._layer_bounds["bezel"])

            if self.pitch is None or self.roll is None:
                # 表盘随侧栏收窄，状态提示仍至少按 10 像素绘制。
                caption_size = max(19, round(13 * self.DIAL_SIZE / side))
                text(painter, dial, "-", caption_size, "#84ecf5", True)
                return

            # 固定圆形视窗内，地平线和俯仰梯一起移动和旋转。
            roll = (self.roll + 180) % 360 - 180
            pitch = max(-self.PITCH_DISPLAY_LIMIT, min(self.pitch, self.PITCH_DISPLAY_LIMIT))
            offset = pitch * self.PITCH_PIXELS_PER_DEGREE
            viewport = QPainterPath()
            viewport.addEllipse(center, self.VIEWPORT_RADIUS, self.VIEWPORT_RADIUS)
            painter.save()
            painter.setClipPath(viewport)
            painter.translate(center)
            painter.rotate(-roll)
            painter.translate(-center)
            self._dial.render(painter, "horizon", self._layer_bounds["horizon"].translated(0, offset))
            painter.restore()
            self._dial.render(painter, "glass", self._layer_bounds["glass"])


class MeterBar(QWidget):
    """百分数显示为分段条，空段保留刻度轮廓。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.level = None
        self.setMinimumHeight(14)
        self.setMaximumHeight(24)

    def set_level(self, value):
        level = min(100, max(0, value)) if type(value) in (int, float) and isfinite(value) else None
        if level != self.level:
            self.level = level
            self.update()

    def paintEvent(self, _event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            rect = QRectF(self.rect()).adjusted(1, 2, -1, -2)
            painter.setPen(QColor("#325a81"))
            painter.setBrush(QColor("#080f1a"))
            painter.drawRoundedRect(rect, 3, 3)
            cells = 12
            step = (rect.width() - 7) / cells
            charge = (self.level or 0) * cells / 100
            color = QColor(battery_color(self.level))
            for index in range(cells):
                cell = QRectF(rect.x() + 4 + index * step, rect.y() + 2, max(0, step - 1.5), rect.height() - 4)
                painter.fillRect(cell, QColor('#12334c'))
                fraction = max(0., min(1., charge - index))
                if fraction:
                    cell.setWidth(cell.width() * fraction)
                    painter.fillRect(cell, gradient(cell.top(), cell.bottom(),
                                                   (0, color.lighter(115)), (.24, color), (1, color.darker(111))))


class VehicleDiagram(QWidget):
    """显示参考图里的艇体，工程数值与引线由 QPainter 单独更新。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.reference = VehicleReference()
        self.diagram = QSvgRenderer(str(ASSETS / "vehicle_diagram.svg"), self)
        self.values = ()
        self.model_overlay = False
        self.page_scale = 1.0
        self.selected_node = ""
        self.angle_readings = {}
        self.wire_readings = {}
        self.hidden_callouts = frozenset()
        self.projected = {}
        self.setMinimumHeight(270)

    def set_readings(self, readings):
        """按原有标注顺序替换整组遥测。中间缺失的字段传 None。"""
        self.values = () if readings is None else tuple(readings)
        self.update()

    def set_angle_reading(self, part, value):
        if part in ANGLE_KEYS and isfinite(value):
            number = f"{value:.2f}".rstrip("0").rstrip(".")
            self.angle_readings[part] = ("0" if number == "-0" else number) + "°"
            self.update()

    def set_wire_readings(self, readings):
        if self.wire_readings != readings:
            self.wire_readings = dict(readings)
            self.update()

    def set_hidden_callouts(self, keys):
        self.hidden_callouts = frozenset(keys)
        self.update()

    def set_projected_anchors(self, projected):
        self.projected = {key: QPointF(x, y) for key, (x, y) in projected.items()}
        self.update()

    def set_selected_node(self, node):
        self.selected_node = node
        self.update()

    annotation_scale_changed = Signal(float)

    def annotation_scale(self):
        return min(self.width() / 840, self.height() / 500)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.annotation_scale_changed.emit(self.annotation_scale() / self.page_scale)

    def paintEvent(self, _event):
        scale = self.annotation_scale()
        if scale <= 0:
            return
        viewport = QRectF(0, 0, self.width() / scale, self.height() / scale)
        ratio = max(1, MIN_CALLOUT_SCALE * self.page_scale / scale)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.scale(scale, scale)
            if self.model_overlay:
                anchors = {key: QPointF(point.x() * viewport.width(), point.y() * viewport.height())
                           for key, point in self.projected.items()}
                if self.selected_node == 'starboard_aux_foil' and self.selected_node in anchors:
                    anchors['auxiliary'] = anchors[self.selected_node]
            else:
                # 二维备用图与自身锚点使用同一个变换，给外围读数留出空间。
                painter.save()
                painter.translate(viewport.center())
                painter.scale(.76, .76)
                painter.translate(-420, -250)
                bitmap = self.reference.paint(painter)
                if not bitmap:
                    self.diagram.render(painter, QRectF(18, 52, 804, 422))
                painter.restore()
                anchors = {}
                for tag in CALLOUTS:
                    point = self.reference.anchor(tag) if bitmap else QPointF(*tag.svg)
                    anchors[tag.key] = viewport.center() + (point - QPointF(420, 250)) * .76

            readings = dict(zip((tag.key for tag in CALLOUTS), self.values))
            readings.update(self.angle_readings)
            readings.update(self.wire_readings)
            entries = []
            selected = SELECTION_CALLOUT.get(self.selected_node)
            # Draw the selected trace last, above any crossing leaders.
            positions = sorted(layout_callouts(viewport, ratio, anchors), key=lambda entry: entry[0].key == selected)
            for tag, panel, edge in positions:
                if tag.key in self.hidden_callouts:
                    continue
                value = readings.get(tag.key)
                reading = "" if value is None else str(value).strip()
                available = reading not in ("", "-") and (not isinstance(value, float) or isfinite(value))
                if not available:
                    reading = "-"
                entries.append((tag, panel, reading, available))
                point = anchors.get(tag.key)
                if point is None or not viewport.contains(point) or panel.contains(point):
                    continue
                start, elbow, tip = leader(panel, edge, point)
                active = tag.key == selected
                opacity = 1.0 if available or active else MISSING_LEADER_OPACITY
                painter.setOpacity(opacity * (.48 if selected and not active else 1))
                stroke = '#54dfff' if active else '#478ba9' if available else '#366b8b'
                painter.setPen(QPen(QColor(stroke), 2 if active else 1))
                painter.drawLine(start, elbow)
                painter.drawLine(elbow, tip)
                if active:
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(tip, 5, 5)
                painter.setBrush(QColor('#c1f5ff' if active else "#aad7e8" if available else "#3b7a98"))
                painter.drawEllipse(tip, 2.25, 2.25)

            for tag, panel, reading, available in entries:
                painter.setOpacity(1)
                active = tag.key == selected
                area = QPainterPath()
                radius = 8 * ratio
                area.addRoundedRect(panel, radius, radius)
                painter.fillPath(area, gradient(panel.top(), panel.bottom(),
                    (0, '#e003253b'), (.30, '#db01192b'), (1, '#e0001020')))
                rim = gradient(panel.top(), panel.bottom(), (0, '#47ccea' if active else '#2386a6'),
                               (.25, '#236481'), (1, '#10415f'))
                painter.setPen(QPen(rim, 1.6 if active else .9))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawPath(area)
                padding = 3 * ratio
                midline = panel.height() / 2
                draw_callout_line(painter, panel.adjusted(padding, padding, -padding, -midline), tag.caption, ratio)
                draw_callout_line(painter, panel.adjusted(padding, midline, -padding, -padding), reading, ratio,
                                  reading=True, available=available)
