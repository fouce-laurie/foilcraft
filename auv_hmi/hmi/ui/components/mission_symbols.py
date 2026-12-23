"""Mission symbology for the offline canvas and both basemap legends."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget
from hmi.ui.theme.typography import themed_font

TRACK = '#51DEE4'
PLAN = '#88A8C6'
AMBER = '#FFC46E'
BLUE = '#72B8FF'
MINT = '#65E6B1'
BOW = '#A0D3FF'
DARK = '#102235'


def stroke(color, width, pattern=None):
    p = QPen(QColor(color), width)
    p.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    if pattern:
        p.setDashPattern([length / width for length in pattern])
    return p


def diamond(p, r):
    p.drawPolygon(QPolygonF([QPointF(0, -r), QPointF(r, 0), QPointF(0, r), QPointF(-r, 0)]))


def mark(p, role, status, color, chosen=False):
    center = QPointF()
    p.setBrush(Qt.BrushStyle.NoBrush)
    if chosen:
        p.setPen(stroke('#ffffff', 1.6))
        p.drawEllipse(center, 14, 14)
    if role == 'end':
        side = 14 if status else 10
        r = (side - 1.2) / 2  # 包含边线的方框边长。
        p.setPen(stroke(color, 1.2))
        p.drawRect(QRectF(-r, -r, 2 * r, 2 * r))
    elif role in ('start', 'both'):
        r = 10 if status else 7
        p.setPen(stroke(color, 1.8))
        if role == 'both':
            diamond(p, r + 1)
        else:
            p.drawEllipse(center, r, r)
            if not status:
                p.drawEllipse(center, 2, 2)
    p.save()
    if role == 'end':
        p.scale(.78, .78)
    if status == 'target':
        p.setBrush(QColor(AMBER))
        p.setPen(stroke(DARK, 1.15))
        diamond(p, 7.5)
    elif status == 'reached':
        p.setBrush(QColor(MINT))
        p.setPen(stroke(DARK, 1.2))
        p.drawEllipse(center, 6.4, 6.4)
        p.setPen(stroke(DARK, 1.9))
        p.drawPolyline(QPolygonF([QPointF(-3.3, 0), QPointF(-.9, 2.4), QPointF(3.4, -2.4)]))
    elif status == 'pending':
        p.setPen(stroke(DARK, 3.5))
        p.drawEllipse(center, 5, 5)
        p.setPen(stroke(BLUE, 2))
        p.drawEllipse(center, 5, 5)
    elif role == 'normal':
        p.setPen(stroke(color, 1.4))
        p.setBrush(QColor(DARK))
        p.drawEllipse(center, 3, 3)
    p.restore()


def bow(p, degrees):
    p.rotate(degrees)
    p.setPen(stroke(BOW, 1.3))
    p.drawLine(QPointF(0, -8), QPointF(0, -17))
    p.setPen(stroke(DARK, 1))
    p.setBrush(QColor(BOW))
    p.drawPolygon(QPolygonF([QPointF(0, -9), QPointF(5.5, 6), QPointF(0, 3), QPointF(-5.5, 6)]))


class SymbolLegend(QWidget):
    labels = ('航迹', '航点连线', '到达半径', '当前航向', '未到达', '已到达', '当前航点')
    guidance_labels = ('目标航迹', 'LOS 引导')

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName('missionSymbolLegend')
        self.setAccessibleName('地图符号图例：' + '，'.join(self.labels))
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def place(self):
        width = self.parentWidget().width()
        self.items = self.labels + self.guidance_labels
        self.setAccessibleName('地图符号图例：' + '，'.join(self.items))
        self.cols = max(1, min(len(self.items), (width - 24) // 73))
        rows = (len(self.items) + self.cols - 1) // self.cols
        self.resize(8 + self.cols * 73, 2 + rows * 22)
        self.move(8, max(4, self.parentWidget().height() - self.height() - 28))
        self.raise_()

    def paintEvent(self, e):
        with QPainter(self) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.fillRect(self.rect(), QColor(10, 27, 44, 233))
            p.setFont(themed_font('cn', 11))
            for i, label in enumerate(self.items):
                x = 14 + (i % self.cols) * 73
                y = 12 + (i // self.cols) * 22
                p.save()
                p.translate(x, y)
                p.setBrush(Qt.BrushStyle.NoBrush)
                if i < 2:
                    p.setPen(stroke(TRACK if i == 0 else PLAN, 2 if i == 0 else 1.6, [5, 3] if i else None))
                    p.drawLine(QPointF(-8, 0), QPointF(8, 0))
                elif i == 2:
                    p.setPen(stroke(AMBER, 1, [3, 2]))
                    p.drawEllipse(QPointF(), 6, 6)
                elif i == 3:
                    p.scale(0.65, 0.65)
                    bow(p, 40)
                elif i < len(self.labels):
                    mark(p, 'normal', ('pending', 'reached', 'target')[i - 4], PLAN)
                elif label == '目标航迹':
                    p.setPen(stroke('#82eda0', 2.5, [7, 4]))
                    p.drawLine(QPointF(-9, 0), QPointF(9, 0))
                else:
                    p.setPen(stroke('#ffcf60', 2))
                    p.drawLine(QPointF(-8, 3), QPointF(8, -3))
                    p.drawPolyline(QPolygonF([QPointF(3, -5), QPointF(8, -3), QPointF(5, 1)]))
                p.restore()
                p.setPen(QColor('#e0edf6'))
                p.drawText(QPointF(x + 12, y + 4), label)
