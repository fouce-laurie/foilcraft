"""Jetson → PC V1.1. Only CRC-validated samples enter the application."""

from collections import Counter
from dataclasses import dataclass
from math import isfinite
from struct import unpack_from
from time import monotonic

from .frame_encoder import FRAME_SIZE, POINT_SIZE, POINTS_PER_PAGE, T1, T2, T3, T4, TELEMETRY_KINDS, crc16

SERVO_NAMES = ('前左水翼', '前右水翼', '后左水翼', '后右水翼', '前主从动', '后主从动',
               '左辅助翼', '右辅助翼', '垂直尾舵', '垂直尾翼')
# Physical B40..B59 pairs → numbered input in second.ui (never model/simulator ordering).
SERVO_UI_SLOTS = (5, 6, 7, 8, 3, 4, 9, 10, 1, 2)

# The RPM pairs follow the low-byte-first convention of the RPM command.
RPM_BYTEORDER = 'little'
RPM_FIELDS = ('target_rpm_front', 'rpm_front', 'target_rpm_rear', 'rpm_rear')
T1_FIELDS = (
    'ins_status', 'dvl_status', 'gnss_status', 'mode_code',
    'target_speed', 'speed', 'target_depth', 'depth', 'target_heading', 'heading', 'pitch', 'roll',
    *RPM_FIELDS,
    *(key for n in range(1, 11) for key in (f'target_servo_{n}', f'actual_servo_{n}')),
)
T2_FIELDS = (
    'accel_x', 'accel_y', 'accel_z', 'angular_x', 'angular_y', 'angular_z',
    'dvl_x', 'dvl_y', 'dvl_z', 'dvl_height', 'target_volume_forward', 'volume_forward',
    'target_volume_aft', 'volume_aft', 'pump_direction', 'target_level', 'actual_level', 'outflow_speed',
    'mast_direction', 'forward_current', 'forward_power', 'aft_current', 'aft_power', 'energy',
    'control_capacity', 'control_temp', 'control_amps', 'control_power',
    'power_capacity', 'power_temp', 'power_amps', 'power_power',
    'waypoint', 'guidance', 'guidance_mode', 'cross_track', 'waypoint_distance', 'arrival', 'path_id',
    'start_n', 'start_e', 'end_n', 'end_e', 'look_n', 'look_e', 'look_distance', 'path_type',
    'main_status', 'safety_status', 'comm_status', 'main_link',
)


def _scalar_slots(keys, start):
    slots = {}
    for key in keys:
        end = start + (2 if key in RPM_FIELDS else 1)
        slots[key] = slice(start, end)
        start = end
    return slots


# Zero-based slices into the complete 64-byte frame. The two coordinates precede these scalars.
TELEMETRY_SLOTS = {T1: _scalar_slots(T1_FIELDS, 19), T2: _scalar_slots(T2_FIELDS, 3)}


def telemetry_span(kind, key, separator='–'):
    slot = TELEMETRY_SLOTS[kind][key]
    first = f'B{slot.start + 1:02}'
    return first if slot.stop - slot.start == 1 else f'{first}{separator}B{slot.stop:02}'


class PathFormatError(ValueError):
    """A CRC-valid EB 93 with an impossible page header."""


@dataclass(frozen=True)
class Telemetry:
    kind: int
    counter: int
    raw: bytes
    received_at: float
    fields: dict


def decode_telemetry(data, *, received_at=None):
    raw = bytes(data)
    if len(raw) != FRAME_SIZE or raw[0] != 0xEB or raw[1] not in TELEMETRY_KINDS:
        raise ValueError('遥测长度或帧头错误')
    if crc16(raw[:62]) != int.from_bytes(raw[62:], 'little'):
        raise ValueError('遥测 CRC16 错误')
    kind = raw[1]
    if kind == T1:
        fields = {key: int.from_bytes(raw[slot], RPM_BYTEORDER) for key, slot in TELEMETRY_SLOTS[T1].items()}
        for key, value, limit in zip(('longitude', 'latitude'), unpack_from('<dd', raw, 3), (180, 90)):
            fields[key] = value if isfinite(value) and abs(value) <= limit else None
    elif kind == T2:
        fields = dict(zip(T2_FIELDS, raw[3:54], strict=True))
        fields['reserved'] = raw[54:62]
    elif kind == T3:
        fields = {'echo_code': raw[3], 'params': raw[4:35]}
    else:
        sequence, total, count = raw[3:6]
        # The configured base (0 or 1) is checked when associating with a path.
        if total == 0 or sequence > total or count > POINTS_PER_PAGE:
            raise PathFormatError('遥测四分包头无效')
        slots = tuple(raw[i:i + POINT_SIZE] for i in range(6, 6 + count * POINT_SIZE, POINT_SIZE))
        fields = dict(sequence=sequence, total=total, point_count=count, point_slots=slots, reserved=raw[60:62])
    return Telemetry(kind, raw[2], raw, monotonic() if received_at is None else received_at, fields)


class TelemetryStream:
    """One instance per remote RX connection. Retains at most 63 bytes between reads."""
    def __init__(self):
        self.buffer = bytearray()
        self.crc_errors = Counter()
        self.format_errors = Counter()
        self.skipped = 0

    def feed(self, data, *, received_at=None):
        self.buffer.extend(data)
        frames = []
        pos = 0
        while pos < len(self.buffer):
            start = self.buffer.find(b'\xeb', pos)
            if start < 0:
                self.skipped += len(self.buffer) - pos
                pos = len(self.buffer)
                break
            self.skipped += start - pos
            pos = start
            if start + 1 == len(self.buffer):
                break
            kind = self.buffer[start + 1]
            if kind not in TELEMETRY_KINDS:
                self.skipped += 1
                pos += 1
                continue
            if len(self.buffer) - start < FRAME_SIZE:
                break
            try:
                frame = decode_telemetry(self.buffer[start:start + FRAME_SIZE], received_at=received_at)
            except PathFormatError:
                self.format_errors[kind] += 1
                pos += FRAME_SIZE  # CRC established the boundary, even if a point count is invalid.
                continue
            except ValueError:
                self.crc_errors[kind] += 1
                self.skipped += 1
                pos += 1
                continue
            frames.append(frame)
            pos += FRAME_SIZE
        del self.buffer[:pos]
        return frames
