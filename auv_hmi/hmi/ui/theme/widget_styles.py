"""Presentation-only helpers for native Qt controls."""

from PySide6.QtCore import QEvent, QObject, QRectF, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractButton, QAbstractItemView, QAbstractSpinBox, QComboBox, QGroupBox, QLabel, QLineEdit,
    QStyle, QStyleOptionComboBox, QStylePainter,
)

from hmi.ui.theme.color_config import INK
from hmi.ui.theme.typography import exact_face


def polish_text_faces(root):
    """Resolve the CSS weight to a named font face after Qt polishes the form."""
    for kind in (QLabel, QAbstractButton, QGroupBox, QLineEdit, QComboBox, QAbstractSpinBox, QAbstractItemView):
        for widget in root.findChildren(kind):
            widget.ensurePolished()
            font = widget.font()
            resolved = exact_face(font)
            if resolved != font:
                widget.setFont(resolved)


class ComboTextStyle(QObject):
    """Paint closed-combo hints consistently and fit long choices inside their existing slot."""

    def __init__(self, combo):
        super().__init__(combo)
        combo.installEventFilter(self)

    def eventFilter(self, combo, event):
        if event.type() != QEvent.Type.Paint or combo.isEditable():
            return False
        empty = combo.currentIndex() < 0 and bool(combo.placeholderText())
        if combo.property('emptyChoice') != empty:
            combo.setProperty('emptyChoice', empty)
            combo.style().unpolish(combo)
            combo.style().polish(combo)
        option = QStyleOptionComboBox()
        combo.initStyleOption(option)
        text = combo.placeholderText() if empty else option.currentText
        box = combo.style().subControlRect(QStyle.ComplexControl.CC_ComboBox, option,
                                           QStyle.SubControl.SC_ComboBoxEditField, combo).adjusted(2, 0, -2, 0)
        advance = combo.fontMetrics().horizontalAdvance(text)
        if box.width() <= 0 or advance <= box.width() or not option.currentIcon.isNull():
            return False
        # Preserve the normal frame, arrow, focus and popup. Only the closed text
        # run contracts horizontally when the current choice exceeds the slot.
        with QStylePainter(combo) as painter:
            painter.drawComplexControl(QStyle.ComplexControl.CC_ComboBox, option)
            painter.setClipRect(box)
            painter.translate(box.topLeft())
            painter.scale(box.width() / advance, 1)
            painter.setFont(combo.font())
            painter.setPen(QColor(INK.placeholder if empty else INK.data))
            painter.drawText(QRectF(0, 0, advance, box.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)
        return True
