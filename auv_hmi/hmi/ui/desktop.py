"""普通桌面启动与仿真联调共用的三屏布局。"""
from PySide6.QtCore import Qt
from hmi.ui.screens import first, second, third

SCREENS = {"first": first.load_window, "second": second.load_window, "third": third.load_window}


def create_windows(app, state, device, names, *, initial_route=None):
    displays = app.screens()
    windows = []
    for index, name in enumerate(names):
        options = {"device": device} if name == "second" and device is not None else {}
        if name == 'third' and initial_route is not None:
            options['initial_route'] = initial_route
        window = SCREENS[name](state=state, **options)
        windows.append(window)
        screen = displays[min(index, len(displays) - 1)]
        display = screen.availableGeometry()
        if name == "first":
            # 先预留还原后的窗口位置，再由系统最大化到当前显示器的工作区。
            window.setScreen(screen)
            window.resize(min(1600, display.width() * 9 // 10), min(930, display.height() * 9 // 10))
            window.move(display.center() - window.rect().center())
            window.setWindowState(window.windowState() | Qt.WindowState.WindowMaximized)
            continue
        # 屏幕不足时将窗口错开，仍可以通过任务栏切换。
        window.move(display.topLeft())
        window.adjustSize()
        window.resize(min(1600, display.width()), min(930, display.height()))
        if index >= len(displays):
            window.move(display.x() + 24 * (index - len(displays) + 1),
                        display.y() + 24 * (index - len(displays) + 1))
    return windows
