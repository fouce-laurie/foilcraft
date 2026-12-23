"""第一屏的二维艇体和随参考图保存的标注投影。"""

import json

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient

from hmi.ui.components.console_chrome import ASSETS
from hmi.ui.components.vehicle_callouts import CALLOUTS


# 这些坐标对应第三版第一屏的原图像素。剪裁路径只勾勒实际艇体与机构。
SILHOUETTE = (
    # 船身，从船头上沿到船尾，再沿船底返回。
    ((431, 416), (446, 401), (474, 388), (502, 377), (541, 369),
     (594, 365), (654, 362), (729, 360), (778, 359), (839, 359),
     (897, 361), (955, 365), (1009, 369), (1055, 374), (1095, 382),
     (1112, 388), (1124, 398), (1137, 414), (1136, 423), (1127, 431),
     (1117, 437), (1090, 445), (1030, 448), (984, 447), (934, 450),
     (841, 449), (771, 450), (691, 448), (636, 449), (536, 449),
     (493, 446), (462, 438), (441, 435), (440, 442), (433, 441)),
    # 桅杆、尾翼、两侧收放机构和底部的推进器。
    ((783, 190), (790, 190), (794, 216), (795, 362), (780, 365), (781, 218)),
    ((1037, 378), (1071, 318), (1080, 312), (1104, 313), (1092, 371), (1086, 384)),
    ((659, 442), (677, 442), (690, 453), (681, 469), (580, 592),
     (565, 607), (543, 595), (543, 586), (650, 454)),
    ((918, 438), (938, 440), (955, 451), (968, 469), (1074, 592),
     (1072, 607), (1044, 605), (1033, 586), (933, 465)),
    ((519, 608), (524, 601), (539, 597), (551, 594), (582, 597),
     (609, 599), (612, 606), (599, 615), (578, 621), (536, 621), (521, 616)),
    ((1008, 607), (1012, 601), (1023, 598), (1051, 596), (1065, 593),
     (1118, 594), (1129, 601), (1129, 615), (1123, 621), (1025, 621), (1010, 616)),
    ((733, 431), (749, 430), (766, 435), (770, 459), (767, 472), (752, 474), (739, 462)),
)


class VehicleReference:
    """按原像素绘制艇体，并将原图位置换算成控件里的标注锚点。"""

    source = QRectF(420, 184, 725, 445)
    target = QRectF(26, 4, 788, 788 * source.height() / source.width())

    def __init__(self):
        photo = QImage(str(ASSETS / "brand" / "jingsha-reference.png"))
        try:
            points = json.loads(photo.text("calloutAnchors"))
            self.anchors = {tag.key: QPointF(*points[tag.key]) for tag in CALLOUTS}
        except (ValueError, KeyError, TypeError):
            self.anchors = {}
        if self.anchors:
            self.image = QPixmap.fromImage(photo)
            scale = min(self.target.width() / photo.width(), self.target.height() / photo.height())
            self.photo_rect = QRectF(0, 0, photo.width() * scale, photo.height() * scale)
            self.photo_rect.moveCenter(self.target.center())
            return
        self.image = QPixmap(str(ASSETS / "vehicle_reference.png"))
        self.outline = QPainterPath()
        self.outline.setFillRule(Qt.FillRule.WindingFill)
        for shape in SILHOUETTE:
            part = QPainterPath()
            part.addPolygon(QPolygonF([QPointF(x, y) for x, y in shape]))
            part.closeSubpath()
            self.outline = self.outline.united(part)

    def map_point(self, x, y):
        return QPointF(
            self.target.left() + (x - self.source.left()) / self.source.width() * self.target.width(),
            self.target.top() + (y - self.source.top()) / self.source.height() * self.target.height(),
        )

    def anchor(self, tag):
        if not self.anchors:
            return self.map_point(*tag.bitmap)
        uv = self.anchors[tag.key]
        return self.photo_rect.topLeft() + QPointF(uv.x() * self.photo_rect.width(),
                                                    uv.y() * self.photo_rect.height())

    def paint(self, painter):
        if self.image.isNull():
            return False

        # 底座和艇体采用同一套坐标，放大艇体时底座跟着靠近推进器。
        platform = self.map_point(782.5, 610)
        scale = self.target.width() / self.source.width()
        painter.save()
        painter.translate(platform)
        painter.scale(scale, scale)
        painter.scale(1, 0.13)
        glow = QRadialGradient(0, 0, 365)
        glow.setColorAt(0, QColor(54, 166, 224, 44))
        glow.setColorAt(0.75, QColor(48, 160, 229, 27))
        glow.setColorAt(1, QColor(48, 160, 229, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(QPointF(0, 0), 365, 365)
        painter.restore()
        painter.save()
        painter.translate(platform)
        painter.scale(scale, scale)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for width, height, opacity in ((334, 19, 145), (349, 23, 63), (317, 15, 57)):
            painter.setPen(QPen(QColor(88, 194, 246, opacity), 1))
            painter.drawEllipse(QPointF(0, 0), width, height)
        painter.restore()

        # 使用原图作为绘制源。剪裁轮廓随画布缩放，原图文件无需做破坏性编辑。
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        if self.anchors:
            painter.drawPixmap(self.photo_rect, self.image, QRectF(self.image.rect()))
            painter.restore()
            return True
        painter.translate(self.target.topLeft())
        painter.scale(self.target.width() / self.source.width(), self.target.height() / self.source.height())
        painter.translate(-self.source.topLeft())
        painter.setClipPath(self.outline, Qt.ClipOperation.IntersectClip)
        painter.drawPixmap(QPointF(0, 0), self.image)
        painter.restore()
        return True
