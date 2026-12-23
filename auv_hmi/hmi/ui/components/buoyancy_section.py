"""第一屏浮力缸的固定侧剖面。缸体内只绘制结构和水区。"""

from math import ceil

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from hmi.application.buoyancy_feedback import CHAMBER_NAMES
from hmi.ui.components.console_chrome import ConsolePanel, gradient
from hmi.ui.theme.typography import themed_font


class BuoyancyPanel(ConsolePanel):
    def bind_state(self, state):
        self.sections = {key: self.findChild(BuoyancySection, f"{key}Buoyancy") for key in CHAMBER_NAMES}
        for key, section in self.sections.items():
            section.title = CHAMBER_NAMES[key]
            section.set_reading(state.buoyancy.get(key), state.buoyancy_status[key])
        self._update_sources()
        state.buoyancy_changed.connect(self.set_chamber_reading)

    def set_chamber_reading(self, chamber, reading, status):
        self.sections[chamber].set_reading(reading, status)
        self._update_sources()

    def _update_sources(self):
        sources = [section.reading.sample.source for section in self.sections.values() if section.reading is not None]
        shared_simulation = len(sources) == len(self.sections) and all(source == "模拟" for source in sources)
        self.source_badge = "模拟遥测" if shared_simulation else ""
        for section in self.sections.values():
            section.show_source = not shared_simulation
        # Reserve a common status line only while a chamber has something to report.
        reserve_status = any(section.visible_status for section in self.sections.values())
        for section in self.sections.values():
            if section.reserve_status != reserve_status:
                section.reserve_status = reserve_status
                section.updateGeometry()
            section.update()
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        badge = getattr(self, "source_badge", "")
        if badge:
            with QPainter(self) as painter:
                painter.setFont(themed_font("cn", 11))
                painter.setPen(QColor("#91b5cd"))
                painter.drawText(QRectF(0, 0, self.width() - 12, max(30, self.fontMetrics().height() + 9)),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, badge)


class BuoyancySection(QWidget):
    BODY_WIDTH = 382
    BODY_HEIGHT = 104
    SIDE_INSET = 3
    BODY_TOP = 30
    STATUS_HEIGHT = 16

    def __init__(self, parent=None):
        super().__init__(parent)
        self.title = ""
        self.reading = None
        self.wire_raw = None
        self.status = "待接收"
        self.show_source = True
        self.reserve_status = False
        policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumHeight(80)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def sizeHint(self):
        return QSize(230, self.heightForWidth(230))

    def heightForWidth(self, width):
        body_height = max(0, width - 2 * self.SIDE_INSET) * self.BODY_HEIGHT / self.BODY_WIDTH
        return self.BODY_TOP + ceil(body_height) + self.bottom_inset

    @property
    def bottom_inset(self):
        return self.STATUS_HEIGHT + 2 if self.reserve_status else 3

    def set_reading(self, reading, status):
        self.reading, self.status = reading, status
        self.wire_raw = None
        self.setAccessibleName(f"{self.title} 水腔体积 {self.volume_text} mL {self.status_text}")
        self.update()

    def set_wire_raw(self, raw):
        if self.wire_raw != raw:
            self.wire_raw = raw
            if raw is not None:
                self.reading = None
                self.setAccessibleName(f'{self.title} 水腔原码 {self.volume_text}，待定标')
            self.update()

    @property
    def volume_text(self):
        if self.wire_raw is not None:
            return str(self.wire_raw)
        if self.reading is None:
            return "-"
        volume = self.reading.sample.volume_ml
        return format(volume, ".12g") if volume != 0 else "0"

    @property
    def status_text(self):
        if self.wire_raw is not None:
            return '已接收 · 待定标'
        source = self.reading.sample.source if self.reading is not None else None
        if self.status == "有效":
            return "模拟遥测" if source == "模拟" else ""
        if source == "模拟":
            return f"模拟 · {self.status}"
        return self.status

    @property
    def visible_status(self):
        if self.status == "待接收" or (self.status == "有效" and not self.show_source):
            return ""
        return self.status_text

    def _shared_row_height(self):
        panel = self.parentWidget()
        if isinstance(panel, BuoyancyPanel) and hasattr(panel, "sections"):
            return min(section.height() for section in panel.sections.values())
        return self.height()

    def cylinder_rect(self):
        width = self.width()
        available = self._shared_row_height() - self.BODY_TOP - self.bottom_inset
        scale = max(0.0, min((width - 2 * self.SIDE_INSET) / self.BODY_WIDTH,
                             available / self.BODY_HEIGHT))
        body_width = self.BODY_WIDTH * scale
        return QRectF((width - body_width) / 2, self.BODY_TOP, body_width, self.BODY_HEIGHT * scale)

    def paintEvent(self, _event):
        width, height = self.width(), self.height()
        with QPainter(self) as painter:
            painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
            self._draw_heading(painter, width)
            status = self.visible_status
            if status:
                painter.setFont(themed_font("cn", 11))
                painter.setPen(QColor("#8eafc5" if self.status == "有效" else "#e3bc81"))
                painter.drawText(QRectF(3, height - self.STATUS_HEIGHT, width - 6, self.STATUS_HEIGHT),
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, status)
            rect = self.cylinder_rect()
            if rect.isEmpty():
                return
            painter.translate(rect.topLeft())
            painter.scale(rect.width() / self.BODY_WIDTH, rect.height() / self.BODY_HEIGHT)
            if self.reading is not None and self.reading.water_from_right:
                painter.translate(self.BODY_WIDTH, 0)
                painter.scale(-1, 1)
            draw_cylinder(painter, self.reading.position if self.reading is not None else None)

    def _draw_heading(self, painter, width):
        align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        compact = width < 232
        heading_height = self.BODY_TOP - 5
        painter.setFont(themed_font("cn", 15 if compact else 17, QFont.Weight.Medium))
        painter.setPen(QColor("#e2eef9"))
        painter.drawText(QRectF(3, 0, width - 6, heading_height), align, self.title)

        unit = themed_font("number", 12)
        caption = themed_font("cn", 11 if compact else 12)
        volume = self.volume_text
        unit_text = '原码' if self.wire_raw is not None else 'mL'
        if volume == '-':
            unit_text = ''
        unit_width = QFontMetricsF(unit).horizontalAdvance(unit_text)
        caption_width = QFontMetricsF(caption).horizontalAdvance("水腔体积")
        right = width - 4 - unit_width
        value_font = themed_font("number_bold", 20 if compact else 24)
        available = right - caption_width - (62 if compact else 70)
        value_width = QFontMetricsF(value_font).horizontalAdvance(volume)
        if value_width > available:
            value_font.setPixelSize(max(10, int(value_font.pixelSize() * max(available, 0) / value_width)))
            value_width = QFontMetricsF(value_font).horizontalAdvance(volume)
        for text, font, color, x, size in (
            (unit_text, unit, "#b6ccdf", right, unit_width),
            (volume, value_font, "#76deff" if self.reading is not None else "#92b3cc",
             right - 5 - value_width, value_width),
            ("水腔体积", caption, "#9fb6cd", right - 12 - value_width - caption_width, caption_width),
        ):
            painter.setFont(font)
            painter.setPen(QColor(color))
            painter.drawText(QRectF(x, 0, size + 1, heading_height), align, text)
        painter.setPen(QColor("#633b688b"))
        painter.drawLine(QPointF(3, heading_height + 1), QPointF(width - 3, heading_height + 1))


def draw_cylinder(painter, position):
    """以样图的比例绘制。position 为从进水端起的有效轴向比例。"""
    def shape(rect, radius, fill, outline=None):
        painter.setBrush(QColor(fill) if isinstance(fill, str) else fill)
        painter.setPen(QPen(QColor(outline), 1) if outline else Qt.PenStyle.NoPen)
        painter.drawRoundedRect(rect, radius, radius)

    def line(x1, y1, x2, y2, color):
        painter.setPen(QColor(color))
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    shape(QRectF(1, 4, 380, 99), 16, "#991a2942")
    shape(QRectF(1, 1, 380, 98), 15,
          gradient(1, 99, (0, "#b4c9dd"), (.12, "#758da5"), (.40, "#334b64"),
                   (.70, "#26364d"), (1, "#607b96")), "#90a9c4")
    chamber = QRectF(19, 14, 344, 72)
    shape(chamber, 5, gradient(14, 86, (0, "#314f6b"), (.24, "#132a40"),
                               (.72, "#16283b"), (1, "#34495f")), "#738da8")
    if position is not None:
        piston_width = 15
        piston = chamber.left() + position * (chamber.width() - piston_width)
        painter.save()
        clip = QPainterPath()
        clip.addRoundedRect(chamber.adjusted(.5, .5, -.5, -.5), 4, 4)
        painter.setClipPath(clip)
        if position > 0:
            painter.fillRect(QRectF(chamber.left(), 14, piston - chamber.left(), 72),
                             gradient(14, 86, (0, "#c244b9ed"), (.38, "#b02091c8"),
                                      (.76, "#b311679d"), (1, "#b3208eb7")))
            if piston > chamber.left() + 2:
                line(chamber.left() + 2, 24, piston, 24, "#695dcaf5")
                line(chamber.left() + 2, 75, piston, 75, "#5039c3f2")
        rod_start = piston + piston_width - 1
        shape(QRectF(rod_start, 45, 382 - rod_start, 10), 3,
              gradient(45, 55, (0, "#aabacc"), (.33, "#738ba6"), (1, "#40546d")), "#879eb4")
        metallic = QLinearGradient(piston, 0, piston + piston_width, 0)
        metallic.setStops([(0, QColor("#bc9b69")), (.41, QColor("#f4dbab")), (1, QColor("#a97947"))])
        shape(QRectF(piston, 16, piston_width, 68), 2, metallic, "#ffdfae")
        line(piston + 11, 19, piston + 11, 81, "#a1764d")
        painter.restore()

    for x in (3, 363):
        shape(QRectF(x, 7, 16, 86), 6, gradient(7, 93, (0, "#8aa1b8"), (.48, "#4b657e"),
                                               (1, "#344b65")), "#6f8ba6")
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#25364b"))
        for y in (22, 78):
            painter.drawEllipse(QPointF(x + 8, y), 2, 2)
    line(24, 8, 358, 8, "#a29eb9d5")
    line(24, 92, 358, 92, "#294261")
