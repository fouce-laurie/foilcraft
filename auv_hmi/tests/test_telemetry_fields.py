"""One discoverable unittest per V1.1 downlink field, status bit and envelope item."""

import csv
import json
import math
import os
import struct
import unittest
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QLineEdit, QPushButton

from hmi.application.console_state import ConsoleState
from hmi.application.wire_device import WireDevice
from hmi.protocol.frame_decoder import PathFormatError, TelemetryStream, decode_telemetry
from hmi.protocol.frame_encoder import encode_path_frame, encode_telemetry
from hmi.protocol.parameters import Profile
from hmi.ui.components.wire_panels import details
from hmi.ui.screens import second


def span(first, last):
    return f'B{first:02}' if first == last else f'B{first:02}–B{last:02}'


@dataclass(frozen=True)
class Field:
    kind: int
    first: int
    last: int
    key: str
    label: str
    query_group: str
    editor: str

    @property
    def test_name(self):
        position = span(self.first, self.last).replace('–', '_')
        return f'test_EB{self.kind:02X}_{position}_{self.key}'


# The CSV is transcribed from the protocol and screen bindings independently of the decoder.
FIXTURES = Path(__file__).with_name('fixtures')
with (FIXTURES / 'v11_telemetry_fields.csv').open(encoding='utf-8-sig', newline='') as stream:
    FIELDS = tuple(Field(int(row['frame'].removeprefix('EB'), 16), int(row['first']), int(row['last']),
                         row['field'], row['label'], row['query_group'], row['editor'])
                   for row in csv.DictReader(stream))
VECTORS = {key: bytes.fromhex(value) for key, value in
           json.loads((FIXTURES / 'v11_frames.json').read_text(encoding='utf-8')).items()}
SAMPLES = {0x90: VECTORS['T1'], 0x91: VECTORS['T2'], 0x92: VECTORS['T3'], 0x93: VECTORS['T4_FULL']}


def seal(body):
    """Independent CRC oracle: forward 0x8005 register, reflected input/output."""
    assert len(body) == 62
    crc = 0xFFFF
    for octet in body:
        for bit in range(8):
            feedback = ((crc >> 15) ^ (octet >> bit)) & 1
            crc = (crc << 1) & 0xFFFF
            if feedback:
                crc ^= 0x8005
    reflected = int(f'{crc:016b}'[::-1], 2)
    return bytes(body) + reflected.to_bytes(2, 'little')


def change(packet, first, data):
    """Change bytes numbered from B01, preserving every neighbour in the golden packet."""
    body = bytearray(packet[:62])
    assert 1 <= first <= 63 - len(data)
    body[first - 1:first - 1 + len(data)] = data
    return seal(body)


ENUMS = {
    'main_link': ('无', '光纤', 'LoRa', '卫星'), 'pump_direction': ('排水', '吸水'),
    'mast_direction': ('起', '落'), 'energy': ('供电中', '未供电'),
    'guidance': ('无效', '有效', '到点', '等待', '异常'),
    'arrival': ('未到达', '进入半径', '已到达', '等待'), 'path_type': ('直线', '曲线', '盘旋'),
}
SIGNED_GUIDANCE = {'cross_track', 'start_n', 'start_e', 'end_n', 'end_e', 'look_n', 'look_e'}
METRIC_GUIDANCE = SIGNED_GUIDANCE | {'waypoint_distance', 'look_distance'}
STATUS_WORDS = {'main_status', 'safety_status', 'comm_status'}
RAW_STATUSES = {'ins_status', 'dvl_status', 'gnss_status'}


class ReceiverCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.state = ConsoleState()
        self.device = WireDevice(self.state, clock=lambda: 1.0)
        self.state.wire_device = self.device
        self.device.attach('字段测试', len)  # In-memory writer, no serial port or network.
        self.addCleanup(QCoreApplication.sendPostedEvents, None, QEvent.Type.DeferredDelete)
        self.addCleanup(self.state.deleteLater)
        self.addCleanup(self.device.detach)

    def receive(self, kind, packet):
        self.device.feed(packet)
        frame = self.device.latest[kind]
        self.assertEqual(frame.raw, packet)
        return frame

    def detail_row(self, frame, first, last):
        tag = span(first, last)
        rows = [line.split()[1:] for line in details(frame, self.device).splitlines() if line.startswith(tag + ' ')]
        self.assertEqual(len(rows), 1, f'遥测详情应有一行 {tag}')
        return rows[0]

    def sample_field(self, field, data):
        self.assertEqual(len(data), field.last - field.first + 1)
        return self.receive(field.kind, change(SAMPLES[field.kind], field.first, data))


class PayloadTests(ReceiverCase):
    def start_task(self):
        self.receive(0x90, SAMPLES[0x90])
        self.device.submit_switch('btnStartMission', None)

    def check_coordinate(self, field):
        is_longitude = field.key == 'longitude'
        limit = 180 if is_longitude else 90
        for value in (-limit, -23.456789, 0, limit, limit + .01, -limit - .01, math.nan, math.inf, -math.inf):
            with self.subTest(degrees=value):
                frame = self.sample_field(field, struct.pack('<d', value))
                row = self.detail_row(frame, field.first, field.last)
                self.assertEqual(row[0], field.label)
                if -limit <= value <= limit:
                    self.assertEqual(frame.fields[field.key], value)
                    self.assertEqual(row[1], f'{value:.6f}°')
                    self.assertEqual(self.state.position, (value, 30) if is_longitude else (120, value))
                else:
                    self.assertIsNone(frame.fields[field.key])
                    self.assertEqual(row[1], '-')
                    self.assertIsNone(self.state.position)

    def check_query(self, field, expected):
        if not hasattr(self, 'tuning_window'):
            self.tuning_window = second.load_window(self.device, state=self.state)
            self.addCleanup(self.tuning_window.deleteLater)
            self.previous_text = ''
        button = self.tuning_window.findChild(QPushButton, f'btn{field.query_group}Query')
        editor = self.tuning_window.findChild(QLineEdit, field.editor)
        self.assertIsNotNone(editor, field.editor)
        self.assertIsNotNone(button, field.query_group)
        self.assertEqual(editor.text(), self.previous_text)  # Incoming telemetry alone must not overwrite edits.
        self.assertTrue(button.isEnabled())
        button.click()
        self.assertEqual(editor.text(), str(expected))
        self.previous_text = editor.text()

    def check_scalar(self, field):
        if field.kind == 0x91:
            self.start_task()
        options = ENUMS.get(field.key, ())
        width = field.last - field.first + 1
        digits = width * 2
        if width == 2:
            values = (0, 255, 256, 3900, 65535)
        else:
            values = (*range(len(options)), 0xFF) if options else (0, 0xA5, 0xFF)
        for raw in values:
            with self.subTest(raw=raw):
                frame = self.sample_field(field, raw.to_bytes(width, 'little'))
                self.assertEqual(frame.fields[field.key], raw)
                row = self.detail_row(frame, field.first, field.last)
                self.assertEqual(row[:2], [field.label, f'{raw:0{digits}X}H'])
                if field.query_group:
                    self.check_query(field, f'0x{raw:0{digits}X} ({span(field.first, field.last)})')
                if options:
                    text = options[raw] if raw < len(options) else f'未知 {raw:02X}H'
                    self.assertEqual(' '.join(row[2:]), text)
                    if field.key == 'energy':
                        self.assertEqual(self.state.overview['energy'], text)
                    if field.key in {'arrival', 'guidance', 'path_type'} and raw < len(options):
                        self.assertEqual(self.state.mission.guidance.current[field.key], text)
                elif field.key in METRIC_GUIDANCE:
                    self.assertEqual(row[2:], ['待定标'])
                    self.assertIsNone(self.state.mission.guidance.current[field.key])
                elif field.key in {'waypoint', 'path_id'}:
                    self.assertEqual(self.state.mission.guidance.current[field.key], raw)
                elif field.key == 'guidance_mode':
                    self.assertEqual(row[2:], ['模式码待确认'])
                elif field.key not in STATUS_WORDS:
                    self.assertEqual(row[2:], [])

        if field.key in {'mode_code', 'guidance_mode'}:
            self.device.profile = Profile(modes={75: '水翼'}, guidance_modes={75: 'LOS 曲线'})
            frame = self.sample_field(field, bytes([75]))
            if field.key == 'mode_code':
                self.assertEqual(self.detail_row(frame, field.first, field.last)[2:], ['水翼'])
                self.assertEqual(self.state.overview['mode']['current'], '水翼')
            else:
                self.assertEqual(self.detail_row(frame, field.first, field.last)[2:], ['LOS', '曲线'])
                self.assertEqual(self.state.mission.guidance.current['mode'], 'LOS 曲线')
        elif field.key not in ENUMS.keys() | STATUS_WORDS | RAW_STATUSES | {'waypoint', 'path_id'}:
            self.check_calibrated(field)

    def check_calibrated(self, field):
        # Synthetic scale; signed EC = -20, unsigned EC = 236. Real scales come from the link profile.
        signed = field.key in SIGNED_GUIDANCE
        unit = 'cm' if field.key in METRIC_GUIDANCE else '%' if field.key.endswith('_capacity') else ''
        rules = {field.key: dict(scale=0.5, offset=1, signed=signed, unit=unit)}
        if field.key == 'target_servo_9':
            self.device.profile = Profile(rx=rules)
            frame = self.sample_field(field, b'\xec')
            self.check_query(field, '0xEC (B56)')
            self.assertEqual(self.detail_row(frame, 56, 56), [field.label, 'ECH'])
        self.device.profile = Profile(rx=rules, tail_target_confirmed=True)
        width = field.last - field.first + 1
        raw = 3900 if width == 2 else 0xEC
        frame = self.sample_field(field, raw.to_bytes(width, 'little'))
        expected = (raw - 256 if signed else raw) * 0.5 + 1
        self.assertEqual(self.detail_row(frame, field.first, field.last),
                         [field.label, f'{raw:0{2*width}X}H', f'{expected:g}'] + ([unit] if unit else []))
        self.assertEqual(self.state.overview[field.key], expected)
        if field.query_group:
            self.check_query(field, f'{expected:g}')
        if field.key in METRIC_GUIDANCE:
            self.assertAlmostEqual(self.state.mission.guidance.current[field.key], expected / 100)

    def check_echo_code(self, field):
        self.device.submit(0x6A, bytes(31), '惯导上电')
        row, = self.device.ledger.rows
        for code, status in ((0, '等待回报'), (0x6B, '等待对应回报码'), (0x6A, '已响应')):
            with self.subTest(code=code):
                packet = change(VECTORS['T3_IDLE'], field.first, bytes([code]))
                frame = self.receive(field.kind, packet)
                self.assertEqual(frame.fields[field.key], code)
                self.assertEqual(self.detail_row(frame, 4, 4), [field.label, f'{code:02X}H'])
                self.assertEqual(self.device.ledger.rows, [row])
                self.assertEqual((row.sent_code, row.echo_code, row.status, row.waiting),
                                 (0x6A, code, status, code != 0x6A))

    def check_echo_parameter(self, field):
        number = int(field.key[1:])
        sent = VECTORS['U2'][9:40]  # Actual 31 parameter octets of the fixed uplink example.
        self.device.submit(0x30, sent, '航线查询')
        row, = self.device.ledger.rows
        wrong = bytearray(sent)
        wrong[number - 1] ^= 0x80
        frame = self.sample_field(field, bytes([wrong[number - 1]]))
        self.assertEqual(frame.fields['params'], bytes(wrong))
        self.assertEqual(self.detail_row(frame, 5, 35), [f'{value:02X}' for value in wrong])
        self.assertEqual(row.status, '已响应 · 参数不一致')
        self.assertEqual(row.detail, f'P{number} (上行 B{number + 9:02}/回报 B{field.first:02}) '
                                     f'{sent[number - 1]:02X}→{wrong[number - 1]:02X}')
        self.assertTrue(row.waiting)
        self.receive(field.kind, SAMPLES[field.kind])
        self.assertEqual(self.device.ledger.rows, [row])
        self.assertEqual((row.status, row.waiting), ('已响应', False))

    def check_page_header(self, field):
        valid, invalid = {
            'sequence': ((0, 1, 2), (3, 255)),  # The fixed example advertises two pages.
            'total': ((1, 2, 255), (0,)),
            'point_count': (range(10), (10, 255)),
        }[field.key]
        packet = SAMPLES[field.kind]
        for value in valid:
            with self.subTest(value=value):
                frame = self.sample_field(field, bytes([value]))
                self.assertEqual(frame.fields[field.key], value)
                self.assertEqual(self.detail_row(frame, field.first, field.last), [field.label, str(value)])
                if field.key == 'point_count':
                    # This includes nonzero data in all unused slots of a short/empty page.
                    slots = tuple(packet[start:start + 6] for start in range(6, 6 + 6 * value, 6))
                    self.assertEqual(frame.fields['point_slots'], slots)
        for value in invalid:
            with self.subTest(invalid=value):
                bad = change(packet, field.first, bytes([value]))
                with self.assertRaises(PathFormatError):
                    decode_telemetry(bad)
                previous = self.device.latest[field.kind]
                self.device.feed(bad)
                self.assertIs(self.device.latest[field.kind], previous)

    def check_point_axis(self, field):
        self.start_task()
        point, axis_name = field.key.split('_')
        index = int(point.removeprefix('point')) - 1
        axis = ('north', 'east', 'down').index(axis_name)
        start = 7 + 6 * index
        # One complete page. A distinct test profile for each axis exercises endian, sign and units.
        page = change(SAMPLES[0x93], 5, b'\x01')
        slots = [page[i:i + 6] for i in range(6, 60, 6)]
        rules = dict(path_n=dict(scale=2, signed=True, byteorder='little', unit='cm'),
                     path_e=dict(scale=0.5, signed=False, byteorder='big', unit='m'),
                     path_d=dict(scale=1, signed=True, byteorder='big', unit='mm'))
        self.receive(0x91, SAMPLES[0x91])  # B42 identifies path 9.
        for pair, metres in ((b'\xff\xfe', (-5.14, 32767, -0.002)), (b'\x01\x02', (10.26, 129, 0.258))):
            with self.subTest(pair=pair.hex()):
                slot = bytearray(slots[index])
                slot[2 * axis:2 * axis + 2] = pair
                slots[index] = bytes(slot)
                packet = change(page, field.first, pair)
                self.assertEqual(encode_path_frame(41, 1, 1, slots, sequence_base=1), packet)
                self.device.profile = Profile()
                frame = self.receive(field.kind, packet)
                self.assertEqual(frame.fields['point_slots'], tuple(slots))
                row = self.detail_row(frame, start, start + 5)
                self.assertEqual(row[:8], ['点', str(index + 1), *slots[index].hex(' ').upper().split()])
                self.assertEqual(row[8:], ['北', '待定标', '东', '待定标', '下', '待定标'])
                self.device.profile = Profile(rx=rules, path_sequence_base=1)
                frame = self.receive(field.kind, packet)
                line = self.state.mission.guidance.pages[9].line
                self.assertEqual(len(line), 9)
                self.assertAlmostEqual(line[index][axis], metres[axis])
                row = self.detail_row(frame, start, start + 5)
                col = row.index('北东下'[axis])
                self.assertEqual(row[col + 1:col + 3], [f'{metres[axis]:g}', 'm'])


# Word's three status tables, in D0..D7 order. Reserved bits have no display meaning.
BITS = {
    51: (('jetson_online', 'Jetson'), ('mcua_online', 'MCU_A'), ('mcub_online', 'MCU_B'),
         ('auto', '自动'), ('manual', '手动'), ('system_fault', '系统故障'), ('reserved', ''), ('reserved', '')),
    52: (('emergency_stop', '急停'), ('ballast_release', '应急抛载已动作'), ('overdepth', '超深'),
         ('pitch', '超纵倾'), ('roll', '超横倾'), ('timeout', '超时'), ('boundary', '越界'), ('reserved', '')),
    53: (('fiber_offline', '光纤离线'), ('lora_offline', 'LoRa离线'), ('satellite_offline', '卫星离线'),
         ('mcua_comm_fault', 'MCU_A异常'), ('mcub_comm_fault', 'MCU_B异常'), ('nav_comm_fault', '导航通信异常'),
         ('any_comm_fault', '通信异常'), ('driver_comm_fault', '底层驱动异常')),
}


class StatusBitTests(ReceiverCase):
    def check_bit(self, number, bit):
        for value in (0, 1 << bit, 0xFF ^ (1 << bit)):
            with self.subTest(status=f'{value:02X}H'):
                frame = self.receive(0x91, change(SAMPLES[0x91], number, bytes([value])))
                flags = []
                for i, (_, label) in enumerate(BITS[number]):
                    active = value & (1 << i)
                    if number == 51 and i < 3:
                        flags.append(label + ('在线' if active else '离线'))
                    elif label and active:
                        flags.append(label)
                expected = '、'.join(flags) or ('未触发' if number == 52 else '正常')
                self.assertEqual(self.detail_row(frame, number, number)[1:], [f'{value:02X}H', expected])
                if number == 51:
                    healthy = value & 7 == 7 and value & 32 == 0
                    self.assertEqual(self.state.overview['navigation'], '正常' if healthy else '故障')
                elif number == 52:
                    self.assertEqual(self.state.overview['emergency'], '告警' if value & 0x7F else '正常')
                    self.assertEqual(self.state.overview['emergency_stop'], '已触发' if value & 1 else '未触发')
                    self.assertEqual(self.state.overview['emergency_release'], '已卸载' if value & 2 else '未卸载')
                else:
                    for i, link in enumerate(('fiber', 'lora', 'satellite')):
                        self.assertEqual(self.state.links[link][0], 'offline' if value & (1 << i) else 'online')


RESERVED_START = {0x90: 60, 0x91: 55, 0x92: 36, 0x93: 61}


class EnvelopeTests(unittest.TestCase):
    def check_sync(self, kind, number):
        packet = SAMPLES[kind]
        self.assertEqual(decode_telemetry(packet).kind, kind)
        self.assertEqual(packet[:2], bytes([0xEB, kind]))
        # Seal an invalid header with a valid CRC so only header validation can reject it.
        bad = change(packet, number, b'\xea' if number == 1 else b'\x94')
        with self.assertRaisesRegex(ValueError, '帧头'):
            decode_telemetry(bad)
        self.assertEqual([f.raw for f in TelemetryStream().feed(bad + packet)], [packet])
        if number == 1:
            for wrong_length in (packet[:-1], packet + b'\x00'):
                with self.assertRaisesRegex(ValueError, '长度'):
                    decode_telemetry(wrong_length)

    def check_counter(self, kind, number):
        counters = [254, 255, 0, 1]
        packets = [change(SAMPLES[kind], number, bytes([c])) for c in counters]
        self.assertEqual([frame.counter for frame in TelemetryStream().feed(b''.join(packets))], counters)

    def check_reserved(self, kind, number):
        original = decode_telemetry(SAMPLES[kind])
        reserved = bytes(range(0x80, 0x80 + 63 - number))
        frame = decode_telemetry(change(original.raw, number, reserved))
        self.assertEqual(frame.raw[number - 1:62], reserved)
        expected = dict(original.fields)
        if kind in (0x91, 0x93):
            expected['reserved'] = reserved
        self.assertEqual(frame.fields, expected)

    def check_crc(self, kind, number):
        packet = SAMPLES[kind]
        self.assertEqual(seal(packet[:62]), packet)  # Fixed, independently stored low/high CRC bytes.
        self.assertEqual(encode_telemetry(kind, packet[2], packet[3:62]), packet)
        damaged = bytearray(packet)
        damaged[number - 1] ^= 1
        with self.assertRaisesRegex(ValueError, 'CRC16'):
            decode_telemetry(damaged)
        stream = TelemetryStream()
        self.assertEqual([f.raw for f in stream.feed(damaged + packet)], [packet])
        self.assertEqual(stream.crc_errors[kind], 1)
        if number == 63:
            # B01 is fixed. Includes swapping B02 to another *valid* frame kind and flipping each reserved byte.
            for offset in range(1, 62):
                damaged = bytearray(packet)
                damaged[offset] ^= 1
                with self.subTest(byte=offset + 1), self.assertRaisesRegex(ValueError, 'CRC16'):
                    decode_telemetry(damaged)
        else:
            self.assertNotEqual(packet[62], packet[63])
            with self.assertRaisesRegex(ValueError, 'CRC16'):
                decode_telemetry(packet[:62] + packet[62:][::-1])


def register(cls, name, label, check, *args):
    """Give unittest a real selectable method for each item (including successful cases)."""
    if hasattr(cls, name):
        raise ValueError(f'重复测试项 {name}')

    def test(self):
        check(self, *args)

    test.__name__ = name
    test.__doc__ = label
    setattr(cls, name, test)


def payload_check(field):
    if field.key in {'longitude', 'latitude'}:
        return PayloadTests.check_coordinate
    if field.kind in (0x90, 0x91):
        return PayloadTests.check_scalar
    if field.kind == 0x92:
        return PayloadTests.check_echo_code if field.key == 'echo_code' else PayloadTests.check_echo_parameter
    if field.kind == 0x93:
        return PayloadTests.check_page_header if field.first < 7 else PayloadTests.check_point_axis
    raise ValueError(f'未知帧型 {field.kind:02X}')


for field in FIELDS:
    register(PayloadTests, field.test_name, field.label, payload_check(field), field)

for number, bits in BITS.items():
    for bit, (key, label) in enumerate(bits):
        register(StatusBitTests, f'test_EB91_B{number}_D{bit}_{key}', label or '预留位',
                 StatusBitTests.check_bit, number, bit)


def envelope_items(kind):
    return ((1, 1, 'sync', '同步字 EBH', EnvelopeTests.check_sync),
            (2, 2, 'kind', '遥测帧型', EnvelopeTests.check_sync),
            (3, 3, 'counter', '循环码回绕', EnvelopeTests.check_counter),
            (RESERVED_START[kind], 62, 'reserved', '预留区', EnvelopeTests.check_reserved),
            (63, 63, 'crc_low', 'CRC16 低字节', EnvelopeTests.check_crc),
            (64, 64, 'crc_high', 'CRC16 高字节', EnvelopeTests.check_crc))


for kind in SAMPLES:
    for first, last, key, label, check in envelope_items(kind):
        position = span(first, last).replace('–', '_')
        register(EnvelopeTests, f'test_EB{kind:02X}_{position}_{key}', label, check, kind, first)


class CoverageTests(unittest.TestCase):
    def test_each_byte_and_item_is_accounted_for(self):
        """四种帧的 B01–B64 均有归属，字段、状态位与帧结构用例均可独立发现。"""
        loader = unittest.TestLoader()
        self.assertCountEqual(loader.getTestCaseNames(PayloadTests), [f.test_name for f in FIELDS])
        bit_positions = [name.split('_')[2:4] for name in loader.getTestCaseNames(StatusBitTests)]
        self.assertCountEqual(bit_positions, [[f'B{byte}', f'D{bit}'] for byte in (51, 52, 53) for bit in range(8)])
        self.assertEqual(len(loader.getTestCaseNames(EnvelopeTests)), 24)
        self.assertEqual({f.kind for f in FIELDS}, set(SAMPLES))
        for kind, count in ((0x90, 38), (0x91, 51), (0x92, 32), (0x93, 30)):
            with self.subTest(frame=f'EB{kind:02X}'):
                fields = [f for f in FIELDS if f.kind == kind]
                self.assertEqual(len(fields), count)
                self.assertEqual(len({f.key for f in fields}), count)
                self.assertTrue(all(bool(f.editor) == bool(f.query_group) for f in fields))
                self.assertEqual({f.key for f in fields if f.query_group},
                                 {f.key for f in fields if f.key.startswith('target_')})
                ranges = [(f.first, f.last) for f in fields] + [(a, b) for a, b, *_ in envelope_items(kind)]
                self.assertCountEqual([i for a, b in ranges for i in range(a, b + 1)], range(1, 65))
