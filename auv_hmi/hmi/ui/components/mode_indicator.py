"""First-screen header for the last mode reported by the vehicle."""

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QSizePolicy


class ModeIndicator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        self.value = QLabel(self)
        self.value.setObjectName("headerMode")
        self.value.setTextFormat(Qt.TextFormat.PlainText)
        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 2, 14, 2)
        row.addWidget(self.value)

        self.glow = QGraphicsDropShadowEffect(self.value)
        self.glow.setOffset(0, 0)
        self.glow.setBlurRadius(10.)
        self.value.setGraphicsEffect(self.glow)
        self.highlight = QPropertyAnimation(self.glow, b"blurRadius", self)
        self.highlight.setDuration(480)
        self.highlight.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.highlight.setStartValue(18.)
        self.highlight.setEndValue(10.)
        self.set_reading(None)

    def sizeHint(self):
        # Reserve one full direction so the centered header stays still on completion.
        hint = super().sizeHint()
        margins = self.layout().contentsMargins()
        text_width = self.value.fontMetrics().horizontalAdvance("水下 → 水翼")
        width = text_width + margins.left() + margins.right() + 2 * self.frameWidth()
        return QSize(max(width, hint.width()), hint.height())

    def set_reading(self, mode):
        if mode is None:
            phase, text = "waiting", "-"
        elif mode.get("target"):
            phase, text = "transition", f"{mode['current']} → {mode['target']}"
        else:
            phase, text = "stable", mode["current"]
        if self.value.text() == text:
            return
        self.value.setText(text)
        self.setAccessibleName(text)
        if self.property("modePhase") != phase:
            self.setProperty("modePhase", phase)
            for widget in (self, self.value):
                widget.style().unpolish(widget)
                widget.style().polish(widget)
                widget.update()
            self.glow.setColor(QColor("#e7a737") if phase == "transition" else QColor("#35bad9"))
            self.glow.setEnabled(mode is not None)
        self.highlight.stop()
        self.glow.setBlurRadius(10.)
        if mode is not None and self.isVisible():
            self.highlight.start()
