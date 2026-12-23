"""Check actual Qt form fonts, ink and rendered text after editing and simulated replies."""

from PySide6.QtCore import QCoreApplication, QEvent, QRect
from PySide6.QtGui import QColor, QFontInfo, QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication, QComboBox, QLabel, QLineEdit, QPushButton, QSpinBox, QWidget,
)

from verify_mission_map import no_map_config, wait_for
from hmi.application.console_state import ConsoleState
from hmi.simulation.tuning_device import SimulatedTuningDevice
from hmi.ui.components.trend_board import TrendBoard
from hmi.ui.screens import first, second, third
from hmi.ui.screens.buoyancy_simulator import BuoyancySimulator
from hmi.ui.theme.color_config import INK
from hmi.ui.theme.typography import FAMILIES, TEXT_STYLES, design_scale


def check_ink(widget, color, role=QPalette.ColorRole.Text):
    group = QPalette.ColorGroup.Active if widget.isEnabled() else QPalette.ColorGroup.Disabled
    actual = widget.palette().color(group, role)
    assert actual == QColor(color), (widget.objectName(), role, actual.name(), color)


def check_face(widget, role):
    family, size, weight = TEXT_STYLES[role]
    size = round(size * design_scale(widget.window().theme_scale.band))
    font = widget.font()
    pixels = QFontInfo(font).pixelSize() if isinstance(widget, QComboBox) else font.pixelSize()
    assert (font.family(), pixels, font.weight()) == (FAMILIES[family], size, weight), (
        widget.objectName(), role, font.toString())
    if family == 'cn' and font.family() == 'MiSans':
        assert QFontInfo(font).styleName() == {400:'Regular', 500:'Medium', 600:'Semibold', 700:'Bold'}[weight]


def check_pixels(widget, color, area=None):
    # Test glyph pixels as well as the palette: the native combo style can use a different ink.
    pixmap = widget.grab(area or widget.rect())
    image = pixmap.toImage()
    target = QColor(color).getRgb()[:3]
    for y in range(image.height()):
        for x in range(image.width()):
            pixel = image.pixelColor(x, y).getRgb()[:3]
            if max(abs(a-b) for a,b in zip(target, pixel)) < 14:
                return
    raise AssertionError((widget.objectName(), 'no rendered text in', color))


@no_map_config()
def verify():
    state = ConsoleState()
    device = SimulatedTuningDevice(state, state=state)
    w = second.load_window(device, state=state)
    mission = third.load_window(state=state)
    overview = first.load_window(state=state)
    simulator = BuoyancySimulator(state)
    try:
        for win in (overview, mission, w):
            win.resize(1920, 1080)
            win.show()
        QTest.qWait(250)
        for win in (overview, mission, w):
            title = win.findChild(QLabel, 'pageTitle')
            check_face(title, 'system')
            check_ink(title, INK.button)
        for group, role in [('taskGroup','task'), ('powerGroup','power_button')]:
            box = w.findChild(QWidget, group)
            for button in box.findChildren(QPushButton):
                check_face(button, role)
                check_ink(button, INK.emergency if button.objectName() == 'btnEmergencySurface' else INK.button)
        for label in w.findChild(QWidget, 'powerGroup').findChildren(QLabel):
            check_face(label, 'device')
            check_ink(label, INK.device)
        for label in w.findChild(QWidget, 'commandsPanel').findChildren(QLabel):
            if label.property('fontRole') == 'unit':
                check_face(label, 'unit')
                check_ink(label, INK.unit)
            elif label.objectName().startswith('label'):
                check_face(label, 'parameter')
                check_ink(label, INK.parameter)
        for field in w.findChildren(QLineEdit) + mission.findChildren(QLineEdit):
            check_face(field, 'input')
            check_ink(field, INK.data)
            check_ink(field, INK.placeholder, QPalette.ColorRole.PlaceholderText)
        edits = w.findChildren(QLineEdit)
        choices = w.findChildren(QComboBox)
        for combo in choices + mission.findChildren(QComboBox):
            check_face(combo, 'input')
            combo.grab()
            check_ink(combo, INK.placeholder if combo.currentIndex() < 0 and combo.placeholderText() else INK.data,
                      QPalette.ColorRole.ButtonText)
        mode = w.findChild(QComboBox, 'comboDrainageDirection')
        area = QRect(5, 2, mode.width()-23, mode.height()-4)
        check_pixels(mode, INK.placeholder, area)
        w.findChild(QPushButton, 'btnDrainageSet').click()
        mode.setCurrentIndex(0)
        check_pixels(mode, INK.data, area)
        mode.showPopup()
        check_ink(mode.view(), INK.button)
        mode.hidePopup()
        transition = w.findChild(QComboBox, 'comboConfigurationChangeTransition')
        before = transition.geometry()
        transition.setCurrentIndex(1)
        check_pixels(transition, INK.data, QRect(transition.width()-29, 2, 9, transition.height()-4))
        assert transition.geometry() == before
        depth = w.findChild(QLineEdit, 'editDepthSetpoint')
        check_pixels(depth, INK.placeholder)
        w.findChild(QPushButton, 'btnDepthSet').click()
        depth.setFocus()
        QTest.keyClicks(depth, '12.25')
        check_pixels(depth, INK.data)
        depth.selectAll()
        check_ink(depth, INK.data, QPalette.ColorRole.HighlightedText)
        depth.deselect()
        w.findChild(QPushButton, 'btnDepthSet').click()
        device.telemetry.send({'depth': 0, 'pid_thrust': 18.6})
        w.findChild(QPushButton, 'btnDepthQuery').click()
        wait_for(lambda: depth.isReadOnly() and depth.text() in ('0','0.0','0.00'), 'telemetry zero')
        check_pixels(depth, INK.data)
        board = w.findChild(TrendBoard)
        board.data.confirmed('Depth', {'editDepthSetpoint': 12.25})
        check_pixels(board.cards[2], INK.data, QRect(100, 1, board.cards[2].width()-110, 22))
        check_pixels(board.cards[2], INK.target, QRect(board.cards[2].width()-51, 1, 45, 22))
        readout = board.pid_panel.readouts['pid_thrust']
        check_face(readout, 'live')
        assert 'bold' in QFontInfo(readout.font()).styleName().lower()
        check_pixels(readout, INK.data)
        check_face(w.findChild(QLabel, 'lblOperationStatus'), 'log')
        for part in ('Function', 'Page'):
            w.findChild(QComboBox, 'comboController'+part).setCurrentIndex(0)
        w.findChild(QPushButton, 'btnControllerSet').click()
        for i in range(1, 14):
            field = w.findChild(QLineEdit, f'editControllerParameter{i}')
            field.setText(str(i))
            check_pixels(field, INK.data)
        integer = QSpinBox(simulator)
        integer.setValue(15)
        for spin in (integer, *simulator.inputs.values()):
            spin.ensurePolished()
            spin.findChild(QLineEdit).ensurePolished()
            check_ink(spin, INK.data)
            check_ink(spin.findChild(QLineEdit), INK.data)
            check_pixels(spin, INK.data)
        print(f'PASS three Qt screens; {len(edits)} second-screen lines, {len(choices)} combos, spin boxes, '
              'role fonts, real glyphs, empty selections, query feedback, target legend and PID values')
    finally:
        for window in (simulator, overview, mission, w):
            window.close()
            window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


if __name__ == '__main__':
    app = QApplication([])
    verify()
