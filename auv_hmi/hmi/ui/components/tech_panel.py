"""Cached cut-corner frames and a shared animation clock for the tuning screen."""

from dataclasses import dataclass, replace
from math import ceil, cos, pi
from time import monotonic

from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QPixmap, QPolygonF, QRegion
from PySide6.QtWidgets import QGroupBox

from hmi.ui.components.console_chrome import ConsoleCanvas, cut_corner_path
from hmi.ui.theme.typography import exact_face
from hmi.ui.theme.color_config import INK
from hmi.ui.components.globe import tint


@dataclass(frozen=True)
class BorderStyle:
    outer: str = '#173D69'
    inner: str = '#245A91'
    accent: str = '#2375B6'
    flow: str = '#28B8F0'
    node: str = '#54DFFF'
    layers: int = 2
    cut: int = 10
    speed: float = 56.0  # logical pixels per second
    width: float = 1.6
    brightness: float = .78
    phase: float = .12  # fraction of perimeter
    animated: bool = True
    breathe: bool = False


BASE = BorderStyle()
STYLES = {
    'switchGroup': replace(BASE, layers=3, animated=False),
    'taskGroup': replace(BASE, layers=3, brightness=.93, phase=.16, breathe=True),
    'powerGroup': replace(BASE, layers=3, brightness=.86, phase=.67, speed=49),
    'combinedGroup': replace(BASE, animated=False),
    'lblCommandVehicle': replace(BASE, phase=.03),
    'lblCommandProtection': replace(BASE, phase=.58, speed=43, breathe=True),
    'lblCommandActuators': replace(BASE, phase=.28, speed=48),
}


def line(painter, x1, y1, x2, y2):
    painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def track_edges(path):
    """Store distances along the actual straight and bevel segments once per layout."""
    edges = []
    distance = 0.0
    for index in range(1, path.elementCount()):
        a, b = path.elementAt(index - 1), path.elementAt(index)
        start = QPointF(a.x, a.y)
        delta = QPointF(b.x, b.y) - start
        length = (delta.x()**2 + delta.y()**2)**.5
        if length:
            edges.append((distance, distance + length, start, delta / length))
            distance += length
    return edges


class TechBorder:
    """One frame baked into its owner's pixmap, with a separate moving rail."""

    def __init__(self, rect, band_height, style, *, nested=False):
        self.rect = QRectF(rect)
        self.style = style
        self.nested = nested
        self.band = QRectF(rect.left(), rect.top(), rect.width(), band_height)
        rail = cut_corner_path(rect.adjusted(3, 3, -3, -3), style.cut - 2)
        self.edges = track_edges(rail)
        self.length = self.edges[-1][1]
        # Invalidate the straight and bevel segments, including antialiased pen edges.
        self.region = QRegion()
        padding = max(2., style.width / 2 + 1)
        for low, high, origin, direction in self.edges:
            end = origin + direction * (high - low)
            bounds = QRectF(origin, end).normalized().adjusted(-padding, -padding, padding, padding)
            self.region |= QRegion(bounds.toAlignedRect())

    def paint_static(self, painter, title, font):
        rect, band, style = self.rect, self.band, self.style
        x, y, right, bottom = rect.left(), rect.top(), rect.right(), rect.bottom()
        path = cut_corner_path(rect, style.cut)
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        painter.fillPath(path, tint('#07172D', .53 if self.nested else .49))
        ribbon = QLinearGradient(x, y, right, y)
        ribbon.setColorAt(0, tint('#18486a', .82))
        ribbon.setColorAt(.53, tint('#103052', .62))
        ribbon.setColorAt(1, tint('#0c2441', .43))
        painter.fillRect(band, ribbon)
        painter.setPen(QPen(tint(style.accent, .63), 1))
        line(painter, x + 10, band.bottom(), right - 8, band.bottom())
        painter.restore()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for index in range(style.layers):
            inset = (0, 3, 5.5)[index]
            color = (style.outer, style.inner, style.accent)[index]
            painter.setPen(QPen(tint(color, (1., .87, .34)[index]), 1))
            painter.drawPath(cut_corner_path(rect.adjusted(inset, inset, -inset, -inset), max(2,style.cut-inset)))
        painter.setPen(QPen(tint(style.flow, .82), 1.5))
        painter.drawPolyline(QPolygonF([QPointF(x+2,y+21), QPointF(x+2,y+style.cut),
                                       QPointF(x+style.cut,y+2), QPointF(x+42,y+2)]))
        painter.setPen(QPen(tint(style.accent, .87), 1))
        painter.drawPolyline(QPolygonF([QPointF(right-64,bottom-2), QPointF(right-36,bottom-2),
                                       QPointF(right-31,bottom-6), QPointF(right-14,bottom-6)]))
        mid = band.center().y()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(tint(style.flow,.89))
        painter.drawPolygon(QPolygonF([QPointF(x+10,mid+5),QPointF(x+16,mid-5),
                                      QPointF(x+19,mid-5),QPointF(x+13,mid+5)]))
        painter.setPen(QPen(tint(style.accent,.85),1.2))
        for i in range(3):
            dx = right - 18 - i*7
            line(painter, dx-3, mid+2, dx+1, mid-2)
        # For embedded cards the existing QLabel paints the accessible title.
        if not self.nested:
            painter.setFont(exact_face(font))
            painter.setPen(QColor(INK.title))
            painter.drawText(band.adjusted(27,0,-43,0), Qt.AlignmentFlag.AlignVCenter, title)

    def paint_motion(self, painter, seconds):
        style = self.style
        head = (seconds * style.speed + style.phase * self.length) % self.length
        span = min(88., self.length * .095)
        for start in (head - span, head - span + self.length):
            for low, high, origin, direction in self.edges:
                lo, hi = max(low, start), min(high, start+span)
                if hi <= lo:
                    continue
                a, b = origin + direction*(lo-low), origin + direction*(hi-low)
                def intensity(position):
                    # Smooth both ends of the streak, including where the track wraps.
                    t = (position-start)/span
                    return max(0., min(t/.88, (1.-t)/.12)) ** 1.4
                grad = QLinearGradient(a,b)
                gain = min(1., style.brightness * (1.18 if direction.x() and direction.y() else 1.))
                grad.setColorAt(0, tint(style.flow, gain * intensity(lo)))
                crest = start + .88*span
                if lo < crest < hi:
                    grad.setColorAt((crest-lo)/(hi-lo), tint(style.node, gain))
                grad.setColorAt(1, tint(style.flow, gain * intensity(hi)))
                painter.setPen(QPen(grad, style.width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
                painter.drawLine(a,b)
        if style.breathe:
            strength = .30 + .20*cos(seconds*.78 + style.phase*2*pi)
            x, y = self.rect.right(), self.rect.bottom()
            painter.setPen(QPen(tint(style.node,strength), 1.7))
            line(painter, x-25,y-3,x-12,y-3)


class TechGroupPanel(QGroupBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._cache = None
        self._frames = []
        self._dirty_region = QRegion()
        self._seconds = None

    def event(self, event):
        if event.type() in (QEvent.Type.Resize, QEvent.Type.LayoutRequest, QEvent.Type.FontChange,
                            QEvent.Type.StyleChange, QEvent.Type.PaletteChange):
            self._cache = None
        return super().event(event)

    def _build_cache(self):
        dpr = self.devicePixelRatioF()
        surface = QPixmap(QSize(ceil(self.width()*dpr), ceil(self.height()*dpr)))
        surface.setDevicePixelRatio(dpr)
        surface.fill(Qt.GlobalColor.transparent)
        self._frames = []
        self._dirty_region = QRegion()
        rect = QRectF(self.rect()).adjusted(1,1,-1,-1)
        with QPainter(surface) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setFont(self.font())
            def frame(box, height, key, title, nested=False):
                border = TechBorder(box, height, STYLES.get(key, BASE), nested=nested)
                border.paint_static(p, title, self.font())
                if border.style.animated:
                    self._frames.append(border)
                    self._dirty_region |= border.region
            if self.title():
                frame(rect,max(30,self.fontMetrics().height()+9),self.objectName(),self.title())
            grid = self.layout()
            if self.objectName() == 'combinedGroup':
                headings = []
                for row in range(grid.rowCount()):
                    item = grid.itemAtPosition(row,0)
                    label = item.widget() if item else None
                    if label is not None and label.property('commandSection'):
                        headings.append((row,label))
                for i, (row,label) in enumerate(headings):
                    band = QRectF(label.geometry())
                    bottom = (headings[i+1][1].geometry().top()-6
                              if i+1 < len(headings) else rect.bottom()-6)
                    box = QRectF(rect.left(), band.top(), rect.width(), bottom - band.top())
                    if box.height()>band.height():
                        p.setFont(label.font())
                        frame(box,band.height(),label.objectName(),label.text(),True)
            elif self.objectName() == 'powerGroup':
                p.setPen(tint(BASE.accent,.23))
                for row in range(grid.rowCount()-1):
                    y = (grid.cellRect(row,0).bottom()+grid.cellRect(row+1,0).top())/2
                    line(p,12,y,self.width()-12,y)
        self._cache = surface

    def advance(self, seconds):
        self._seconds = seconds
        if not self._dirty_region.isEmpty():
            self.update(self._dirty_region)

    def paintEvent(self, event):
        if self._cache is None or self._cache.devicePixelRatio() != self.devicePixelRatioF():
            self._build_cache()
        with QPainter(self) as p:
            p.drawPixmap(0,0,self._cache)
            if self._seconds is not None:
                p.setRenderHint(QPainter.RenderHint.Antialiasing)
                for border in self._frames:
                    if event.region().intersects(border.region):
                        border.paint_motion(p,self._seconds)


class TechCanvas(ConsoleCanvas):
    """Use the globe's existing F8, hide and minimize lifecycle for all frames."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._panels = []
        self.flow_timer = QTimer(self, interval=40)
        self.flow_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.flow_timer.timeout.connect(self._advance_frames)

    def bind_panels(self):
        self._panels = self.findChildren(TechGroupPanel)

    def _advance_frames(self):
        seconds = self._elapsed + (monotonic()-self._start if self._start is not None else 0)
        for panel in self._panels:
            panel.advance(seconds)

    def _sync_timer(self):
        super()._sync_timer()
        if self.timer.isActive():
            if not self.flow_timer.isActive():
                self.flow_timer.start()
        else:
            self.flow_timer.stop()
            for panel in self._panels:
                panel.advance(None)
