"""One simulated transmitter for command responses, browser edits and periodic samples."""

from itertools import count

from PySide6.QtCore import QObject, QTimer

from hmi.application.buoyancy_feedback import BuoyancyTelemetry
from hmi.application.mechanism_feedback import MechanismFeedback
from hmi.application.mode_telemetry import normalize_mode
from hmi.simulation.fields import SERVO_PARTS, telemetry_groups
from hmi.ui.components.model_view import model_config


SOURCE = "模拟"


def deployment_limits():
    config, _ = model_config()
    parts = config.get("vehicle_v2", {}).get("parts", {})
    return {key: parts.get(key, {}).get("limits", (0, 47.89))
            for key in ("forward_deployment", "aft_deployment")}


class DeviceTelemetry(QObject):
    def __init__(self, parent, state):
        super().__init__(parent)
        self.state = state
        self.limits = deployment_limits()
        self.groups = telemetry_groups(self.limits)
        self.fields = {f.key: f for _, fields in self.groups.values() for f in fields}
        self.values = {}  # Only fields actually reported by the simulator.
        self._sequences = count(1)
        self.orders = count(1)
        self._latest = {}

    def validate(self, key, value):
        if key == "mode":
            return normalize_mode(value)
        if key not in self.fields:
            raise ValueError("未知遥测字段")
        return self.fields[key].validate(value)

    def schedule(self, values, order, delay, *, cancel=(), completed=()):
        # One later manual reading can supersede a single channel of an older command.
        for key in (*values, *cancel):
            self._latest[key] = max(order, self._latest.get(key, 0))

        def report():
            current = {k: v for k, v in values.items() if self._latest[k] == order}
            if current:
                self._publish(current, completed)

        if values:
            QTimer.singleShot(delay, self, report)

    def send(self, values, repeat=(), *, period_s=None):
        if not isinstance(values, dict) or not isinstance(repeat, (tuple, list)) or not (values or repeat):
            raise ValueError("请至少填写一项遥测")
        if any(not isinstance(key, str) or key not in self.fields for key in repeat):
            raise ValueError("无效的周期遥测字段")
        # Read current device values at transmission time, including for a background browser tab.
        frame = {key: self.values[key] for key in repeat if key in self.values}
        errors = {}
        order = next(self.orders)
        for key, value in values.items():
            try:
                frame[key] = self.validate(key, value)
                self._latest[key] = order
            except ValueError as error:
                frame.pop(key, None)
                errors[key] = str(error)
        result = self._publish(frame, period_s=period_s)
        result['errors'].update(errors)
        return result

    def _publish(self, frame, completed=(), *, period_s=None):
        sequence = next(self._sequences)
        valid, errors = {}, {}
        for key, value in frame.items():
            if self.state.overview_field_source(key) == '真实':
                errors[key] = '此项已采用真实遥测'
                continue
            if key.startswith('volume_'):
                sample = BuoyancyTelemetry(key.removeprefix('volume_'), value, sequence, SOURCE)
                if not self.state.report_buoyancy(sample):
                    errors[key] = '水腔遥测未更新，请查看记录'
                    continue
            elif key in (*SERVO_PARTS, *self.limits, 'mast'):
                kind = 'completed' if key in completed else 'position'
                if not self.state.report_mechanism(MechanismFeedback(key, kind, SOURCE, sequence, float(value))):
                    errors[key] = '机构遥测未更新'
                    continue
                if kind == 'completed':
                    self.state.record_communication('接收', '模拟链路', SOURCE, '动作完成',
                                                    {'部件': key, '位置': float(value), '序号': sequence})
            valid[key] = value
        if valid:
            self.values.update(valid)
            self.state.publish_overview(valid, SOURCE, period_s=period_s)
        if valid or errors:
            data = {'序号': sequence, '参数': valid}
            if errors:
                data['忽略'] = errors
            self.state.record_communication('接收', '模拟链路', SOURCE, '综合遥测', data)
        return {'accepted': list(valid), 'errors': errors, 'sequence': sequence}
