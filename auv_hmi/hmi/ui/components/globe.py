"""One cached sky per canvas; moving points are an orthographic Fibonacci sphere."""
from math import cos, pi, radians, sin, sqrt
from pathlib import Path
from time import monotonic
import os

from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QKeySequence, QPainter, QPen, QPixmap, QRadialGradient, QShortcut
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget

from hmi.ui.theme.deep_sea import THEME as T


def tint(hex_color, alpha):
    color = QColor(hex_color)
    color.setAlphaF(max(0, min(alpha, 1)))
    return color


def sphere_geometry():
    points = []
    edges = []
    for i in range(T.particles):
        y = 1 - (2*i + 1) / T.particles
        latitude_radius = sqrt(1 - y*y)
        longitude = i * pi * (3 - sqrt(5))
        points.append((latitude_radius*cos(longitude), y, latitude_radius*sin(longitude)))
        edges.append((i + 13) % T.particles)  # Chord pattern of the supplied SVG.
    return points, edges


POINTS, NEIGHBORS = sphere_geometry()


def stage(p, w, h):
    scale = min(w / 720, h / 390)
    p.translate(w / 2, h / 2 - scale)
    p.scale(scale, scale)


def static_sky(p, w, h):
    p.save()
    scale = min(w / 720, h / 390)
    p.fillRect(QRectF(0, 0, w, h), QColor(T.sky_edge))
    p.translate((w - 720*scale) / 2, (h - 390*scale) / 2)
    p.scale(720*scale, 390*scale)
    wash = QRadialGradient(.5, .5, .5)
    for stop, hue in ((0, T.sky_core), (.65, T.sky_middle), (1, T.sky_edge)):
        wash.setColorAt(stop, QColor(hue))
    p.fillRect(QRectF(0, 0, 1, 1), wash)
    p.restore()
    p.save()
    stage(p, w, h)
    p.setOpacity(T.opacity)
    p.setBrush(Qt.BrushStyle.NoBrush)
    for rx, ry, tilt in T.orbits:
        p.save()
        p.rotate(tilt)
        p.setPen(QPen(tint(T.orbit, .23), 1))
        p.drawEllipse(QPointF(), rx, ry)
        p.restore()
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(T.stars):
        pos = QPointF((35 + 137.23*i) % 720 - 360, (18 + 67.37*i) % 390 - 194)
        p.setBrush(tint('#2387C9', .08 + .07*(i % 4)))
        r = .8 if i % 5 else 1.8
        p.drawEllipse(pos, r, r)
    p.rotate(T.tilt)
    p.scale(T.radius / 165, T.radius / 165)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(tint('#16528C', .6), .8))
    p.drawEllipse(QPointF(), 165, 165)
    p.setPen(QPen(tint(T.grid, .28), .7))
    for latitude in range(-60, 61, 20):
        a = radians(latitude)
        p.drawEllipse(QPointF(0, 165*sin(a)), 165*cos(a), 29*cos(a))
    p.setPen(QPen(tint(T.grid, .27), .7))
    for rx in (25, 60, 100, 140, 164):
        p.drawEllipse(QPointF(), rx, 165)
    p.restore()


def moving_sky(p, w, h, seconds):
    p.save()
    stage(p, w, h)
    p.setOpacity(T.opacity)
    phase = radians(seconds*T.degrees_per_second)
    c, s = cos(phase), sin(phase)
    p.rotate(T.tilt)
    coords = [QPointF(T.radius*(x*c + z*s), T.radius*y) for x, y, z in POINTS]
    for i, (x, _, z) in enumerate(POINTS):
        depth = z*c - x*s
        front = min(1, max(0, depth*18))
        pos = coords[i]
        p.setPen(QPen(tint(T.edge, .055 + .135*front), .6))
        p.drawLine(pos, coords[NEIGHBORS[i]])
        p.setPen(Qt.PenStyle.NoPen)
        if i % 9 == 0:
            halo = QRadialGradient(pos, 9)
            pulse = 1 + .12*(sin(phase*5 + i) - sin(i))
            halo.setColorAt(0, tint('#47DCFF', .455*pulse))
            halo.setColorAt(1, tint('#178EDB', 0))
            p.setBrush(halo)
            p.drawEllipse(pos, 9, 9)
        p.setBrush(tint(T.node, .18 + .47*front))
        r = (1.4 if i % 9 else 2.7) * (1 + .07*depth*abs(s))
        p.drawEllipse(pos, r, r)
    p.rotate(-T.tilt)
    p.setBrush(tint('#47DCFF', .28 * min(1, seconds / 3)))
    for i, (rx, ry, tilt) in enumerate(T.orbits):
        p.save()
        p.rotate(tilt)
        p.drawEllipse(QPointF(rx*cos(phase+i*2), ry*sin(phase+i*2)), 1, 1)
        p.restore()
    p.restore()


class GlobeCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._display_window = None
        self._cache = None
        self._key = None
        self._reference = QSvgRenderer(str(Path(__file__).resolve().parents[3] / "assets/globe_reference.svg"), self)
        self._elapsed = 0.0
        self._start = None
        self.animated = os.getenv('AUV_STATIC_BACKGROUND', '0') != '1'
        self.timer = QTimer(self, interval=round(1000/T.fps))
        self.timer.timeout.connect(self._tick)
        self._shortcut = QShortcut(QKeySequence('F8'), self)
        self._shortcut.activated.connect(lambda: self.set_animation(not self.animated))

    def _tick(self):
        # Only the sphere and orbit lights move; exclude the static margins.
        scale = min(self.width() / 720, self.height() / 390)
        radius = max(T.radius + 10, 290) * scale
        h = max(T.radius + 10, 179) * scale
        self.update(QRectF(self.width()/2 - radius, self.height()/2 - scale - h,
                           2*radius, 2*h).toAlignedRect())

    def set_animation(self, enabled):
        self.animated = enabled
        self._sync_timer()
        self.update()

    def set_display_window(self, window):
        self._display_window = window
        self._shortcut.setParent(window)

    def _sync_timer(self):
        window = self._display_window or self.window()
        running = self.animated and self.isVisible() and window.isVisible() and not window.isMinimized()
        if running and self._start is None:
            self._start = monotonic()
            self.timer.start()
        elif not running and self._start is not None:
            self._elapsed += monotonic() - self._start
            self._start = None
            self.timer.stop()

    def showEvent(self, event):
        super().showEvent(event)
        (self._display_window or self.window()).installEventFilter(self)
        self._sync_timer()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._sync_timer()

    def eventFilter(self, obj, event):
        if event.type() in (QEvent.Type.WindowStateChange, QEvent.Type.Show, QEvent.Type.Hide):
            self._sync_timer()
        return super().eventFilter(obj, event)

    def paintEvent(self, event):
        w, h = self.width(), self.height()
        dpr = self.devicePixelRatioF()
        reference = not self.animated and self._reference.isValid()
        key = (w, h, dpr, reference)
        if self._key != key:
            self._cache = QPixmap(QSize(round(w*dpr), round(h*dpr)))
            self._cache.setDevicePixelRatio(dpr)
            with QPainter(self._cache) as p:
                p.setRenderHint(QPainter.RenderHint.Antialiasing)
                static_sky(p, w, h)
                if reference:
                    scale = min(w / 720, h / 390)
                    target = QRectF((w - 720*scale)/2, (h - 390*scale)/2, 720*scale, 390*scale)
                    self._reference.render(p, target)
            self._key = key
        with QPainter(self) as p:
            p.drawPixmap(0, 0, self._cache)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            if reference:
                return
            elapsed = self._elapsed + (monotonic() - self._start if self._start is not None else 0)
            moving_sky(p, w, h, elapsed)
