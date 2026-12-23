"""V1.1 field-to-editor mapping. Wire RX and TX scales are independent."""

import json
import struct
from dataclasses import dataclass
from math import isclose, isfinite
from pathlib import Path

from .frame_decoder import RPM_FIELDS, SERVO_UI_SLOTS, T1, T2, T1_FIELDS, T2_FIELDS, telemetry_span
from .frame_encoder import CONFIG_QUERY_PARAMS, CONFIG_READBACK_WIDTH

SWITCHES = dict(zip((
    'CleanData', 'EmergencySurface', 'StartMission', 'EndMission', 'EnableBoundaryProtection',
    'DisableBoundaryProtection', 'EnableManualControl', 'DisableManualControl', 'RaiseMast', 'LowerMast',
    *(device + suffix for device in ('Ins', 'Dvl', 'FrontDrive', 'RearDrive', 'FrontServoDrive',
                                      'RearServoDrive', 'Propulsor1', 'Propulsor2') for suffix in ('PowerOn','PowerOff')),
), range(0x60, 0x7A), strict=True))
GROUP_CODES = {'Drainage': 0x20, 'Buoyancy': 0x21, 'Controller': 0x22, 'Deployment': 0x23,
               'DepthProtection': 0x24, 'TimeoutProtection': 0x25, 'AttitudeProtection': 0x26,
               'ServoAngles': 0x27, 'Heading': 0x29, 'Depth': 0x2A, 'Speed': 0x2B,
               'NavigationMode': 0x2D, 'PropulsorSpeed': 0x34, 'ConfigurationChange': 0x36, 'DriveMode': 0x37}
# Only fields that have an actual *onboard setpoint* in tables 32/33.
TARGETS = {
    'Depth': (T1, {'editDepthSetpoint': 'target_depth'}),
    'Speed': (T1, {'editSpeedLongitudinal': 'target_speed'}),
    'Heading': (T1, {'editHeadingSetpoint': 'target_heading'}),
    'PropulsorSpeed': (T1, {'editPropulsorSpeedPropulsor1': 'target_rpm_front',
                            'editPropulsorSpeedPropulsor2': 'target_rpm_rear'}),
    'ServoAngles': (T1, {f'editServoAnglesServo{slot}': f'target_servo_{n}'
                         for n, slot in enumerate(SERVO_UI_SLOTS, 1)}),
    'Buoyancy': (T2, {'editBuoyancyParam1': 'target_volume_forward', 'editBuoyancyParam2': 'target_volume_aft'}),
    'Drainage': (T2, {'editDrainageTargetLevel': 'target_level'}),
}
# (editor, P number, wire width); control direction/enables are separate enums.
NUMERIC = {
    'Depth': [('editDepthSetpoint', 1, 1)], 'Speed': [('editSpeedLongitudinal', 1, 6)],
    'Heading': [('editHeadingSetpoint', 1, 2)],
    'Drainage': [('editDrainageTargetLevel', 2, 1), ('editDrainageSpeed', 3, 1)],
    'Buoyancy': [('editBuoyancyParam1', 1, 1), ('editBuoyancyParam2', 2, 1)],
    'DepthProtection': [('editDepthProtectionLevel1', 2, 1), ('editDepthProtectionLevel2', 3, 1)],
    'TimeoutProtection': [('editTimeoutProtectionThreshold', 2, 1)],
    'AttitudeProtection': [('editAttitudeProtectionPitch', 2, 1), ('editAttitudeProtectionRoll', 3, 1)],
    'PropulsorSpeed': [('editPropulsorSpeedPropulsor1', 1, 2), ('editPropulsorSpeedPropulsor2', 3, 2)],
    'ServoAngles': [(f'editServoAnglesServo{slot}', n if n <= 6 else n + 16, 1)
                    for n, slot in enumerate(SERVO_UI_SLOTS, 1)],
}
DIRECTIONS = ('水翼 → 滑翔', '水翼 → 水下', '水下 → 滑翔', '水下 → 水翼', '滑翔 → 水下', '滑翔 → 水翼')
GUIDANCE_METRICS = ('start_n', 'start_e', 'end_n', 'end_e', 'look_n', 'look_e',
                    'cross_track', 'look_distance', 'waypoint_distance')
PATH_AXES = ('path_n', 'path_e', 'path_d')
METRES_PER_UNIT = {'': 1, 'm': 1, 'cm': 0.01, 'mm': 0.001}

def config_readback(code, request, values):
    width = CONFIG_READBACK_WIDTH.get(code)
    if width is None or request != CONFIG_QUERY_PARAMS:
        return None
    if code in (0x24, 0x25, 0x26) and values[0] not in (0, 1):
        return None
    return values[:width] + request[width:]


@dataclass(frozen=True)
class Scale:
    scale: float
    offset: float = 0
    signed: bool = False
    byteorder: str = 'little'
    unit: str = ''

    def __post_init__(self):
        if (not all(type(x) in (float, int) and isfinite(x) for x in (self.scale, self.offset))
                or self.scale == 0 or type(self.signed) is not bool or not isinstance(self.unit, str)
                or self.byteorder not in ('little', 'big')):
            raise ValueError('无效的定标配置')

    def decode(self, raw, *, width=1):
        if isinstance(raw, int):
            modulus = 1 << (8 * width)
            value = raw - modulus if self.signed and raw >= modulus // 2 else raw
        else:
            value = int.from_bytes(raw, self.byteorder, signed=self.signed)
        return value * self.scale + self.offset

    def encode(self, value, width):
        if type(value) not in (float, int) or not isfinite(value):
            raise ValueError('需填写有限工程数值')
        raw = (value - self.offset) / self.scale
        if not isfinite(raw) or not isclose(raw, round(raw), rel_tol=0, abs_tol=1e-7):
            raise ValueError('数值不符合协议步长')
        try:
            return round(raw).to_bytes(width, self.byteorder, signed=self.signed)
        except OverflowError as exc:
            raise ValueError('数值超出线路量程') from exc


DIRECT_COUNT = Scale(1)


class Profile:
    def __init__(self, rx=None, tx=None, modes=None, tail_target_confirmed=False,
                 waypoint_types=None, waypoint_modes=None, mission_origin=None, guidance_modes=None,
                 path_sequence_base=None, direct_counts=False, missing_raw=None, foilcraft_v11=False):
        if type(direct_counts) is not bool:
            raise ValueError('direct_counts 需要布尔值')
        self.direct_counts = direct_counts
        self.foilcraft_v11 = foilcraft_v11 is True
        self.missing_raw = dict(missing_raw or {})
        if any(value is not None and not isinstance(value, dict)
               for value in (rx, tx, modes, waypoint_types, waypoint_modes, guidance_modes)):
            raise ValueError('定标和模式码表需要 JSON 对象')
        self.rx = {name: Scale(**rule) for name, rule in (rx or {}).items()}
        self.tx = {name: Scale(**rule) for name, rule in (tx or {}).items()}
        self.modes = {int(code): text for code, text in (modes or {}).items()}
        if any(text not in ('水下', '水翼', '滑翔') or not 0 <= code < 256 for code, text in self.modes.items()):
            raise ValueError('航行模态枚举无效')
        if type(tail_target_confirmed) is not bool:
            raise ValueError('tail_target_confirmed 需要布尔值')
        self.waypoint_types = {'起始': 0, '结束': 3, **(waypoint_types or {})}
        self.waypoint_modes = {'水下': 1, '水翼': 2, **(waypoint_modes or {})}
        for value in (*self.waypoint_types.values(), *self.waypoint_modes.values()):
            if type(value) is not int or not 0 <= value <= 255:
                raise ValueError('航点类型和模态码需为 0～255 的整数')
        self.tail_target_confirmed = tail_target_confirmed
        # Older profiles may list the former EB 91 page header. Its count fields are now fixed octets in EB 93.
        if self.rx.keys() - set(T1_FIELDS + T2_FIELDS + PATH_AXES) - {'sequence', 'total', 'point_count'}:
            raise ValueError('rx 含未知遥测字段')
        for name in GUIDANCE_METRICS + PATH_AXES:
            if name in self.rx and self.rx[name].unit not in METRES_PER_UNIT:
                raise ValueError(f'{name} 的坐标或距离单位应为 m、cm 或 mm')
        if mission_origin is not None and not (
                isinstance(mission_origin, (tuple, list)) and len(mission_origin) == 2
                and all(type(v) in (int, float) and isfinite(v) and abs(v) <= limit
                        for v, limit in zip(mission_origin, (180, 90)))):
            raise ValueError('mission_origin 需要 WGS84 [经度, 纬度]')
        self.mission_origin = tuple(mission_origin) if mission_origin is not None else None
        self.guidance_modes = {int(k): v for k, v in (guidance_modes or {}).items()}
        if any(not 0 <= k <= 255 or not isinstance(v, str) or not v.strip()
               for k, v in self.guidance_modes.items()):
            raise ValueError('guidance_modes 需要 B38 字节码及模式名')
        if path_sequence_base is not None and (type(path_sequence_base) is not int or path_sequence_base not in (0, 1)):
            raise ValueError('path_sequence_base 应为 0 或 1')
        self.path_sequence_base = path_sequence_base

    def metres(self, field, raw):
        if raw == self.missing_raw.get(field):
            return None
        rule = self.rx.get(field)
        if rule is None:
            return None
        value = rule.decode(raw) * METRES_PER_UNIT[rule.unit]
        if not isfinite(value) or (field.endswith('distance') and value < 0):
            return None
        return value

    def path_point(self, slot):
        """B07–B12 (then every six bytes). Keep each axis raw until its rule is known."""
        return tuple(self.metres(axis, slot[i:i + 2]) for axis, i in zip(PATH_AXES, (0, 2, 4)))

    @classmethod
    def load(cls, filename):
        return cls(**json.loads(Path(filename).read_text(encoding='utf-8-sig'))) if filename else cls()

    def control_rule(self, editor):
        return self.tx.get(editor, DIRECT_COUNT if self.direct_counts else None)

    def telemetry_value(self, field, raw):
        return self.rx[field].decode(raw, width=2 if field in RPM_FIELDS else 1)

    def target_values(self, group, frame):
        values, raw_fields = {}, []
        kind, fields = TARGETS[group]
        if frame.kind != kind:
            raise ValueError('目标值的遥测帧型不符')
        for editor, field in fields.items():
            rule = self.rx.get(field)
            if frame.fields[field] == self.missing_raw.get(field):
                continue
            if rule and (field != 'target_servo_9' or self.tail_target_confirmed):
                values[editor] = self.telemetry_value(field, frame.fields[field])
            else:
                raw = frame.fields[field]
                digits = 4 if field in RPM_FIELDS else 2
                span = telemetry_span(kind, field)
                values[editor] = raw if self.direct_counts else f'0x{raw:0{digits}X} ({span})'
                raw_fields.append(field)
        return values, raw_fields

    def waypoint_parameters(self, route_number, point, lon, lat):
        """Table 4, 31 bytes. Pass coordinates already converted to the link's WGS84 basis."""
        if not (isfinite(lon) and isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError('航点经纬度越界')
        p = bytearray(31)
        def identifier(value):
            number = int(value)
            if not 1 <= number <= 255:
                raise ValueError('航线号和航点号须在 1～255 之间')
            return number
        p[0], p[1] = identifier(route_number), identifier(point.number)
        if point.next_number:
            p[3] = identifier(point.next_number)
        if point.kind not in self.waypoint_types:
            raise ValueError(f'航点类型「{point.kind}」的线路码待核定')
        p[4] = self.waypoint_types[point.kind]
        struct.pack_into('<dd', p, 6, lon, lat)
        for slot, attr in enumerate(('depth', 'speed', 'hold_seconds', 'holding_radius', 'heading'), 22):
            value = getattr(point, attr)
            if value is not None:
                rule = self.tx.get('waypoint.' + attr)
                if not rule:
                    raise ValueError(f'航点 {point.number} 的 {attr} 尚未定标')
                p[slot] = rule.encode(value, 1)[0]
        if point.mode:
            if point.mode not in self.waypoint_modes:
                raise ValueError(f'航点模态「{point.mode}」的线路码待核定')
            p[27] = self.waypoint_modes[point.mode]
        # These have no unambiguous slot in table 4; do not silently discard an entered value.
        for attr in ('entry_depth','acceleration_distance','acceleration_speed','arrival_radius','task_radius','safety_radius'):
            if getattr(point, attr) is not None:
                raise ValueError(f'航点 {point.number} 的 {attr} 在表 4 中没有已核定的独立字段')
        return bytes(p)

    def parameters(self, group, values):
        p = bytearray(31)

        def pick(key, choices):
            if values.get(key) not in choices:
                raise ValueError(f'{key} 需要选择有效选项')
            return choices.index(values[key])

        def put(key, pos, width):
            rule = self.control_rule(key)
            if rule is None:
                raise ValueError(f'{key} 的上行编码尚未定标')
            p[pos-1:pos-1+width] = rule.encode(values.get(key), width)

        if group == 'Deployment':
            p[0] = pick('comboDeploymentMode', ('自动', '手动'))
            if p[0]:
                p[1] = pick('comboDeploymentDirection', ('正转', '反转'))
            else:
                put('editDeploymentAngle', 2, 1)
        elif group == 'ConfigurationChange':
            p[0] = pick('comboConfigurationChangeTransition', DIRECTIONS)
        elif group in NUMERIC:
            if group == 'Drainage':
                p[0] = pick('comboDrainageDirection', ('排水', '进水'))
            elif group.endswith('Protection'):
                p[0] = pick('combo' + group + 'Enabled', ('禁用', '启用'))
            for key, pos, width in NUMERIC[group]:
                put(key, pos, width)
        else:
            raise ValueError(f'{group} 的参数编码需与艇端确认')
        return bytes(p)
