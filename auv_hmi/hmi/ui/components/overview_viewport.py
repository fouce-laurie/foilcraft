"""Keep the overview form in design coordinates and its interactive 3D view native."""

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, QSize, QSizeF, Qt
from PySide6.QtGui import QColor, QPainter, QTransform
from PySide6.QtWidgets import QFrame, QGraphicsScene, QGraphicsView, QVBoxLayout, QWidget


class OverviewViewport(QGraphicsView):
    # Logical client size of the maximized reference dashboard, without OS chrome.
    DESIGN_SIZE = QSize(2048, 1080)

    def __init__(self, window, diagram):
        super().__init__(window)
        self.setObjectName('overviewViewport')
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setBackgroundBrush(QColor('#020b18'))
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.NoAnchor)

        canvas = window.takeCentralWidget()
        canvas.set_display_window(window)
        # A window-owned embedded form keeps the Designer controls discoverable and
        # the existing first-screen stylesheet and panel painting in their original scope.
        self.form = QWidget(window, Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.form.setObjectName(window.objectName())
        self.form.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        self.form.setFixedSize(self.DESIGN_SIZE)
        layout = QVBoxLayout(self.form)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(canvas)

        # Reserve the Designer slot. Qt Quick renders directly at display resolution
        # above this slot, so mouse picking, wheel zoom and the GPU surface stay native.
        self.diagram = diagram
        panel = diagram.parentWidget()
        self.slot = QWidget(panel)
        self.slot.setObjectName('vehicleViewSlot')
        self.slot.setMinimumSize(diagram.minimumSize())
        self.slot.setSizePolicy(diagram.sizePolicy())
        panel.layout().replaceWidget(diagram, self.slot)
        self.model_view = QWidget(self.viewport())
        model_layout = QVBoxLayout(self.model_view)
        model_layout.setContentsMargins(0, 0, 0, 0)
        diagram.setMinimumSize(0, 0)
        model_layout.addWidget(diagram)

        scene = QGraphicsScene(self)
        scene.setSceneRect(QRectF(QPointF(), QSizeF(self.DESIGN_SIZE)))
        self.setScene(scene)
        scene.addWidget(self.form).setPos(0, 0)
        self.slot.installEventFilter(self)
        panel.installEventFilter(self)
        self._fit()

    def _place_model(self):
        origin = self.slot.mapTo(self.form, QPoint())
        bounds = QRectF(QPointF(origin), QSizeF(self.slot.size()))
        self.model_view.setGeometry(self.viewportTransform().mapRect(bounds).toRect())

    def _fit(self):
        area = self.viewport().size()
        if area.isEmpty():
            return
        scale = min(area.width() / self.DESIGN_SIZE.width(), area.height() / self.DESIGN_SIZE.height())
        self.diagram.page_scale = scale
        self.setTransform(QTransform.fromScale(scale, scale))
        self._place_model()

    def eventFilter(self, widget, event):
        if event.type() in (QEvent.Type.Move, QEvent.Type.Resize) and widget in (self.slot, self.slot.parentWidget()):
            self._place_model()
        return super().eventFilter(widget, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit()
