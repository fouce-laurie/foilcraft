"""用于独立回报前、后缸绝对体积的模拟窗口。"""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QDoubleSpinBox, QGridLayout, QLabel, QPushButton

from hmi.application.buoyancy_feedback import CHAMBER_NAMES, DEMO_CALIBRATIONS
from hmi.simulation.device_telemetry import DeviceTelemetry
from hmi.ui.theme.typography import register_fonts, sheet
from hmi.ui.theme.widget_styles import polish_text_faces


class BuoyancySimulator(QDialog):
    def __init__(self, state, *, telemetry=None):
        super().__init__()
        self.setWindowTitle("模拟艇端 · 浮力遥测")
        self.setMinimumWidth(390)
        register_fonts()
        theme = Path(__file__).resolve().parents[1] / "theme" / "console.qss"
        self.setStyleSheet(sheet(theme.read_text(encoding="utf-8"), 1600) + """
            QDialog { background-color: #0a1628; }
            QDoubleSpinBox { background-color: #111f36; padding: 3px; }
            QPushButton { min-height: 27px; }
        """)
        self.telemetry = telemetry if telemetry is not None else DeviceTelemetry(self, state)
        self.inputs = {}
        layout = QGridLayout(self)
        layout.addWidget(QLabel("输入模拟艇端测得的水腔体积（示例量程 0–1000 mL）"), 0, 0, 1, 3)
        for row, (chamber, title) in enumerate(CHAMBER_NAMES.items(), start=1):
            layout.addWidget(QLabel(f"{title}水腔"), row, 0)
            field = QDoubleSpinBox()
            points = DEMO_CALIBRATIONS[chamber].points
            field.setRange(points[0][0], points[-1][0])
            field.setDecimals(2)
            field.setSuffix(" mL")
            field.setValue(650 if chamber == "forward" else 350)
            field.setAccessibleName(f"{title}水腔体积")
            layout.addWidget(field, row, 1)
            self.inputs[chamber] = field
            button = QPushButton("发送前缸" if chamber == "forward" else "发送后缸")
            button.clicked.connect(lambda _checked=False, key=chamber: self.send_samples((key,)))
            layout.addWidget(button, row, 2)
        self.status = QLabel("等待发送")
        layout.addWidget(self.status, 3, 0, 1, 2)
        both = QPushButton("发送双缸")
        both.clicked.connect(lambda: self.send_samples(tuple(CHAMBER_NAMES)))
        layout.addWidget(both, 3, 2, alignment=Qt.AlignmentFlag.AlignRight)
        polish_text_faces(self)

    def send_samples(self, chambers):
        values = {f'volume_{chamber}': self.inputs[chamber].value() for chamber in chambers}
        result = self.telemetry.send(values)
        messages = []
        for chamber in chambers:
            volume = self.inputs[chamber].value()
            applied = f'volume_{chamber}' in result['accepted']
            title = CHAMBER_NAMES[chamber]
            messages.append(f"{title} {volume:g} mL" if applied else f"{title}未更新")
        self.status.setText(" · ".join(messages))
