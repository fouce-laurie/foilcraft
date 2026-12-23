"""第二屏与网页共用的模拟艇端。"""

from PySide6.QtCore import QObject, QTimer

from hmi.application.console_state import ConsoleState
from hmi.application.tuning_device import TuningReply
from hmi.simulation.device_telemetry import DeviceTelemetry, SOURCE
from hmi.simulation.fields import SERVO_LABELS, SERVO_PARTS, command_groups
from hmi.protocol.parameters import GROUP_CODES, SWITCHES, TARGETS
from hmi.simulation.parameter_feedback import CONFIG_FIELDS, command_measurements, feedback_reply


class SimulatedTuningDevice(QObject):
    connection_label = "模拟设备"
    controller_functions = ("模拟功能 A", "模拟功能 B")
    controller_pages = ("第 1 页", "第 2 页")
    reply_delay_ms = 350
    motion_delay_ms = 650
    foil_fields = {i: (SERVO_PARTS[i - 1], SERVO_LABELS[i - 1]) for i in range(5, 9)}

    def __init__(self, parent=None, *, state=None, manual_telemetry=False):
        super().__init__(parent)
        self.state = state if state is not None else ConsoleState(self)
        self.manual_telemetry = manual_telemetry
        self.telemetry = DeviceTelemetry(self, self.state)
        self.commands = command_groups(self.telemetry.limits)
        self.switch_labels = {}
        self._defaults = {group: {f.key: f.example for f in fields}
                          for group, (_, _, fields) in self.commands.items()}
        self._parameters = {}
        self._field_orders = {}

    def register_defaults(self, group, values):
        self._defaults[group] = dict(values)

    @staticmethod
    def _active_fields(group, values):
        result = dict(values)
        if group == 'Deployment':
            if result.get('comboDeploymentMode') == '手动':
                result.pop('editDeploymentAngle', None)
            elif result.get('comboDeploymentMode') == '自动':
                result.pop('comboDeploymentDirection', None)
        return result

    def parameter_snapshot(self):
        return {target[0]: self._active_fields(target[0], values) for target, values in self._parameters.items()
                if len(target) == 1 and target[0] in self.commands}

    def _check(self, group, values):
        if group not in self.commands:
            raise ValueError('未知组合指令')
        if not isinstance(values, dict) or not values:
            raise ValueError('请至少填写一个艇端参数')
        fields = {f.key: f for f in self.commands[group][2]}
        for key, value in values.items():
            if key not in fields:
                raise ValueError(f'未知参数 {key}')
            fields[key].validate(value)
        readings = command_measurements(group, values)
        for key, value in readings.items():
            self.telemetry.validate(key, value)
        return readings

    def _store(self, target, values, order):
        # A delayed command acknowledgement must not replace a more recent browser edit.
        current = self._parameters.setdefault(target, {})
        fresh = {k: v for k, v in values.items() if order >= self._field_orders.get((target, k), 0)}
        current.update(fresh)
        for key in fresh:
            self._field_orders[target, key] = order
        settings = {k: v for k, v in fresh.items() if k in CONFIG_FIELDS.get(target[0], ())}
        if settings:
            self._record('接收', '设备配置回报', {'参数组': target, '参数': settings})
        return fresh

    def set_simulated_parameters(self, group, values):
        self._check(group, values)
        target = (group,)
        self._record('本地', '修改艇端参数', {'参数组': target, '参数': values})
        self._store(target, values, next(self.telemetry.orders))
        self._report_targets(group, values)
        return self.parameter_snapshot()[group]

    def _report_targets(self, group, values):
        fields = TARGETS.get(group, (None, {}))[1]
        sample = {key: values[editor] for editor, key in fields.items() if editor in values}
        if sample:
            self.telemetry.send(sample)

    def query_parameters(self, target, complete):
        self._record('发送', '查询', {'参数组': target})

        def reply():
            group = target[0]
            stored = self._parameters.get(target, {})
            if group == 'Controller':
                result = TuningReply(values=dict(stored), detail='' if stored else '等待该页配置回报')
            else:
                settings = {k: stored[k] for k in CONFIG_FIELDS.get(group, ()) if k in stored}
                result = feedback_reply(group, self.state, settings)
            self._record('接收', '查询回包', {'参数组': target, '参数': result.values, '说明': result.detail})
            complete(result)

        QTimer.singleShot(self.reply_delay_ms, self, reply)

    def save_parameters(self, target, values, complete):
        group = target[0]
        action = '参数装订' if group == 'Controller' else '组合指令'
        values = dict(values)
        order = next(self.telemetry.orders)
        self._record('发送', action, {'参数组': target, '参数': values})

        if hasattr(complete, "echo_update"):
            QTimer.singleShot(40, self, lambda: complete.echo_update(0))

        def accept():
            if group != 'Controller':
                try:
                    self._check(group, values)
                except ValueError as error:
                    self._record('接收', f'{action}拒绝', {'参数组': target, '原因': str(error)})
                    complete(TuningReply(error=str(error)))
                    return
            confirmed = self._active_fields(group, {**self._defaults.get(group, {}),
                                                     **self._parameters.get(target, {}), **values})
            self._record('接收', f'{action}回包', {'参数组': target, '参数': values})
            if complete(TuningReply(values=confirmed, echo_code=GROUP_CODES[group])) is False:
                return
            fresh = self._store(target, values, order)
            if fresh and group != 'Controller' and not self.manual_telemetry:
                self._report_targets(group, fresh)
                readings = command_measurements(group, fresh)
                manual = group == 'Deployment' and fresh.get('comboDeploymentMode') == '手动'
                if not readings:
                    _, title, fields = self.commands[group]
                    details = '、'.join(f'{f.label} {fresh[f.key]}{f.unit}' for f in fields if f.key in fresh)
                    readings['message'] = f'{title} · {details}'
                self.telemetry.schedule(readings, order, self.motion_delay_ms,
                                        cancel=self.telemetry.limits if manual else ())

        QTimer.singleShot(self.reply_delay_ms, self, accept)

    def submit_switch(self, command, complete):
        order = next(self.telemetry.orders)
        self._record('发送', '开关指令', {'指令': command})
        if hasattr(complete, "echo_update"):
            QTimer.singleShot(40, self, lambda: complete.echo_update(0))

        def reply():
            self._record('接收', '开关回包', {'指令': command, '状态': '已受理'})
            if complete(TuningReply(echo_code=SWITCHES[command.removeprefix("btn")])) is False or self.manual_telemetry:
                return
            if command in ('btnRaiseMast', 'btnLowerMast'):
                position = '1' if command == 'btnRaiseMast' else '0'
                self.telemetry.schedule({'mast': position}, order, self.motion_delay_ms, completed=('mast',))
            elif command in self.switch_labels:
                self.telemetry.schedule({'message': self.switch_labels[command] + ' · 已受理'}, order, self.motion_delay_ms)

        QTimer.singleShot(self.reply_delay_ms, self, reply)

    def _record(self, direction, kind, data):
        self.state.record_communication(direction, '模拟链路', SOURCE, kind, data)
