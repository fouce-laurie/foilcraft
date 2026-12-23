"""Simulated V1.1 boat. All inputs and outputs at the connection boundary are bytes."""

from collections import deque
import json
from math import hypot, isfinite
from pathlib import Path
import struct

from hmi.application.mission_guidance import wgs_to_ne
from hmi.protocol.control_decoder import ControlStream
from hmi.protocol.frame_decoder import RPM_BYTEORDER, TELEMETRY_SLOTS
from hmi.protocol.frame_encoder import (
    BENCH_AXES, CONFIG_QUERY_PARAMS, CONFIG_READBACK_WIDTH, EMPTY_PARAMS, MISSION_ROUTE_CODE,
    POINTS_PER_PAGE, T1, T2, T3,
    encode_path_frame, encode_telemetry,
)
from hmi.protocol.parameters import (
    DIRECT_COUNT, GROUP_CODES, GUIDANCE_METRICS, METRES_PER_UNIT, NUMERIC, PATH_AXES, SWITCHES,
    TARGETS, Profile, config_readback,
)
from .boat_parameters import actual_field, decode_settings

PERIOD_MS = 40
MAP_BENCH_PROFILE = Path(__file__).with_name('map_bench_profile.json')
DEMO_PATH = ((0, 0, 4), (80, 10, 4), (160, 40, 5), (240, 80, 5), (310, 140, 6), (370, 220, 6),
             (410, 320, 7), (420, 420, 7), (390, 530, 8), (330, 630, 8), (250, 720, 7), (160, 800, 7))
# Offsets into the 59-byte B04–B62 payload. T1 begins with two float64 coordinates.
SLOTS = {name: (kind, slice(slot.start - 3, slot.stop - 3))
         for kind, slots in TELEMETRY_SLOTS.items() for name, slot in slots.items()}
GROUP_BY_CODE = {code: group for group, code in GROUP_CODES.items()}
SWITCH_BY_CODE = {code: name for name, code in SWITCHES.items()}
NAVIGATION_FIELDS = set(GUIDANCE_METRICS) | {'waypoint', 'guidance', 'guidance_mode', 'arrival', 'path_id', 'path_type'}
ARRIVAL_RADIUS_M = 10
LOOK_AHEAD_M = 80


def demo_profile():
    """Engineering scales for the simulator only. RX and TX are named from the PC's side."""
    rx, tx = {}, {}
    for group, (_, fields) in TARGETS.items():
        step = {'Depth': 0.1, 'Speed': 0.1, 'Drainage': 0.1, 'PropulsorSpeed': 20, 'Buoyancy': 5}.get(group, 1)
        for editor, target in fields.items():
            rule = {'scale': step, 'signed': group == 'ServoAngles'}
            rx[target] = rx[actual_field(target)] = tx[editor] = rule
    for fields in NUMERIC.values():
        for editor, _, _ in fields:
            tx.setdefault(editor, {'scale': 0.1})
    rx['outflow_speed'] = tx['editDrainageSpeed']
    for key in ('pitch', 'roll'):
        rx[key] = {'scale': 1, 'signed': True}
    tx['editDeploymentAngle'] = {'scale': 1}
    for attr, step in [('depth', 0.1), ('speed', 0.1), ('hold_seconds', 1), ('holding_radius', 1), ('heading', 2)]:
        tx['waypoint.' + attr] = {'scale': step}
    config = json.loads(MAP_BENCH_PROFILE.read_text(encoding='utf-8'))
    rx.update(config.pop('rx'))
    return Profile(rx=rx, tx=tx, modes={'1': '水下', '2': '水翼', '3': '滑翔'}, tail_target_confirmed=True,
                   waypoint_types={'航行': 1, '作业': 2}, waypoint_modes={'滑翔': 3}, **config)


def simulator_profile(direct_telemetry):
    """Keep direct instrument readings and add the bench's route and map calibration."""
    profile = Profile.load(direct_telemetry)
    bench = demo_profile()
    for key in GUIDANCE_METRICS + PATH_AXES:
        profile.rx.setdefault(key, bench.rx[key])
    profile.path_sequence_base = bench.path_sequence_base
    profile.guidance_modes = bench.guidance_modes
    profile.waypoint_types = bench.waypoint_types
    profile.waypoint_modes = bench.waypoint_modes
    profile.tx.update({key: rule for key, rule in bench.tx.items() if key.startswith('waypoint.')})
    profile.direct_counts = True
    return profile


def initial_payloads():
    data = {kind: bytearray(59) for kind in (T1, T2, T3)}
    struct.pack_into('<dd', data[T1], 0, 121.06, 37.05)
    data[T1][16:28] = bytes((1, 1, 1, 1, 24, 18, 60, 42, 95, 87, 3, 2))
    struct.pack_into('<4H', data[T1], 28, 60, 50, 75, 70)
    data[T1][36:56] = bytes(range(1, 21))
    data[T2][10:18] = bytes((100, 96, 90, 80, 0, 12, 9, 3))
    data[T2][32:47] = bytes((7, 1, 1, 0xF3, 82, 0, 9, 0, 0, 16, 80, 24, 8, 25, 1))
    data[T2][47:51] = bytes((15, 0, 0, 1))
    return data


class WireBoat:
    def __init__(self, profile=None):
        self.profile = profile if profile is not None else Profile(direct_counts=True)
        self.data = initial_payloads()
        self.fix_valid = True
        self.parameters = {}  # Last decoded engineering settings by group.
        self.configs = {}     # Exact config bytes, including fields without a defined scale.
        self.waypoints = {}
        self.uploaded_route = self.selected_route = None
        self.route_starts = {}
        self.mission_origin = None
        self.mission_points = []
        self.leg_index = self.arrival = 0
        self.auto_guidance = False
        self.power = {}
        self.boundary_enabled = False
        self._next_measured = {}
        self.path_pages = []
        try:
            self.set_path(self.raw_field('path_id'), DEMO_PATH)
        except ValueError:
            pass  # A custom profile may not support the canned path.
        self.reset_link()

    def set_path(self, path_id, points):
        """Replace the boat's planned N/E/D path (metres) and its EB 91 association together."""
        if type(path_id) is not int or not 0 <= path_id <= 255:
            raise ValueError('路径编号应为 0～255')
        rules = [self.profile.rx.get(axis) for axis in PATH_AXES]
        if self.profile.path_sequence_base is None or not all(rules):
            raise ValueError('路径分包序号或北/东/下定标不完整')
        slots = []
        for point in points:
            if len(slots) == 255 * POINTS_PER_PAGE:
                raise ValueError('一条路径最多 255 包')
            if (not isinstance(point, (list, tuple)) or len(point) != 3 or
                    any(type(v) not in (int, float) or not isfinite(v) for v in point)):
                raise ValueError('每个路径点需提供北、东、下三个有限数值')
            slots.append(b''.join(rule.encode(value / METRES_PER_UNIT[rule.unit], 2)
                                  for value, rule in zip(point, rules)))
        self.path_pages = [slots[i:i + POINTS_PER_PAGE] for i in range(0, len(slots), POINTS_PER_PAGE)] or [[]]
        self._set_raw('path_id', path_id)
        self.path_tick = 0
        self.auto_guidance = False

    def reset_link(self):
        self.stream = ControlStream()
        self.counter = self.path_tick = self.rejected = 0
        self.axes = BENCH_AXES
        self.last_control = None
        self.last_fix = None
        self._echoes = deque()
        self._last_echo = None
        self.data[T3][:] = bytes(59)

    def raw_field(self, name):
        kind, slot = SLOTS[name]
        return int.from_bytes(self.data[kind][slot], RPM_BYTEORDER)

    def _set_raw(self, name, value):
        kind, slot = SLOTS[name]
        self.data[kind][slot] = value.to_bytes(slot.stop - slot.start, RPM_BYTEORDER)

    def edit_raw(self, name, value):
        if name not in SLOTS:
            raise ValueError('未知遥测参数')
        _, slot = SLOTS[name]
        limit = (1 << (8 * (slot.stop - slot.start))) - 1
        if type(value) is not int or not 0 <= value <= limit:
            raise ValueError(f'该遥测参数需要 0～{limit} 的十进制整数')
        if name == 'path_id' and value != self.raw_field(name):
            self.path_tick = 0
        if name in NAVIGATION_FIELDS:
            self.auto_guidance = False
        self._set_raw(name, value)
        self._next_measured.pop(name, None)

    def _encode_field(self, name, value):
        rule = self.profile.rx.get(name, DIRECT_COUNT if self.profile.direct_counts else None)
        if rule is None:
            raise ValueError(f'{name} 缺少遥测定标')
        _, slot = SLOTS[name]
        encoded = rule.encode(value, slot.stop - slot.start)
        return int.from_bytes(encoded, rule.byteorder)

    def edit_reading(self, name, value):
        """Manually change a simulated sensor/target before its next telemetry sample."""
        if name in ('longitude', 'latitude'):
            limit = 180 if name == 'longitude' else 90
            if not isfinite(value) or abs(value) > limit:
                raise ValueError('模拟经纬度越界')
            struct.pack_into('<d', self.data[T1], 0 if name == 'longitude' else 8, value)
        else:
            self._set_raw(name, self._encode_field(name, value))
            self._next_measured.pop(name, None)

    def mode_byte(self, mode):
        for code, label in self.profile.modes.items():
            if label == mode:
                return code
        raise ValueError(f'模态「{mode}」缺少遥测码')

    def set_mode(self, mode):
        self._set_raw('mode_code', self.mode_byte(mode))

    def _target_bytes(self, field, value, targets, measured):
        if self.profile.direct_counts or field in self.profile.rx:
            targets[field] = self._encode_field(field, value)
        actual = actual_field(field)
        if self.profile.direct_counts or actual in self.profile.rx:
            if (actual == 'rpm_front' and not self.power.get('Propulsor1', True) or
                    actual == 'rpm_rear' and not self.power.get('Propulsor2', True)):
                value = 0
            measured[actual] = self._encode_field(actual, value)

    def apply_settings(self, group, params):
        values = decode_settings(self.profile, group, params)
        targets, measured = {}, {}
        for editor, field in TARGETS.get(group, (None, {}))[1].items():
            if editor in values:
                self._target_bytes(field, values[editor], targets, measured)
        if group == 'Drainage':
            targets['pump_direction'] = params[0]
            if (self.profile.direct_counts or 'outflow_speed' in self.profile.rx) and 'editDrainageSpeed' in values:
                targets['outflow_speed'] = self._encode_field('outflow_speed', values['editDrainageSpeed'])
        elif group == 'ConfigurationChange' and self.profile.modes:
            destination = values['comboConfigurationChangeTransition'].split(' → ')[1]
            targets['mode_code'] = self.mode_byte(destination)
        # Validate the whole command before committing either of a pair of actuators.
        for field, raw in targets.items():
            self._set_raw(field, raw)
        self._next_measured.update(measured)
        self.parameters[group] = values
        self.configs[GROUP_CODES[group]] = params

    def _switch(self, code):
        if code == 0x60:  # Data clear: clear this bench's loaded waypoint records.
            self.waypoints.clear()
            self.route_starts.clear()
            self.uploaded_route = self.selected_route = None
        elif code == 0x61:
            targets = {}
            self._target_bytes('target_depth', 0, targets, self._next_measured)
            for field, value in targets.items():
                self._set_raw(field, value)
            self.parameters['Depth'] = {'editDepthSetpoint': 0}
        elif code == SWITCHES['StartMission']:
            self._start_mission()
        elif code == SWITCHES['EndMission']:
            self.auto_guidance = False
            self._set_raw('guidance', 0)
        elif code in (0x64, 0x65):
            self.boundary_enabled = code == 0x64
        elif code in (0x66, 0x67):
            mode_bits = 0x10 if code == 0x66 else 0x08
            self._set_raw('main_status', (self.raw_field('main_status') & ~0x18) | mode_bits)
        elif code in (0x68, 0x69):
            self._set_raw('mast_direction', code - 0x68)
        else:
            on = code % 2 == 0
            device = SWITCH_BY_CODE[code].split('Power')[0]
            if device in ('Ins', 'Dvl'):
                self._set_raw(device.lower() + '_status', int(on))
            elif device in ('Propulsor1', 'Propulsor2'):
                actual = 'rpm_front' if device == 'Propulsor1' else 'rpm_rear'
                target = 'target_' + actual
                if self.profile.direct_counts or (actual in self.profile.rx and (not on or target in self.profile.rx)):
                    value = 0
                    if on:
                        value = self.raw_field(target)
                        if target in self.profile.rx:
                            value = self.profile.telemetry_value(target, value)
                    self._next_measured[actual] = self._encode_field(actual, value)
            self.power[device] = on

    def _combo(self, code, params):
        if code in CONFIG_READBACK_WIDTH and params == CONFIG_QUERY_PARAMS:
            if code not in self.configs:
                raise ValueError('该配置尚未装订')
            return config_readback(code, params, self.configs[code])
        if code in (0x28, 0x2C, 0x2F):
            lon, lat = struct.unpack_from('<dd', params, 6)
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                raise ValueError('经纬度越界')
        if code == 0x28:
            self.data[T1][:16] = params[6:22]
        elif code in (0x2C, 0x2E, 0x2F):
            route, point = params[:2]
            if not route or not point:
                raise ValueError('航线号和航点号从 1 起算')
            if code == 0x2E:
                self.waypoints.pop((route, point), None)
            else:
                self.waypoints[route, point] = params
                self.uploaded_route = route
                if params[4] == self.profile.waypoint_types['起始']:
                    self.route_starts[route] = point
        elif code == MISSION_ROUTE_CODE:
            self.selected_route = params[0]
        elif code in (0x30, 0x31, 0x33, 0x35):
            pass  # Table 34 receipt. A route query never changes the active mission.
        elif code in (0x2D, 0x32, 0x37):
            self.configs[code] = params  # Navigation mode, waypoint radius and drive mode in wire units.
        else:
            self.apply_settings(GROUP_BY_CODE[code], params)
        return params

    def _start_mission(self):
        if self.last_fix is None:
            raise ValueError('当前无有效艇位')
        route = self.selected_route if self.selected_route is not None else self.uploaded_route
        records = {number: packet for (route_id, number), packet in self.waypoints.items() if route_id == route}
        if not records:
            if self.selected_route is not None:
                raise ValueError(f'航线 {route:02d} 尚未下发航点')
            raise ValueError('没有已下发的航线')
        number = self.route_starts.get(route, next(iter(records)))
        seen, points = set(), []
        while number:
            if number in seen or number not in records:
                raise ValueError(f'航线下一航点 {number} 无法到达')
            seen.add(number)
            packet = records[number]
            coordinates = struct.unpack_from('<dd', packet, 6)
            points.append((number, wgs_to_ne(self.last_fix, coordinates)))
            if packet[4] == self.profile.waypoint_types['结束']:
                break
            number = packet[3]
        self.mission_origin = self.last_fix
        self.mission_points = points
        self.leg_index = self.arrival = 0
        self.auto_guidance = True
        self.path_pages.clear()
        self.path_tick = 0
        self._next_path_id()

    def _next_path_id(self):
        self._set_raw('path_id', (self.raw_field('path_id') + 1) % 256)

    def _guidance_metres(self, name, metres):
        rule = self.profile.rx.get(name)
        if rule is None:
            return
        value = round((metres / METRES_PER_UNIT[rule.unit] - rule.offset) / rule.scale)
        low = -128 if rule.signed else 0
        self._set_raw(name, min(max(value, low), low + 255) & 255)

    def _sample_mission(self):
        if self.arrival == 2:
            if self.leg_index + 1 == len(self.mission_points):
                return  # Latch the final arrival so it remains visible.
            self.leg_index += 1
            self.arrival = 0
            self._next_path_id()
        start_n, start_e = self.mission_points[self.leg_index - 1][1] if self.leg_index else (0, 0)
        target, (end_n, end_e) = self.mission_points[self.leg_index]
        self._set_raw('waypoint', target)
        self._set_raw('path_type', 0)
        straight = next((code for code, mode in self.profile.guidance_modes.items() if mode == 'LOS 直线'), 0)
        self._set_raw('guidance_mode', straight)
        for key, value in zip(('start_n', 'start_e', 'end_n', 'end_e'), (start_n, start_e, end_n, end_e)):
            self._guidance_metres(key, value)
        if self.last_fix is None:
            self.arrival = 0
            self._set_raw('arrival', 0)
            self._set_raw('guidance', 0)
            return
        boat_n, boat_e = wgs_to_ne(self.mission_origin, self.last_fix)
        distance = hypot(end_n - boat_n, end_e - boat_e)
        self.arrival = self.arrival + 1 if distance <= ARRIVAL_RADIUS_M else 0
        self._set_raw('arrival', self.arrival)
        self._set_raw('guidance', 2 if self.arrival == 2 else 1)
        dn, de = end_n - start_n, end_e - start_e
        length = hypot(dn, de)
        along = ((boat_n - start_n) * dn + (boat_e - start_e) * de) / length if length else 0
        fraction = min(max(along, 0) + LOOK_AHEAD_M, length) / length if length else 1
        self._guidance_metres('look_n', start_n + fraction * dn)
        self._guidance_metres('look_e', start_e + fraction * de)
        self._guidance_metres('cross_track', ((boat_e - start_e) * dn - (boat_n - start_n) * de) / length if length else 0)
        self._guidance_metres('look_distance', LOOK_AHEAD_M)
        self._guidance_metres('waypoint_distance', distance)

    def receive(self, data, *, on_frame=None):
        """Consume any TCP/serial chunk. Only accepted discrete commands enqueue a receipt."""
        errors = []
        for frame in self.stream.feed(data):
            if on_frame is not None:
                on_frame(frame)
            try:
                if frame.switch_code:
                    self._switch(frame.switch_code)
                    self._echoes.append((frame.code, EMPTY_PARAMS))
                # 22H controller configuration is deferred. Its four common axes still apply.
                elif frame.combo_code and frame.combo_code != GROUP_CODES['Controller']:
                    reply = self._combo(frame.combo_code, frame.params)
                    self._echoes.append((frame.code, reply))
            except ValueError as exc:
                self.rejected += 1
                errors.append(f'{frame.code:02X}H：{exc}')
                continue
            self.axes, self.last_control = frame.axes, frame
        return errors

    def _counter(self):
        current = self.counter
        self.counter = (current + 1) & 255
        return current

    def _echo(self, entry):
        code, params = entry
        self._last_echo = entry
        self.data[T3][:32] = bytes((code,)) + params
        return encode_telemetry(T3, self._counter(), self.data[T3])

    def reading_frame(self, kind):
        if kind == T2 and self.auto_guidance:
            self._sample_mission()
        payload = self.data[kind]
        if kind == T1:
            self.last_fix = struct.unpack_from('<dd', payload) if self.fix_valid else None
            if self.last_fix is None:
                payload = struct.pack('<dd', float('nan'), float('nan')) + payload[16:]
        packet = encode_telemetry(kind, self._counter(), payload)
        # Only a sample of the corresponding frame advances the simulated measurement.
        for name in tuple(self._next_measured):
            if SLOTS[name][0] == kind:
                self._set_raw(name, self._next_measured.pop(name))
        return packet

    def echo_frame(self, override=None):
        if override is not None:
            return self._echo(override)
        if self._echoes and self._echoes[0] != self._last_echo:
            return self._echo(self._echoes.popleft())
        return self._echo((0, EMPTY_PARAMS))  # Separate identical receipts by one idle frame.

    def path_frame(self, sequence, total, points, base):
        return encode_path_frame(self._counter(), sequence, total, points, sequence_base=base)

    def frames(self):
        frames = [self.reading_frame(T1), self.reading_frame(T2), self.echo_frame()]
        while self._echoes:
            frames.append(self.echo_frame())
        if self.path_tick < len(self.path_pages):
            base = self.profile.path_sequence_base
            frames.append(self.path_frame(self.path_tick + base, len(self.path_pages), self.path_pages[self.path_tick], base))
        self.path_tick = (self.path_tick + 1) % max(5, len(self.path_pages))
        return frames
