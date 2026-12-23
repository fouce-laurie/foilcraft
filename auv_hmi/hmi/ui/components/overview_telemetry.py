"""Render validated overview telemetry on the first screen."""

from PySide6.QtCore import QObject, QPointF, Qt, Slot
from PySide6.QtGui import QBrush, QColor, QPainter, QPalette, QPen
from PySide6.QtWidgets import QLabel, QPlainTextEdit, QStyle, QStyleOptionViewItem, QTableWidget, QTableWidgetItem

from hmi.application.wire_echo import code_text
from hmi.ui.theme.color_config import battery_color
from hmi.ui.theme.typography import TableTypography, telemetry_html
from hmi.ui.components.instruments import AttitudeIndicator, MeterBar, RpmGauge, VehicleDiagram
from hmi.ui.components.mode_indicator import ModeIndicator


READOUTS = {
    "longitude": ("Longitude", "°", 6), "latitude": ("Latitude", "°", 6), "speed": ("Speed", "kn", 2),
    "angular_x": ("AngularX", "rad/s", 3), "angular_y": ("AngularY", "rad/s", 3),
    "angular_z": ("AngularZ", "rad/s", 3), "depth": ("SafetyDepth", "m", 2),
    "pitch_limit": ("SafetyPitch", "°", 2), "roll_limit": ("SafetyRoll", "°", 2),
    "timeout": ("SafetyTimeout", "s", 2), "emergency_stop": ("SafetyStop", "", 0),
    "emergency_release": ("SafetyRelease", "", 0),
}


def measure(value, unit, decimals=2):
    if value is None:
        return "-"
    if isinstance(value, str):
        display = value
    else:
        display = f"{value:.{decimals}f}".rstrip("0").rstrip(".") if decimals else f"{value:.0f}"
        if display == "-0":
            display = "0"
    return f"{display} {unit}".strip()


SYSTEM_KEYS = ('navigation', 'energy', 'mechanics', 'emergency')


class SystemStatusValue(QLabel):
    DOT_RADIUS = 4
    TEXT_GAP = 6
    SEVERITIES = {
        '正常': 'normal', '已连接': 'normal', '告警': 'warning', '-': 'pending',
        '等待操作': 'pending', '未连接': 'unknown', '故障': 'fault', '异常': 'fault',
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setContentsMargins(2 * self.DOT_RADIUS + self.TEXT_GAP + 1, 0, 10, 0)

    def set_status(self, text, severity=None):
        text = text or '-'
        self.setText(text)
        if severity is None:
            severity = self.SEVERITIES.get(text, 'unknown')
        if self.property('systemSeverity') != severity:
            self.setProperty('systemSeverity', severity)
            self.style().unpolish(self)
            self.style().polish(self)
            self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.text():
            return
        # Anchor the dot to the aligned text. Width and source suffixes change live.
        text_box = self.style().itemTextRect(self.fontMetrics(), self.contentsRect(), self.alignment(),
                                             self.isEnabled(), self.text())
        dot_x = text_box.left() - self.TEXT_GAP - self.DOT_RADIUS
        ink = self.palette().color(QPalette.ColorRole.WindowText)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QPen(ink.lighter(115), .8))
            painter.setBrush(ink)
            painter.drawEllipse(QPointF(dot_x, self.contentsRect().center().y() + .5),
                                self.DOT_RADIUS, self.DOT_RADIUS)


_SUCCESS = "#48ed60"
_WAITING = "#ffdb46"
_ERROR = "#ff5360"
_STATUS_INK = {
    "已确认": _SUCCESS, "已回报": _SUCCESS, "执行成功": _SUCCESS, "切换成功": _SUCCESS,
    "已响应": _SUCCESS, "无响应": _WAITING, "回报归属待定": _WAITING,
    "已响应 · 参数不一致": _ERROR, "连接已断开": _ERROR, "等待回包": _WAITING, "等待应答": _WAITING, "等待回报": _WAITING,
    "发送失败": _ERROR, "执行失败": _ERROR, "超时": _ERROR, "等待回包超时": _ERROR,
}


def set_exchange_status(item, text, *, failed=None):
    item.setText(text)
    item.setToolTip(text)
    color = _STATUS_INK.get(text) if failed is None else (_ERROR if failed else _SUCCESS)
    item.setData(Qt.ItemDataRole.ForegroundRole, QBrush(QColor(color)) if color else None)


class ExchangeLogTypography(TableTypography):
    def paint(self, painter, option, index):
        ink = index.data(Qt.ItemDataRole.ForegroundRole)
        if ink is None or not option.state & QStyle.StateFlag.State_Selected:
            super().paint(painter, option, index)
            return

        # QSS 统一指定了选中文字色。仍由原样式绘制选中背景与焦点，仅单独绘制状态文字。
        cell = QStyleOptionViewItem(option)
        self.initStyleOption(cell, index)
        style = cell.widget.style()
        bounds = style.subElementRect(QStyle.SubElement.SE_ItemViewItemText, cell, cell.widget)
        margin = style.pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin, cell, cell.widget) + 1
        bounds.adjust(margin, 0, -margin, 0)
        label = cell.fontMetrics.elidedText(cell.text, cell.textElideMode, bounds.width())
        cell.text = ""
        style.drawControl(QStyle.ControlElement.CE_ItemViewItem, cell, painter, cell.widget)
        painter.save()
        painter.setFont(cell.font)
        painter.setPen(ink.color())
        painter.drawText(bounds, cell.displayAlignment, label)
        painter.restore()


class OverviewTelemetry(QObject):
    def __init__(self, window, state):
        super().__init__(window)
        self.window = window
        self.state = state
        self.mode_indicator = window.findChild(ModeIndicator, "headerModePanel")
        self.attitude = window.findChild(AttitudeIndicator, "attitude")
        self.diagram = window.findChild(VehicleDiagram, "vehicleDiagram")
        self.table = window.findChild(QTableWidget, "exchangeLog")
        self.message = window.findChild(QPlainTextEdit, "overviewMessages")
        self.message.document().setDocumentMargin(0)
        self.footer = self.label("overviewFooter")
        self.waiting_message = self.message.toPlainText()
        self.waiting_footer = self.footer.text()
        self.command_rows = {}
        self.system_status = {key: self.label(f'lblStatus{key.title()}') for key in SYSTEM_KEYS}
        for label in self.system_status.values():
            label.set_status(label.text())
        state.overview_changed.connect(self.update_readings)
        state.command_exchange.connect(self.record_exchange)
        if state.overview:
            self.update_readings(state.overview, state.overview_source)

    def label(self, name):
        return self.window.findChild(QLabel, name)

    @Slot(object, str)
    def update_readings(self, update, source):
        values = self.state.overview
        if self.footer.text() == self.waiting_footer:
            self.footer.setText("已接收模拟遥测" if source == "模拟" else "已接收艇端遥测")
        if "message" not in update and self.message.toPlainText() == self.waiting_message:
            self.message.setPlainText("已接收模拟遥测" if source == "模拟" else "已接收艇端遥测")
        for key in READOUTS.keys() & update.keys():
            suffix, unit, decimals = READOUTS[key]
            value = values[key] * 3600 / 1852 if key == "speed" and values[key] is not None else values[key]
            self.label(f"lbl{suffix}").setText(measure(value, unit, decimals))
        if "mode" in update:
            self.mode_indicator.set_reading(values["mode"])
        if update.keys() & {"pitch", "roll", "heading"}:
            self.attitude.set_attitude(values.get("pitch"), values.get("roll"))
            self.label("attitudeHeading").setText(telemetry_html("航向 " + measure(values.get("heading"), "°", 1)))
            self.attitude.setToolTip("\n".join(f"{caption} {measure(values.get(key), '°', 2)}"
                                             for key, caption in (("heading", "航向"), ("pitch", "俯仰"), ("roll", "横滚"))))
        for key, widget in (("rpm_front", "rpmFront"), ("rpm_rear", "rpmRear")):
            if key in update:
                self.window.findChild(RpmGauge, widget).set_rpm(values[key])
                self.label(f"{widget}Value").setText(measure(values[key], "r/min", 0))
        if "propulsor_temp" in update:
            self.label("lblPropulsorTemp").setText(telemetry_html("推进器温度　" + measure(values["propulsor_temp"], "°C", 1)))
        for key in ("control", "power"):
            if f"{key}_soc" in update:
                value = values[f"{key}_soc"]
                bar = self.window.findChild(MeterBar, f"{key}Battery")
                bar.set_level(value)
                color = battery_color(bar.level)
                percentage = "-" if bar.level is None else measure(bar.level, "", 1) + "%"
                # A reading just below a threshold must stay distinguishable after rounding.
                if bar.level is not None and battery_color(round(bar.level, 1)) != color:
                    percentage = "<" + percentage
                # Both views read the same normalized sample, including an invalid/missing reading.
                label = self.label(f"{key}BatteryPercent")
                label.setText(percentage)
                style = f'color: {color};'
                if label.styleSheet() != style:
                    label.setStyleSheet(style)
                bar.setToolTip("电量 " + percentage)
            for field, suffix, caption, unit in (("amps", "Current", "电流", "A"), ("volts", "Voltage", "电压", "V")):
                if f"{key}_{field}" in update:
                    self.label(f"{key}Battery{suffix}").setText(
                        telemetry_html(f"{caption}　" + measure(values[f"{key}_{field}"], unit)))
        for key, label in self.system_status.items():
            if key in update:
                label.set_status(values[key])
        if "message" in update:
            self.message.setPlainText(("[模拟] " if source == "模拟" else "") + values["message"])
        if any(key.endswith(("_wave", "_level", "_current", "_power")) or key in ("servo_9", "servo_10", "pump_level_raw") for key in update):
            def tag(key, unit):
                return measure(values[key], unit) if key in values else None

            def pair(first, second, first_unit, second_unit, decimals=2):
                first_value, second_value = values.get(first), values.get(second)
                if first_value is None and second_value is None:
                    return None
                return f"{measure(first_value, first_unit, decimals)} / {measure(second_value, second_unit, decimals)}"

            def level(side):
                metres = values.get(f"{side}_level")
                return measure(None if metres is None else metres * 1000, "mm")

            auxiliary = pair("servo_9", "servo_10", "°", "°", 1)
            # The protocol sends one shared level in millimetres. UI demo levels are in metres.
            if "pump_level_raw" in values:
                shared_level = measure(values["pump_level_raw"], "mm", 0)
                levels = shared_level, shared_level
            else:
                levels = level("forward"), level("aft")
            self.state.publish_vehicle_readings((tag("forward_wave", "m"), tag("aft_wave", "m"),
                                                 pair("forward_current", "forward_power", "A", "W"),
                                                 pair("aft_current", "aft_power", "A", "W"),
                                                 *levels, None, None, auxiliary))

    @Slot(object, str, str)
    def record_exchange(self, exchange, send_status, response):
        if response:
            current = self.command_rows.get(exchange)
            if current is not None:
                row = current.row()
                self.table.item(row, 4).setText(code_text(getattr(exchange, "echo_code", None)))
                set_exchange_status(self.table.item(row, 3), send_status)
                set_exchange_status(self.table.item(row, 5), response, failed=getattr(exchange, "response_failed", None))
                self.table.item(row, 5).setToolTip(getattr(exchange, "detail", "") or response)
            return

        if self.table.rowCount() >= 80:
            last = self.table.rowCount() - 1
            for pending, item in tuple(self.command_rows.items()):
                if item.row() == last:
                    del self.command_rows[pending]
            self.table.removeRow(last)
        self.table.insertRow(0)
        for column, value in enumerate((exchange.time, exchange.title, code_text(getattr(exchange, "sent_code", None)),
                                        send_status, code_text(getattr(exchange, "echo_code", None)), "等待回包")):
            item = QTableWidgetItem(value)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if column in (3, 5):
                set_exchange_status(item, value)
            else:
                item.setToolTip(value)
            self.table.setItem(0, column, item)
        self.command_rows[exchange] = self.table.item(0, 0)
