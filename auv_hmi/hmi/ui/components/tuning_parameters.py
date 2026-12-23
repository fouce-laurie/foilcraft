"""第二屏单组参数的查询、装订和下发流程。"""

from math import isfinite

from hmi.protocol.parameters import GROUP_CODES

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QComboBox, QLabel, QLineEdit, QStackedWidget


def parameter_inputs(layout):
    for index in range(layout.count()):
        item = layout.itemAt(index)
        widget = item.widget()
        if item.layout() is not None:
            yield from parameter_inputs(item.layout())
        elif isinstance(widget, (QLineEdit, QComboBox)):
            yield widget
        elif isinstance(widget, QStackedWidget):
            for page in range(widget.count()):
                yield from parameter_inputs(widget.widget(page).layout())


class TuningParameters(QObject):
    confirmed = Signal(str, object)

    def __init__(self, window, device, key, inputs, query_button, save_button, report, selectors=(),
                 *, request, send_button=None):
        super().__init__(window)
        self.window = window
        self.device = device
        self.request = request
        self.key = key
        self.inputs = tuple(inputs)
        self.query_button = query_button
        self.save_button = save_button
        self.edit_button_text = save_button.text()
        self.send_button = send_button
        if send_button is not None:
            for button in (query_button, save_button):
                button.setProperty('parameterAction', True)
                button.style().polish(button)
        self.report = report
        self.selectors = selectors
        self.title = query_button.accessibleName().split(" · ", 1)[0]
        self.editing = False
        self.saving = False
        self.querying = False
        self.sending = False
        self.saved_values = None
        self.revision = 0
        for selector in self.selectors:
            selector.currentIndexChanged.connect(self._change_target)
        query_button.clicked.connect(self.query)
        save_button.clicked.connect(self.edit_or_save)
        self._update_controls()

    def defaults(self):
        return {field.objectName(): field.itemText(0) if isinstance(field, QComboBox) else 0
                for field in self.inputs}

    def _target(self):
        if any(selector.currentIndex() < 0 for selector in self.selectors):
            self.report(self.title, "请先选择控制器功能和页数")
            return None
        return (self.key, *(selector.currentText() for selector in self.selectors))

    def _action_title(self, target, action):
        return " · ".join((self.title, *target[1:], action))

    def _change_target(self, _index):
        self.revision += 1
        self._show_values({})
        self.report(self.title, "已切换参数页，请查询")

    def _update_controls(self):
        reading_live = self.send_button is not None and self.querying
        writable = self.editing and not (self.saving or reading_live)
        for field in self.inputs:
            if isinstance(field, QLineEdit):
                field.setReadOnly(not writable)
            else:
                field.setEnabled(writable)
        for selector in self.selectors:
            selector.setEnabled(not self.editing)
        self.query_button.setEnabled(not (self.querying or self.saving or self.sending))
        self.save_button.setEnabled(not (self.saving or self.sending or reading_live))
        action = "保存中" if self.saving else "保存" if self.editing else self.edit_button_text
        self.save_button.setText(action)
        self.save_button.setAccessibleName(f"{self.title} · {self.save_button.text()}")
        if self.send_button is not None:
            self.send_button.setEnabled(not self.sending)
            if self.send_button.property('editingRow') != self.editing:
                self.send_button.setProperty('editingRow', self.editing)
                self.send_button.style().unpolish(self.send_button)
                self.send_button.style().polish(self.send_button)
                self.send_button.update()

    def caption(self, name):
        label_name = "label" + name.removeprefix("edit").removeprefix("combo")
        label = self.window.findChild(QLabel, label_name)
        return label.text().strip() if label else self.title

    def _show_values(self, values, fields=None):
        for field in self.inputs if fields is None else fields:
            value = values.get(field.objectName())
            if isinstance(field, QLineEdit):
                field.setText("" if value is None else format(value, ".12g") if isinstance(value, float) else str(value))
            else:
                field.setCurrentIndex(-1 if value is None else field.findText(str(value)))

    def _is_blank(self, field):
        if isinstance(field, QLineEdit):
            return not field.text().strip()
        return field.currentIndex() < 0

    def _read_edited_values(self):
        values = {}
        for field in self.inputs:
            name = field.objectName()
            # 收放系统只提交当前模式的参数，另一页的输入保留。
            page = field.parentWidget()
            stack = page.parentWidget()
            if isinstance(stack, QStackedWidget) and page is not stack.currentWidget():
                continue
            caption = self.caption(name)
            if isinstance(field, QComboBox):
                if field.currentIndex() < 0:
                    raise ValueError(f"请选择{caption}的选项")
                values[name] = field.currentText()
                continue

            try:
                value = float(field.text())
            except ValueError:
                raise ValueError(f"请输入有效的{caption}数值") from None
            if not isfinite(value):
                raise ValueError(f"请输入有限的{caption}数值")
            if (name == "editNavigationModeLongitude" and not -180 <= value <= 180
                    or name == "editNavigationModeLatitude" and not -90 <= value <= 90):
                raise ValueError(f"{caption}超出经纬度范围")
            values[name] = value
        return values

    def query(self):
        if self.querying or self.saving or self.sending:
            return
        target = self._target()
        if target is None:
            return
        revision = self.revision
        focus_anchor = None
        if self.send_button is not None and self.query_button.hasFocus():
            # Disabling the query button would otherwise focus the next send command.
            focus_anchor = next((f for f in self.inputs if isinstance(f, QLineEdit) and f.isVisible() and f.isReadOnly()),
                                self.query_button.parentWidget())
            focus_anchor.setFocus(Qt.FocusReason.OtherFocusReason)
        blank_fields = [field for field in self.inputs if self._is_blank(field)] if self.editing else []
        self.querying = True
        self._update_controls()
        self.report(self.title, "查询中", "等待回包")

        def complete(reply):
            self.querying = False
            self._update_controls()
            error = reply.error or ("回包缺少参数" if reply.values is None else "")
            if revision != self.revision:
                return error
            if focus_anchor is not None and focus_anchor.hasFocus():
                self.query_button.setFocus(Qt.FocusReason.OtherFocusReason)
            if error:
                if self.send_button is not None and not self.editing:
                    self._show_values({})
                self.report(self.title, error, "查询失败")
                return error
            if self.send_button is not None:
                self._show_values(reply.values)
                message = getattr(reply, 'detail', '') or ('已回填最新遥测' if reply.values else '等待该组遥测')
                self.report(self.title, message, "查询完成")
                return
            if not reply.values and getattr(reply, 'detail', ''):
                if not self.editing:
                    self._show_values({})
                self.report(self.title, reply.detail, "查询完成")
                return
            if self.editing:
                # 查询期间填入的内容和用户主动清空的已有值都留在编辑区。
                fillable = [
                    field for field in blank_fields
                    if self._is_blank(field) and reply.values.get(field.objectName()) is not None
                ]
                self._show_values(reply.values, fillable)
                message = "已回填空白项，保留编辑值" if fillable else "已保留正在编辑的参数"
                self.report(self.title, message, "查询完成")
                return
            self._show_values(reply.values)
            self.report(self.title, "已回填参数", "查询完成")

        self.request(lambda done: self.device.query_parameters(target, done), complete)

    def edit_or_save(self):
        if self.saving or self.sending:
            return
        target = self._target()
        if target is None:
            return
        if not self.editing:
            self.revision += 1
            self.editing = True
            self._update_controls()
            if self.saved_values is not None:
                self._show_values(self.saved_values)
            if self.send_button is not None:
                first = next((field for field in self.inputs if field.isVisible()), None)
                if first is not None:
                    first.setFocus(Qt.FocusReason.OtherFocusReason)
            self.report(self.title, "可修改参数，完成后点击保存", action="编辑", target=target)
            return

        try:
            values = self._read_edited_values()
        except ValueError as error:
            self.report(self.title, str(error))
            return
        self.revision += 1
        if self.send_button is not None:
            # 组合指令的保存只留存当前行的参数，等操作者点击该行名称再提交。
            self.saved_values = values
            self.editing = False
            self._update_controls()
            self.report(self.title, "已保存，按预指令后点击本行名称下发", action="本地保存", target=target, values=values)
            return
        self.saving = True
        self._update_controls()
        self.report(self.title, "保存中", "等待回包")

        def complete(reply):
            self.saving = False
            if reply.error or reply.values is None or not values.keys() <= reply.values.keys():
                self._update_controls()
                error = reply.error or "回包缺少确认值"
                self.report(self.title, error, "保存失败")
                return error
            self.editing = False
            self._show_values(reply.values)
            self._update_controls()
            self.report(self.title, "可再次装订", "保存成功")

        self.request(lambda done: self.device.save_parameters(target, values, done), complete,
                     command_title=self._action_title(target, "装订"), command_code=GROUP_CODES[self.key])

    def send_saved(self, consume_preparation):
        if self.sending:
            return
        if self.editing or self.saved_values is None:
            self.report(self.title, "请先编辑并保存本行参数")
            return
        if self.querying:
            self.report(self.title, "请等待本行查询完成")
            return

        target = self._target()
        submitted = dict(self.saved_values)
        self.sending = True
        self._show_values(self.saved_values)
        consume_preparation()
        self._update_controls()
        self.report(self.title, "等待艇端确认", "等待回包")

        def complete(reply):
            self.sending = False
            self._update_controls()
            if reply.error:
                self.report(self.title, reply.error, "下发未获确认")
            else:
                self.confirmed.emit(self.key, reply.values or submitted)
                self.report(self.title, "艇端已确认接收", "下发已确认")

        self.request(lambda done: self.device.save_parameters(target, submitted, done), complete,
                     command_title=self.title, command_code=GROUP_CODES[self.key])
