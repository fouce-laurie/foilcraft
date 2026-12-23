"""三屏共用的 Designer 表单加载和标题栏时钟。"""

from pathlib import Path

from PySide6.QtCore import QDateTime, QEvent, QObject, QTimer, Qt
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QComboBox, QFrame, QLabel, QScrollArea
from hmi.ui.theme.typography import register_fonts, sheet
from hmi.ui.theme.widget_styles import ComboTextStyle, polish_text_faces

from hmi.ui.components.console_chrome import ConsoleBar, ConsoleCanvas, ConsolePanel, StatusLamp, project_icon


UI_DIR = Path(__file__).resolve().parent


class WindowTypography(QObject):
    """Restyle at size breakpoints, including after moving between monitors."""

    def __init__(self, window, design_width=None):
        super().__init__(window)
        self.window = window
        self.design_width = design_width
        self.source = (UI_DIR / 'theme' / 'console.qss').read_text(encoding='utf-8')
        self.band = None
        self.timer = QTimer(self, singleShot=True, interval=100)
        self.timer.timeout.connect(self.apply)
        if design_width is None:
            window.installEventFilter(self)
        self.apply()

    def apply(self):
        width = self.design_width or self.window.width()
        band = min(1920, max(1536, round(width / 96) * 96))
        if self.band != band:
            self.band = band
            self.window.setStyleSheet(sheet(self.source, band))
            polish_text_faces(self.window)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Resize:
            self.timer.start()
        return super().eventFilter(obj, event)


def load_console(form_name, custom_widgets=(), *, design_width=None):
    """等比画布按设计宽度排字，其余表单随窗口宽度排字并可整页滚动。"""
    register_fonts()
    path = UI_DIR / "forms" / f"{form_name}.ui"
    loader = QUiLoader()
    for widget_type in (ConsoleCanvas, ConsoleBar, ConsolePanel, StatusLamp, *custom_widgets):
        loader.registerCustomWidget(widget_type)
    window = loader.load(str(path))
    if window is None:
        raise RuntimeError(f"无法加载界面 {path}：{loader.errorString()}")
    window.setWindowIcon(project_icon())
    for combo in window.findChildren(QComboBox):
        ComboTextStyle(combo)
    for label in window.findChildren(QLabel):
        name = label.objectName()
        if name.lower().startswith("unit") or name.endswith("Unit"):
            label.setProperty("fontRole", "unit")
        elif name in {"lblSpeed", "lblSafetyDepth", "lblSafetyPitch", "lblSafetyRoll", "lblSafetyTimeout"}:
            label.setProperty("fontRole", "critical")
        elif name in {"lblLongitude", "lblLatitude", "lblAngularX", "lblAngularY", "lblAngularZ"}:
            label.setProperty("fontRole", "number")
    if design_width is None:
        canvas = window.takeCentralWidget()
        scroll = QScrollArea(window)
        scroll.setObjectName('consoleViewport')
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        scroll.setWidget(canvas)
        window.setCentralWidget(scroll)
    window.theme_scale = WindowTypography(window, design_width)
    # Include widgets installed by the screen controller after the Designer form is loaded.
    QTimer.singleShot(0, window, lambda: polish_text_faces(window))

    time_label = window.findChild(QLabel, "lblSystemTime")

    def update_clock():
        time_label.setText(QDateTime.currentDateTime().toString("yyyy-MM-dd  HH:mm:ss"))

    clock = QTimer(window)
    clock.timeout.connect(update_clock)
    clock.start(1000)
    update_clock()
    return window
