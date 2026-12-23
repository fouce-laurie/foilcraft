"""The browser edits the boat model. Only WireBench delivers samples to the desktop."""

import struct

from hmi.protocol.frame_decoder import RPM_FIELDS, SERVO_UI_SLOTS, T1, T2, T1_FIELDS, T2_FIELDS, telemetry_span
from hmi.protocol.parameters import NUMERIC, TARGETS
from hmi.ui.components.wire_panels import T1_LABELS, T2_LABELS
from .device_telemetry import deployment_limits
from .fields import Field, SERVO_PARTS, command_groups, telemetry_groups

SERVO_FIELDS = {SERVO_PARTS[slot - 1]: f'actual_servo_{n}' for n, slot in enumerate(SERVO_UI_SLOTS, 1)}
# Example octets for the web form; these are not engineering conversion coefficients.
RAW_EXAMPLES = {'angular_x': 18, 'angular_y': 253, 'angular_z': 0,
                'forward_current': 32, 'forward_power': 76, 'aft_current': 29, 'aft_power': 68,
                'control_capacity': 78, 'control_temp': 24, 'control_amps': 12, 'control_power': 58,
                'power_capacity': 65, 'power_temp': 27, 'power_amps': 41, 'power_power': 90}
RAW_LABELS = {'mast_direction': '桅杆（0 升起，1 折下）', 'actual_level': '泵实际水位（前舱、后舱共用）'}


class WireReadings:
    def __init__(self, bench, limits):
        self.bench = bench
        self.boat = bench.boat
        self.groups = {}
        self.fields = {}
        for key, (title, fields) in telemetry_groups(limits).items():
            available = tuple(f for f in fields if f.key in ('longitude', 'latitude', 'fix_valid') or
                              (not f.options and not f.text and SERVO_FIELDS.get(f.key, f.key) in self.boat.profile.rx))
            if available:
                self.groups[key] = title, available
                self.fields.update((f.key, f) for f in available)
        exposed = {SERVO_FIELDS.get(key, key) for key in self.fields}
        for kind, names, labels in ((T1, T1_FIELDS, T1_LABELS), (T2, T2_FIELDS, T2_LABELS)):
            fields = []
            for name, label in zip(names, labels, strict=True):
                if name in exposed:
                    continue
                span = telemetry_span(kind, name, '～')
                high = 65535 if name in RPM_FIELDS else 255
                fields.append(Field('raw.' + name, f'{span} {RAW_LABELS.get(name, label)}', f'十进制 0～{high}',
                                    RAW_EXAMPLES.get(name, self.boat.raw_field(name)), 0, high))
            self.groups[f'raw_{kind:02x}'] = f'EB {kind:02X} · 十进制参数', tuple(fields)
            self.fields.update((f.key, f) for f in fields)

    @property
    def values(self):
        lon, lat = struct.unpack_from('<dd', self.boat.data[T1])
        values = dict(longitude=lon, latitude=lat, fix_valid='有效' if self.boat.fix_valid else '无效')
        for key in self.fields.keys() - values.keys():
            if key.startswith('raw.'):
                values[key] = self.boat.raw_field(key[4:])
            else:
                wire = SERVO_FIELDS.get(key, key)
                values[key] = self.boat.profile.telemetry_value(wire, self.boat.raw_field(wire))
        return values

    def send(self, values, repeat=(), *, period_s=None):
        if not isinstance(values, dict) or not isinstance(repeat, (tuple, list)) or not (values or repeat):
            raise ValueError('请至少填写一项遥测')
        if any(not isinstance(key, str) or key not in self.fields for key in repeat):
            raise ValueError('未知遥测字段')
        accepted, errors = [], {}
        for key, value in values.items():
            try:
                if key == 'mode':
                    if not isinstance(value, dict) or value.get('target') is not None:
                        raise ValueError('遥测一 B23 需要稳定模态')
                    self.boat.set_mode(value.get('current'))
                elif key == 'fix_valid':
                    self.boat.fix_valid = self.fields[key].validate(value) == '有效'
                elif key in self.fields and key.startswith('raw.'):
                    self.boat.edit_raw(key[4:], value)
                elif key in self.fields:
                    self.boat.edit_reading(SERVO_FIELDS.get(key, key), self.fields[key].validate(value))
                else:
                    raise ValueError('未知遥测字段')
            except ValueError as exc:
                errors[key] = str(exc)
            else:
                accepted.append(key)
        sequence = self.boat.counter
        self.bench.cycle()
        return {'sequence': sequence, 'accepted': accepted + list(repeat), 'errors': errors}


class WireWebDevice:
    """Web simulator interface backed by the exact same state as incoming PC bytes."""
    def __init__(self, bench):
        self.boat = bench.boat
        limits = deployment_limits()
        self.telemetry = WireReadings(bench, limits)
        self.commands = {group: desc for group, desc in command_groups(limits).items()
                         if group in NUMERIC or group in ('Deployment', 'ConfigurationChange')}

    def parameter_snapshot(self):
        snapshot = {group: values.copy() for group, values in self.boat.parameters.items()}
        for group, (_, fields) in TARGETS.items():
            for editor, wire in fields.items():
                if wire in self.boat.profile.rx:
                    snapshot.setdefault(group, {})[editor] = self.boat.profile.telemetry_value(wire, self.boat.raw_field(wire))
                elif self.boat.profile.direct_counts:
                    snapshot.setdefault(group, {})[editor] = self.boat.raw_field(wire)
        return snapshot

    def set_simulated_parameters(self, group, values):
        if group not in self.commands or not isinstance(values, dict) or not values:
            raise ValueError('需要有效的组合指令和参数')
        fields = {f.key: f for f in self.commands[group][2]}
        merged = {key: f.example for key, f in fields.items()}
        merged.update(self.parameter_snapshot().get(group, {}))
        for key, value in values.items():
            if key not in fields:
                raise ValueError(f'未知参数 {key}')
            merged[key] = fields[key].validate(value)
        params = self.boat.profile.parameters(group, merged)
        self.boat.apply_settings(group, params)
        return self.parameter_snapshot()[group]
