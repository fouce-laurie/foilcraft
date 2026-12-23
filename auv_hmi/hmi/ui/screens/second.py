"""第二屏。一次性预指令、按组互斥及参数读写。"""

from functools import partial

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QComboBox, QLabel, QLayout, QLineEdit, QPushButton, QScrollArea, QWidget

from hmi.application.console_state import ConsoleState
from hmi.application.tuning_device import request_reply
from hmi.simulation.tuning_device import SimulatedTuningDevice
from hmi.protocol.frame_decoder import SERVO_NAMES, SERVO_UI_SLOTS
from hmi.protocol.parameters import SWITCHES
from hmi.ui.components.action_highlight import set_action_highlight
from hmi.ui.components.console_chrome import StatusLamp
from hmi.ui.components.parameter_layout import ParameterLayout
from hmi.ui.components.tech_panel import TechCanvas, TechGroupPanel
from hmi.ui.components.trend_board import TrendBoard
from hmi.ui.components.tuning_parameters import TuningParameters, parameter_inputs
from hmi.ui.console_window import load_console


POWER_DEVICES = (
    "Ins", "Dvl", "FrontDrive", "RearDrive", "FrontServoDrive", "RearServoDrive",
    "Propulsor1", "Propulsor2",
)
SWITCH_GROUPS = (
    ("btnStartMission", "btnEndMission"),
    ("btnEnableBoundaryProtection", "btnDisableBoundaryProtection"),
    ("btnEnableManualControl", "btnDisableManualControl"),
    ("btnRaiseMast", "btnLowerMast"),
    ("btnCleanData",),
    ("btnEmergencySurface",),
    *((f"btn{device}PowerOn", f"btn{device}PowerOff") for device in POWER_DEVICES),
)
PARAMETER_GROUPS = (
    "Drainage", "Buoyancy", "Deployment", "DepthProtection", "TimeoutProtection",
    "AttitudeProtection", "ServoAngles", "Depth", "Heading", "Speed",
    "PropulsorSpeed", "NavigationMode", "ConfigurationChange", "DriveMode", "Controller",
)


def load_window(device=None, *, state=None):
    """加载第二屏。默认使用模拟设备，联调时可注入实现相同接口的设备适配器。"""
    window = load_console("second", (TechCanvas, TechGroupPanel))
    if state is None:
        state = getattr(device, 'state', None) or ConsoleState(window)
    trends = TrendBoard(state, window)
    window.findChild(QLayout, 'trendLayout').addWidget(trends)
    window.findChild(TechCanvas, "centralWidget").bind_panels()
    if device is None:
        device = state.wire_device or SimulatedTuningDevice(window, state=state)
    window.findChild(QLabel, "connectionStatus").setText(device.connection_label)
    wire = state.wire_device
    if wire is not None:
        wire.status_changed.connect(window.findChild(QLabel, "connectionStatus").setText)
        for name, slot in zip(SERVO_NAMES, SERVO_UI_SLOTS):
            window.findChild(QLabel, f'labelServoAnglesServo{slot}').setText(name)
        for group in SWITCH_GROUPS:
            for name in group:
                button = window.findChild(QPushButton, name)
                wire.titles[name] = button.accessibleName() or button.text()
    if isinstance(device, SimulatedTuningDevice):
        for channel in range(1, 5):
            field = window.findChild(QLineEdit, f"editServoAnglesServo{channel}")
            field.setToolTip("第一屏按模拟回报角度转动。模型采用预览轴线，实艇轴线和运动关系待确认。")
        for slot, (_, label) in device.foil_fields.items():
            window.findChild(QLabel, f"labelServoAnglesServo{slot}").setText(label)
            window.findChild(QLineEdit, f"editServoAnglesServo{slot}").setToolTip(
                "模拟器用此字段演练单片水翼反馈。实机的字段对应关系待确认。")
        window.findChild(QLineEdit, "editDeploymentAngle").setToolTip(
            "自动模式：0° 收起，其余为下放角度。新版模型验证范围约 0–47.89°。")
    recent_action = window.findChild(QLabel, "lblRecentAction")
    operation_status = window.findChild(QLabel, "lblOperationStatus")
    transmission_status = window.findChild(QLabel, "lblTransmissionStatus")
    selection_lamp = window.findChild(StatusLamp, "selectionLamp")
    operation_lamp = window.findChild(StatusLamp, "operationLamp")
    transmission_lamp = window.findChild(StatusLamp, "transmissionLamp")
    operation_lamp.set_color("#e1bd72")
    transmission_lamp.set_color("#7292ad")

    def report(title, message, transmission="", *, action="操作反馈", target=None, values=None):
        if state is not None:
            entry = {"操作": title, "说明": message}
            if transmission:
                entry["状态"] = transmission
            if target is not None:
                entry["参数组"] = target
            if values is not None:
                entry["参数"] = dict(values)
            state.record_communication("本地", "操作界面", "上位机", action, entry)
        recent_action.setText(title)
        operation_status.setText(message)
        transmission_status.setText(f"{device.connection_label} · {transmission}" if transmission else "-")
        selection_lamp.set_color("#73d3f3")
        if transmission in {"指令未获确认", "查询失败", "保存失败", "下发未获确认"}:
            color = "#db9371"
        elif transmission == "等待回包":
            color = "#d6b674"
        else:
            color = "#90dea7" if transmission else "#7292ad"
        transmission_lamp.set_color(color)

    request = wire.request if wire is not None else partial(request_reply, window, publish=state.command_exchange.emit)

    prepare_button = window.findChild(QPushButton, "btnPrepareCommand")
    armed = False

    def prepare():
        nonlocal armed
        if not armed:
            armed = True
            set_action_highlight(prepare_button, True)
        report("预指令已就绪", "请选择开关或已装订的组合指令")

    def consume_preparation():
        nonlocal armed
        armed = False
        set_action_highlight(prepare_button, False)

    prepare_button.clicked.connect(prepare)

    def send_combination(editor, _checked=False):
        if not armed:
            report(editor.title, "请先按预指令")
            return
        editor.send_saved(consume_preparation)

    def bind_switch_group(names):
        buttons = [window.findChild(QPushButton, name) for name in names]
        is_mast = names[0] == "btnRaiseMast"
        confirmed = None
        pending = False

        def show_highlight(selected, waiting=False):
            if waiting:
                status = "等待艇端确认"
            elif selected is None:
                status = "状态未知"
            else:
                status = f"已确认 · {selected.text()}"
            for button in buttons:
                if len(buttons) == 2:
                    button.setToolTip(status)
                highlight = button is selected
                if bool(button.property("recentAction")) != highlight:
                    set_action_highlight(button, highlight)

        def send(button, _checked=False):
            nonlocal pending, confirmed
            title = button.accessibleName() or button.text()
            if not armed:
                report(title, "请先按预指令")
                return
            if pending:
                report(title, "该组正在等待艇端确认")
                return
            consume_preparation()
            pending = True
            show_highlight(button, waiting=True)
            report(title, "等待艇端确认", "等待回包")

            def complete(reply):
                nonlocal pending, confirmed
                pending = False
                if not reply.error and len(buttons) == 2 and wire is None:
                    confirmed = button
                show_highlight(confirmed)
                if reply.error:
                    detail = reply.error
                    if len(buttons) == 2 and confirmed is None and names[0] != "btnStartMission":
                        detail += "，状态未知"
                    report(title, detail, "指令未获确认")
                elif wire is not None:
                    report(title, "艇端已回报该功能码", "已响应")
                elif is_mast:
                    report(title, "指令已受理，等待桅杆完成回报", "已受理")
                else:
                    report(title, "模拟艇端已回报该功能码", "已响应")

            request(lambda done: device.submit_switch(button.objectName(), done), complete, command_title=title,
                    command_code=SWITCHES[button.objectName().removeprefix("btn")])

        for button in buttons:
            if isinstance(device, SimulatedTuningDevice):
                device.switch_labels[button.objectName()] = button.accessibleName() or button.text()
            button.clicked.connect(partial(send, button))
        if is_mast and state is not None:
            def on_mast_position(part, value, _source):
                expected = buttons[0] if value == 1 else buttons[1] if value == 0 else None
                if part != "mast" or expected is None:
                    return
                title = expected.accessibleName() or expected.text()
                if recent_action.text() == title and not pending:
                    report(title, "桅杆已升起" if value == 1 else "桅杆已放下", "位置已确认")

            state.part_changed.connect(on_mast_position)
        show_highlight(None)

    for names in SWITCH_GROUPS:
        bind_switch_group(names)

    function_box = window.findChild(QComboBox, "comboControllerFunction")
    page_box = window.findChild(QComboBox, "comboControllerPage")
    for selector, options in ((function_box, device.controller_functions), (page_box, device.controller_pages)):
        selector.clear()
        selector.addItems(options)
        selector.setCurrentIndex(-1)

    for key in PARAMETER_GROUPS:
        selectors = (function_box, page_box) if key == "Controller" else ()
        send_button = window.findChild(QPushButton, f"btn{key}Send") if not selectors else None
        layout_name = "controllerFields" if selectors else f"params{key}"
        layout = window.findChild(QLayout, layout_name)
        inputs = (field for field in parameter_inputs(layout) if field not in selectors)
        editor = TuningParameters(
            window, device, key, inputs, window.findChild(QPushButton, f"btn{key}Query"),
            window.findChild(QPushButton, f"btn{key}Set"), report, selectors, request=request, send_button=send_button,
        )
        if send_button is not None:
            if wire is not None:
                wire.titles[key] = editor.title
            elif not isinstance(device, SimulatedTuningDevice):
                editor.confirmed.connect(trends.data.confirmed)
            send_button.clicked.connect(partial(send_combination, editor))
        if isinstance(device, SimulatedTuningDevice):
            device.register_defaults(key, editor.defaults())
    sheet = window.findChild(QWidget, 'controllerGroup')
    body = window.findChild(QWidget, 'controllerBody')
    context = window.findChild(QLabel, 'controllerContext')
    fold = window.findChild(QPushButton, 'btnControllerFold')
    scroll = window.findChild(QScrollArea, 'commandScroll')

    entry = window.findChild(QPushButton, 'btnControllerPanel')

    def position_sheet():
        scroll.verticalScrollBar().setValue(sheet.y() if fold.isChecked() else 0)

    def show_controller(expanded):
        valid = all(box.currentIndex() >= 0 for box in (function_box, page_box))
        expanded = bool(expanded and valid)
        sheet.setVisible(valid)
        body.setVisible(expanded)
        action = '收起' if expanded else '展开'
        fold.setText(action + (' ∧' if expanded else ' ∨'))
        fold.setAccessibleName(action + '控制器参数配置')
        fold.setChecked(expanded)
        entry.setAccessibleName(action + '控制器参数配置')
        if valid:
            caption = f'{function_box.currentText()} · {page_box.currentText()}'
            context.setText(caption)
            context.setToolTip(caption)
        QTimer.singleShot(0, scroll, position_sheet)
        return valid

    def toggle_sheet():
        if not show_controller(not fold.isChecked()):
            report('控制器参数配置', '请选择功能和页数')

    fold.clicked.connect(show_controller)
    entry.clicked.connect(toggle_sheet)
    for selector in (function_box, page_box):
        selector.currentIndexChanged.connect(lambda _: show_controller(True))
    ParameterLayout(window)
    return window
