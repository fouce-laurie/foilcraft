"""First-screen propulsor tachometer, drawn in dial coordinates around the shaft."""

from math import ceil, cos, isfinite, radians, sin

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor, QFontMetricsF, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
    QPolygonF, QRadialGradient,
)
from PySide6.QtWidgets import QSizePolicy, QWidget

from hmi.application.propulsion import MAX_RPM
from hmi.ui.theme.typography import themed_font


START = 140.0  # Screen coordinates: from lower left, clockwise through 12 o'clock.
SWEEP = 260.0
SEGMENTS = 36
PITCH = SWEEP / SEGMENTS


def polar(angle, radius):
    angle = radians(angle)
    return QPointF(cos(angle) * radius, sin(angle) * radius)


def circle(radius):
    return QRectF(-radius, -radius, 2 * radius, 2 * radius)


def band_tile(start, end):
    return QPolygonF([polar(start, 83), polar(start, 90), polar(end, 90), polar(end, 83)])


TILES = tuple(band_tile(START + i * PITCH, START + (i + 1) * PITCH - 1.5) for i in range(SEGMENTS))


def stroke_arc(painter, radius, start, sweep, color, width):
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.PenCapStyle.FlatCap)
    painter.setPen(pen)
    painter.drawArc(circle(radius), round(-16 * start), round(-16 * sweep))


class RpmGauge(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(100, 84)
        policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.rpm = None
        self._face = QPixmap()
        self._face_key = None

    def sizeHint(self):
        return QSize(130, self.heightForWidth(130))

    def heightForWidth(self, width):
        return max(self.minimumHeight(), ceil(width * 177 / 196))

    def set_rpm(self, rpm):
        reading = rpm if rpm is not None and isfinite(rpm) else None
        if reading != self.rpm:
            self.rpm = reading
            self.update()

    def _position_painter(self, painter, scale):
        # Keep the dial close to its external readout even in a tall grid row.
        slack = max(0.0, self.height() - 177 * scale)
        bottom = min(8.0, slack * 0.25)
        painter.translate(self.width() / 2, self.height() - bottom - 77 * scale)
        painter.scale(scale, scale)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)

    def _draw_face(self, painter, scale):
        shell = QPainterPath(polar(START, 95))
        shell.arcTo(circle(95), -START, -SWEEP)
        shell.lineTo(38, 72)
        shell.lineTo(-38, 72)
        shell.closeSubpath()
        face = QRadialGradient(QPointF(-22, -35), 136)
        face.setColorAt(0, QColor('#1b3c4d'))
        face.setColorAt(.55, QColor('#10283b'))
        face.setColorAt(1, QColor('#081324'))
        painter.setBrush(face)
        painter.setPen(QPen(QColor('#365773'), 1.2))
        painter.drawPath(shell)

        stroke_arc(painter, 95, 186, 46, '#6693a9', 1.25)
        stroke_arc(painter, 95, 289, 29, '#547e96', 1.25)
        stroke_arc(painter, 80, START, SWEEP, '#345369', 1)
        for start in (159, 269):
            stroke_arc(painter, 28, start, 72, '#2b4a60', .9)
        painter.setPen(QPen(QColor('#31576b'), 1.05))
        for x in (-1, 1):
            painter.drawPolyline(QPolygonF([QPointF(x * 31, 64), QPointF(x * 12, 64), QPointF(x * 8, 60)]))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#26455a'))
        for tile in TILES:
            painter.drawPolygon(tile)

        # Keep full-size DIN numerals even when a narrow column only has room for three.
        compact = scale < .58
        font = themed_font('number', min(23, max(13.5, 10.5 / scale)))
        painter.setFont(font)
        metrics = QFontMetricsF(font)
        for index in range(SEGMENTS + 1):
            angle = START + index * PITCH
            major = index % 6 == 0
            painter.setPen(QPen(QColor('#b3cddb' if major else '#59788d'), 1.6 if major else 1))
            painter.drawLine(polar(angle, 69.5 if major else 74.5), polar(angle, 78))
            if major and (not compact or index % 18 == 0):
                label = str(index * MAX_RPM // SEGMENTS)
                pos = polar(angle, 55)
                painter.setPen(QColor('#d7e7f0'))
                painter.drawText(QPointF(pos.x() - metrics.horizontalAdvance(label) / 2,
                                         pos.y() + (metrics.ascent() - metrics.descent()) / 2), label)

        # A small stationary three-blade boss identifies the propulsor at any speed.
        painter.setPen(QPen(QColor('#52768b'), 1.2))
        painter.setBrush(QColor('#0a1926'))
        painter.drawEllipse(circle(15))
        blade = QPainterPath(QPointF(2, -2))
        blade.cubicTo(6, -4, 7, -8, 4, -11)
        blade.cubicTo(-1, -11, -4, -8, -5, -5)
        blade.quadTo(-1, -6, 0, -2)
        blade.closeSubpath()
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#87aebb'))
        for _ in range(3):
            painter.drawPath(blade)
            painter.rotate(120)
        painter.setBrush(QColor('#c9e3e9'))
        painter.drawEllipse(circle(2.3))
        painter.restore()

    def _draw_reading(self, painter, fraction):
        travel = SWEEP * fraction
        if travel > 0:
            stroke_arc(painter, 80, START, travel, '#3bafd2', 1.4)
        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(ceil(SEGMENTS * fraction)):
            extent = min(PITCH - 1.5, travel - i * PITCH)
            if extent <= 0:
                break
            t = min(1.0, (i + .5) / (SEGMENTS * fraction))
            painter.setBrush(QColor.fromRgbF(.06 + .14 * t, .45 + .39 * t, .76 + .14 * t))
            start = START + i * PITCH
            painter.drawPolygon(TILES[i] if extent == PITCH - 1.5 else band_tile(start, start + extent))

        heading = START + travel
        painter.rotate(heading)
        # Split at the scale labels. Both the blade and the luminous index point to the same angle.
        pointer = QPainterPath(QPointF(14.5, -3.6))
        pointer.lineTo(47.5, 0)
        pointer.lineTo(14.5, 3.6)
        pointer.closeSubpath()
        metal = QLinearGradient(0, -3.6, 0, 3.6)
        metal.setColorAt(0, QColor('#e0fdff'))
        metal.setColorAt(.48, QColor('#b9f3fb'))
        metal.setColorAt(.52, QColor('#4bb4d6'))
        metal.setColorAt(1, QColor('#287791'))
        painter.fillPath(pointer, metal)
        index = QPolygonF([QPointF(72.5, 0), QPointF(82, -2.2), QPointF(91.5, -1.5),
                           QPointF(91.5, 1.5), QPointF(82, 2.2)])
        painter.setBrush(QColor('#c2fbff'))
        painter.drawPolygon(index)

    def paintEvent(self, _event):
        scale = min((self.width() - 2) / 196, (self.height() - 2) / 177)
        if scale <= 0:
            return
        dpr = self.devicePixelRatioF()
        key = self.width(), self.height(), dpr
        if self._face_key != key:
            self._face = QPixmap(ceil(self.width() * dpr), ceil(self.height() * dpr))
            self._face.setDevicePixelRatio(dpr)
            self._face.fill(Qt.GlobalColor.transparent)
            with QPainter(self._face) as face:
                self._position_painter(face, scale)
                self._draw_face(face, scale)
            self._face_key = key
        with QPainter(self) as painter:
            painter.drawPixmap(0, 0, self._face)
            if self.rpm is not None:
                self._position_painter(painter, scale)
                self._draw_reading(painter, max(0., min(1., self.rpm / MAX_RPM)))
