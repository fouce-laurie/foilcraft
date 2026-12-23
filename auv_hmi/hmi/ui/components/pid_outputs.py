"""Read-only PID output grid at the end of the second screen's trend list."""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QGridLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from hmi.application.mission_telemetry import number
from hmi.application.pid_outputs import PID_OUTPUT_FIELDS
from hmi.ui.components.console_chrome import cut_corner_path
from hmi.ui.components.tech_panel import TechGroupPanel


class PidOutputCell(QWidget):
    def __init__(self, key, title, unit):
        super().__init__()
        self.setAccessibleName(title)
        stack = QVBoxLayout(self)
        stack.setContentsMargins(11, 5, 10, 5)
        stack.setSpacing(0)

        caption = QLabel(title)
        caption.setProperty('pidCaption', True)
        self.value = QLabel('-')
        self.value.setObjectName(key)
        self.value.setAccessibleName(f'{title} ({unit})' if unit else title)
        self.value.setProperty('fontRole', 'number')
        self.value.setProperty('missingReading', True)
        unit_label = QLabel(unit)
        unit_label.setProperty('fontRole', 'unit')
        stack.addWidget(caption)
        stack.addWidget(self.value)
        stack.addWidget(unit_label)

    def paintEvent(self, event):
        rect = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QPen(QColor('#28516f'), 1))
            painter.setBrush(QColor('#0c2033'))
            painter.drawPath(cut_corner_path(rect, 5))


class PidOutputPanel(TechGroupPanel):
    def __init__(self, state):
        super().__init__()
        self.setObjectName('pidOutputsGroup')
        self.setTitle('PID 控制量')
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        grid = QGridLayout(self)
        grid.setContentsMargins(10, 9, 10, 10)
        grid.setSpacing(5)
        for column in range(3):
            grid.setColumnStretch(column, 1)

        self.readouts = {}
        for index, (key, title, unit, _) in enumerate(PID_OUTPUT_FIELDS):
            cell = PidOutputCell(key, title, unit)
            grid.addWidget(cell, index // 3, index % 3)
            self.readouts[key] = cell.value

        state.overview_changed.connect(self.update_readings)
        self.update_readings(state.overview)

    def update_readings(self, frame, _source=None):
        for key, value in frame.items():
            label = self.readouts.get(key)
            if label is not None:
                missing = not number(value)
                if label.property('missingReading') != missing:
                    label.setProperty('missingReading', missing)
                    label.style().unpolish(label)
                    label.style().polish(label)
                label.setText('-' if missing else f'{value:.6g}')
