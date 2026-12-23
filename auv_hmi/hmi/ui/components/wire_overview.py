"""First-screen readouts for V1.1 bytes without an engineering calibration."""

from PySide6.QtWidgets import QLabel

from hmi.protocol.frame_decoder import T1, T2, telemetry_span
from .buoyancy_section import BuoyancySection
from .instruments import VehicleDiagram


RAW_LABELS = {T1: {'speed': 'lblSpeed', 'depth': 'lblSafetyDepth', 'heading': 'attitudeHeading',
                   'rpm_front': 'rpmFrontValue', 'rpm_rear': 'rpmRearValue'},
              T2: {f'angular_{axis}': f'lblAngular{axis.upper()}' for axis in 'xyz'}}
LIMITS = {0x25: (('editTimeoutProtectionThreshold', 'lblSafetyTimeout', 's'),),
          0x26: (('editAttitudeProtectionPitch', 'lblSafetyPitch', '°'),
                 ('editAttitudeProtectionRoll', 'lblSafetyRoll', '°'))}


def install_wire_overview(window, device):
    diagram = window.findChild(VehicleDiagram, 'vehicleDiagram')
    diagram.set_hidden_callouts(('forward_wave', 'aft_wave'))
    window.findChild(QLabel, 'lblPropulsorTemp').hide()
    callouts = {}
    labels = {key: window.findChild(QLabel, widget) for names in RAW_LABELS.values() for key, widget in names.items()}
    chambers = {side: window.findChild(BuoyancySection, side + 'Buoyancy') for side in ('forward', 'aft')}

    def reset():
        callouts.clear()
        for part in ('forward_deployment', 'aft_deployment'):
            if part not in device.state.parts:
                callouts[part] = '-'
        diagram.set_wire_readings(callouts)
        for key, label in labels.items():
            if key not in device.profile.rx:
                label.setText('-')
                label.setToolTip('等待当前连接的遥测帧')
        for chamber in chambers.values():
            chamber.set_wire_raw(None)
            if device.profile.foilcraft_v11:
                chamber.setToolTip('本配置未提供独立浮力缸体积，压载水总量不能代替活塞水腔体积')
        for code, specs in LIMITS.items():
            for _, widget, _ in specs:
                label = window.findChild(QLabel, widget)
                label.setText('-')
                label.setToolTip(f'配置阈值。第二屏装订或查询后，从 EB 92 的 {code:02X}H 回执更新。')

    def protection_received(code, values):
        for key, widget, unit in LIMITS.get(code, ()):
            value = values[key]
            label = window.findChild(QLabel, widget)
            label.setText(value if isinstance(value, str) else f'{value:g} {device.profile.tx[key].unit or unit}')

    def deployment_preview(angle):
        for part in ('forward_deployment', 'aft_deployment'):
            if part in device.state.parts:
                callouts.pop(part, None)
            else:
                callouts[part] = '-' if angle is None else f'指令角 {angle:g}°'
        diagram.set_wire_readings(callouts)

    def update(frame):
        if frame.kind not in RAW_LABELS:
            return
        fields, rules = frame.fields, device.profile.rx
        for key in RAW_LABELS[frame.kind]:
            if key in rules:
                continue  # OverviewTelemetry already renders calibrated readings.
            raw = fields[key]
            label = labels[key]
            label.setText(('航向 ' if key == 'heading' else '') + str(raw))
            span = telemetry_span(frame.kind, key)
            label.setToolTip(f'EB {frame.kind:02X} {span} · 原码 {raw} · 待定标')

        def reading(key, unit):
            rule = rules.get(key)
            if rule is None:
                return str(fields[key])
            return f'{rule.decode(fields[key]):g} {rule.unit or unit}'

        if frame.kind == T2 and device.profile.foilcraft_v11:
            return
        if frame.kind == T2:
            for side, chamber in chambers.items():
                volume = 'volume_' + side
                if volume not in rules:
                    chamber.set_wire_raw(fields[volume])
                current, power = side + '_current', side + '_power'
                if current not in rules or power not in rules:
                    callouts[side + '_electric'] = reading(current, 'A') + ' / ' + reading(power, 'W')
                else:
                    callouts.pop(side + '_electric', None)
        diagram.set_wire_readings(callouts)

    def part_received(part, *_):
        if part in ('forward_deployment', 'aft_deployment'):
            callouts.pop(part, None)
            diagram.set_wire_readings(callouts)

    reset()
    device.frame_received.connect(update)
    device.protection_received.connect(protection_received)
    device.deployment_preview_changed.connect(deployment_preview)
    device.state.part_changed.connect(part_received)
    device.connection_lost.connect(reset)
    for frame in device.latest.values():
        update(frame)
    for code, values in device.confirmed_protections.items():
        protection_received(code, values)
    deployment_preview(device.deployment_preview)
