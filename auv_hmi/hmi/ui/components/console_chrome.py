from functools import lru_cache
from pathlib import Path

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF, QRadialGradient
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFrame, QGridLayout, QGroupBox, QLayout, QWidget


from hmi.ui.theme.typography import exact_face
from hmi.ui.theme.color_config import INK
from hmi.ui.components.globe import GlobeCanvas, tint
from hmi.ui.theme.deep_sea import THEME as T

# 按项目目录定位素材，运行 main.py 时可以从任意工作目录启动。
ASSETS = Path(__file__).resolve().parents[3] / "assets"
PROJECT_ICON = ASSETS / "brand" / "jingsha.ico"


def gradient(top, bottom, *stops):
    """按控件的纵坐标创建渐变。色标位置 0 为顶端，1 为底端。"""
    fill = QLinearGradient(0, top, 0, bottom)
    for position, color in stops:
        fill.setColorAt(position, QColor(color))
    return QBrush(fill)


def cut_corner_path(rect, cut):
    """用实际控件宽高生成折角轮廓，cut 是每个角削去的距离。"""
    left, top, right, bottom = rect.left(), rect.top(), rect.right(), rect.bottom()
    path = QPainterPath(QPointF(left + cut, top))
    for x, y in (
        (right - cut, top), (right, top + cut), (right, bottom - cut),
        (right - cut, bottom), (left + cut, bottom), (left, bottom - cut), (left, top + cut),
    ):
        path.lineTo(x, y)
    path.closeSubpath()
    return path


class ConsoleCanvas(GlobeCanvas):
    """Designer 的全局画布；表单及业务控件继续使用原有布局。"""


def draw_platform(painter, box):
    """Draw behind the model so no glowing marks cover the hull or its labels."""
    painter.save()
    painter.translate(box.center().x(), box.top() + .91 * box.height())
    painter.scale(min(box.width() / 700, box.height() / 410),
                  min(box.width() / 700, box.height() / 410) * .13)
    glow = QRadialGradient(0, 0, 172)
    glow.setColorAt(0, tint('#1481ba', .11))
    glow.setColorAt(1, tint('#1481ba', 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(glow)
    painter.drawEllipse(QPointF(), 172, 172)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for radius, alpha in ((116, .27), (138, .40), (161, .19)):
        pen = QPen(tint(T.accent, alpha), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        ring = QRectF(-radius, -radius, radius*2, radius*2)
        for angle in (8, 133, 253):
            painter.drawArc(ring, 16*angle, 16*106)
    painter.restore()


def draw_command_sections(painter, layout, panel_rect):
    """Draw the section shells behind the form's shared four-column grid."""
    headings = []
    for row in range(layout.rowCount()):
        item = layout.itemAtPosition(row, 0)
        widget = item.widget() if item else None
        if widget is not None and widget.property("commandSection"):
            headings.append((row, QRectF(widget.geometry())))

    painter.save()
    painter.setClipRect(panel_rect)
    for index, (row, band) in enumerate(headings):
        next_heading = headings[index + 1] if index + 1 < len(headings) else None
        next_row = next_heading[0] if next_heading else layout.rowCount()
        card_bottom = layout.cellRect(next_row - 1, 0).bottom() + 9
        if next_heading:
            card_bottom = min(card_bottom, next_heading[1].top() - 5)
        card = QRectF(band).adjusted(-3, 0, 3, card_bottom - band.bottom())
        if card.height() <= band.height():
            continue
        band.setLeft(card.left())
        band.setRight(card.right())
        painter.setPen(QPen(tint(T.rim, .58), 1))
        painter.setBrush(tint('#0b182a', .20))
        painter.drawRoundedRect(card, 4, 4)
        painter.fillRect(band.adjusted(1, 2, -1, 0), tint('#13304c', .61))
        painter.fillRect(QRectF(band.left() + 10, band.center().y() - 7, 2, 14), tint(T.accent, .85))
        painter.setPen(QPen(tint(T.rim, .50), 1))
        painter.drawLine(band.bottomLeft() + QPointF(1, 0), band.bottomRight() - QPointF(1, 0))
        painter.setPen(QColor(104, 177, 220, 37))
        for command_row in range(row + 1, next_row - 1):
            upper = layout.cellRect(command_row, 0)
            lower = layout.cellRect(command_row + 1, 0)
            y = (upper.bottom() + lower.top()) / 2
            painter.drawLine(QPointF(card.left() + 8, y), QPointF(card.right() - 8, y))
    painter.restore()


class ConsolePanel(QGroupBox):
    """保留 QGroupBox 的标题和布局，用 QPainter 重画面板外观。"""

    def paintEvent(self, _event):
        rect = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        if rect.isEmpty():
            return
        # 总览主框使用更深的折角和更亮的外沿，侧栏继续使用常规面板样式。
        primary = self.property("panelRole") == "primary"
        combined = self.objectName() == "combinedGroup"
        overview = self.window().objectName() == 'first'
        corner = 10 if overview else 14 if primary else 9
        outline = cut_corner_path(rect, corner)
        band_height = max(30, self.fontMetrics().height() + 9)
        top_opacity, bottom_opacity = .54, .52
        if primary:
            top_opacity, bottom_opacity = .16, .12
        elif overview:
            top_opacity, bottom_opacity = .93, .90
        elif combined:
            top_opacity, bottom_opacity = .28, .24
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillPath(outline, gradient(0, rect.height(),
                (0, tint('#001328' if overview else T.panel, top_opacity)),
                (1, tint('#000e1f' if overview else '#040c1b', bottom_opacity))))
            if self.objectName() == 'vehiclePanel':
                model = self.findChild(QWidget, 'vehicleViewSlot')
                if model is not None and model.isVisible():
                    box = QRectF(model.rect()).translated(model.mapTo(self, model.rect().topLeft()))
                    # The feathered layer is behind both the GLB and the callouts.
                    shade = QRadialGradient(.5, .5, .66)
                    shade.setCoordinateMode(QRadialGradient.CoordinateMode.ObjectBoundingMode)
                    shade.setColorAt(0, tint(T.sky_edge, .30))
                    shade.setColorAt(.70, tint(T.sky_edge, .30))
                    shade.setColorAt(1, tint(T.sky_edge, 0))
                    painter.fillRect(box, shade)
                    draw_platform(painter, box)
            band = QRectF(rect.left(), rect.top(), rect.width(), band_height)
            painter.save()
            painter.setClipPath(outline)
            ribbon = QLinearGradient(0, 0, rect.width(), 0)
            ribbon.setColorAt(0, tint('#145289', .54))
            ribbon.setColorAt(.52, tint('#102f57', .28))
            ribbon.setColorAt(1, tint('#07152b', .12))
            painter.fillRect(band, ribbon)
            ribbon.setColorAt(0, tint(T.accent, .85))
            ribbon.setColorAt(1, tint(T.rim, .12))
            painter.setPen(QPen(ribbon, 1))
            painter.drawLine(band.bottomLeft(), band.bottomRight())
            painter.restore()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(T.accent))
            painter.drawPolygon(QPolygonF([QPointF(11, 21), QPointF(16, 9), QPointF(19, 9), QPointF(14, 21)]))
            painter.setFont(exact_face(self.font()))
            painter.setPen(QColor(INK.button if overview else INK.title))
            title_x = 25 if overview else 31
            painter.drawText(QRectF(title_x, 0, max(0, rect.width() - title_x - 9), band_height),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.title())

            layout = self.layout()
            if isinstance(layout, QGridLayout) and combined:
                draw_command_sections(painter, layout, rect)
            elif isinstance(layout, QGridLayout) and self.objectName() == "powerGroup":
                # 保留设备供电列表原有的行分隔线。
                painter.setPen(QColor(104, 177, 220, 37))
                for row in range(layout.rowCount() - 1):
                    last = layout.cellRect(row, 0)
                    following = layout.cellRect(row + 1, 0)
                    y = (last.bottom() + following.top()) / 2
                    painter.drawLine(QPointF(12, y), QPointF(rect.right() - 12, y))

            # 斜杠绘制会留下填充画刷。画边框前关闭填充，保留深色面板底。
            painter.setBrush(Qt.BrushStyle.NoBrush)
            edge = gradient(0, rect.height(), (0, "#348bc2" if primary else "#24558c"),
                            (0.18, "#195184" if primary else "#173651"),
                            (1, "#1f6698" if primary else "#24486b"))
            if overview:
                edge = gradient(0, rect.height(), (0, '#1678a8'), (.35, '#115175'), (1, '#166389'))
            painter.setPen(QPen(edge, 1.5 if primary and not overview else 1))
            painter.drawPath(outline)
            if not overview:
                painter.setPen(QColor(106, 181, 225, 40))
                painter.drawPath(cut_corner_path(rect.adjusted(3, 3, -3, -3), corner - 2))
            painter.setPen(QPen(tint(T.accent, .86), 1.4))
            painter.drawPolyline(QPolygonF([QPointF(rect.left(), 22), QPointF(rect.left(), corner),
                QPointF(corner, rect.top()), QPointF(43, rect.top())]))
            painter.drawLine(QPointF(rect.right() - 28, rect.bottom()), QPointF(rect.right() - corner, rect.bottom()))


@lru_cache(maxsize=1)
def project_icon():
    return QIcon(str(PROJECT_ICON))


class ConsoleBar(QFrame):
    """顶部标题和底部消息共用的折角条。文字由 Designer 表单管理。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.message_icon = QSvgRenderer(str(ASSETS / "message_mark.svg"), self)
        self.accent = QSvgRenderer(str(ASSETS / "diagonal_marks.svg"), self)

    @staticmethod
    def _decoration_span(row):
        # Only the layout spacer stays clear of text and controls after a resize.
        if row is not None:
            for index in range(row.count()):
                spacer = row.itemAt(index).spacerItem()
                if spacer is not None:
                    gap = spacer.geometry()
                    right = gap.x() + gap.width() - 14
                    return max(gap.x() + 14, right - 275), right
        return 0, 0

    def event(self, event):
        handled = super().event(event)
        if event.type() == QEvent.Type.LayoutRequest and (self.objectName() == "headerBar" or self.property("decorateSpacerOnly")):
            # Erase the previous stroke when a telemetry label or action changes width.
            self.update()
        return handled

    def paintEvent(self, _event):
        header = self.objectName() == "headerBar"
        overview = self.window().objectName() == 'first'
        rect = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        if rect.isEmpty():
            return
        outline = cut_corner_path(rect, 9)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            bar_stops = ((0, '#052648'), (.10, '#001a36'), (.72, '#000e20'), (1, '#001327')) if overview else (
                (0, '#0d2d50'), (.10, '#0b213d'), (.72, '#071326'), (1, '#050e20'))
            painter.fillPath(outline, gradient(0, rect.height(), *bar_stops))
            painter.setPen(QPen(gradient(0, rect.height(), (0, "#5ab2d3"), (0.45, "#2c4e70"), (1, "#458eb0")), 1))
            painter.drawPath(outline)
            if header:
                side = min(39 if overview else 48, self.height() - 6)
                project_icon().paint(painter, 10 if overview else 13, (self.height() - side) // 2, side, side)
            elif self.property("showIcon") is not False:
                self.message_icon.render(painter, QRectF(14, (rect.height() - 22) / 2, 22, 22))

            y = rect.bottom() - 7
            if header or self.property("decorateSpacerOnly"):
                row = self.findChild(QLayout, "headerStatusLayout") if header else None
                left, right = self._decoration_span(row or self.layout())
                if right - left < 48:
                    return
                shoulder = min(113, (right - left) * 113 / 275)
            else:
                right = rect.right() - 15
                left = max(48, right - 275)
                shoulder = 113
            bend = right - shoulder
            line = QPainterPath(QPointF(left, y))
            line.lineTo(bend - 15, y)
            line.lineTo(bend, y - 10)
            line.lineTo(right, y - 10)
            painter.setPen(QColor(100, 198, 235, 106))
            painter.drawPath(line)
            if shoulder >= 80:
                self.accent.render(painter, QRectF(bend + 5, y - 10, 74, 10))


class StatusLamp(QWidget):
    """只绘制状态圆点。灯的含义和颜色由外部界面逻辑决定。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 14)
        self.color = QColor("#519abc")

    def set_color(self, color):
        self.color = QColor(color)
        self.update()

    def paintEvent(self, _event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            glow = QRadialGradient(7, 7, 7)
            halo = QColor(self.color)
            halo.setAlpha(85)
            glow.setColorAt(0.4, halo)
            halo.setAlpha(0)
            glow.setColorAt(1, halo)
            painter.setBrush(QBrush(glow))
            painter.drawEllipse(QRectF(0, 0, 14, 14))
            painter.setBrush(self.color)
            painter.drawEllipse(QRectF(3, 3, 8, 8))
