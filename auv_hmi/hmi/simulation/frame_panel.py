"""Boat-side field editors and one independent transmitter per V1.1 downlink frame."""

from functools import partial
import struct

from PySide6.QtCore import QObject, Qt, QTimer

from hmi.protocol.control_decoder import decode_control
from hmi.protocol.frame_decoder import RPM_BYTEORDER, TELEMETRY_SLOTS, T1_FIELDS, T2_FIELDS, decode_telemetry
from hmi.protocol.frame_encoder import COMBO_CODES, EMPTY_PARAMS, PARAM_SIZE, POINTS_PER_PAGE, SWITCH_CODES, T1, T2, T3, T4
from hmi.protocol.parameters import DIRECT_COUNT, GROUP_CODES, PATH_AXES
from hmi.ui.components.wire_panels import ENUMS, T1_LABELS, T2_LABELS
from .wire_boat import PERIOD_MS, initial_payloads
from .wire_web import RAW_EXAMPLES


TITLES = {T1: '导航与机构', T2: '传感器与引导', T3: '指令回报', T4: '路径分包'}
ECHO_CODES = (0, *(c for c in COMBO_CODES if c != GROUP_CODES['Controller']), *SWITCH_CODES)
PARAMS = tuple(f'P{i}' for i in range(1, PARAM_SIZE + 1))
MAX_INTERVAL = 2_147_483_647  # QTimer interval in milliseconds is a signed int.


def point_fields():
    for i in range(POINTS_PER_PAGE):
        for axis, (axis_key, title) in enumerate(zip(PATH_AXES, '北东下')):
            yield i, axis_key, f'{i+1}_{axis_key}', f'点 {i+1} · {title}', 7 + i * 6 + axis * 2


def field(key, label, first, last=None, low=0, high=255, **extra):
    span = f'B{first:02}' + (f'～B{last:02}' if last is not None else '')
    return dict(key=key, label=label, slot=span, min=low, max=high, **extra)


class FramePanel(QObject):
    def __init__(self, bench):
        super().__init__(bench)
        self.bench, self.boat = bench, bench.boat
        self.base = self.boat.profile.path_sequence_base
        if self.base is None:
            self.base = 1  # Editor convention when a profile does not specify the package numbering.
        self.axes = {key: self.boat.profile.rx.get(key, DIRECT_COUNT) for key in PATH_AXES}
        self.schema = self._schema()
        self.fields = {kind: {f['key']: f for f in spec['fields']} for kind, spec in self.schema.items()}
        self.echo = (0, EMPTY_PARAMS)
        self.path = (self.base, 1, ())
        self.automatic = {T3: True, T4: bool(self.boat.path_pages)}
        self.periods = {T1: PERIOD_MS, T2: PERIOD_MS, T3: PERIOD_MS, T4: 200}
        self.enabled = {T1, T2, T3}
        if self.boat.path_pages:
            self.enabled.add(T4)
        self.timers = {}
        for kind in TITLES:
            timer = QTimer(self, timerType=Qt.TimerType.PreciseTimer)
            timer.timeout.connect(partial(self.send, kind))
            self.timers[kind] = timer
        self.counts = dict.fromkeys(TITLES, 0)
        self.last = {}
        self.page_index = 0
        bench.use_frame_panel(self)

    def _schema(self):
        examples = initial_payloads()
        fields = {T1: [field('longitude', '经度', 4, 11, -180, 180, fraction=True, example=121.06),
                       field('latitude', '纬度', 12, 19, -90, 90, fraction=True, example=37.05)], T2: []}
        for kind, keys, labels in ((T1, T1_FIELDS, T1_LABELS), (T2, T2_FIELDS, T2_LABELS)):
            for key, label in zip(keys, labels, strict=True):
                slot = TELEMETRY_SLOTS[kind][key]
                width = slot.stop - slot.start
                last = slot.stop if width > 1 else None
                names = ENUMS.get(key)
                if key == 'mast_direction':
                    names = ('升起', '放下')
                if key == 'actual_level':
                    label = '泵实际水位（前、后舱共用）'
                raw = int.from_bytes(examples[kind][slot.start - 3:slot.stop - 3], RPM_BYTEORDER)
                high = len(names) - 1 if names else (1 << (width * 8)) - 1
                fields[kind].append(field(key, label, slot.start + 1, last, choices=names,
                                          high=high, example=RAW_EXAMPLES.get(key, raw)))
        fields[T3] = [field('code', '回报功能码', 4, codes=ECHO_CODES, example=GROUP_CODES['Depth']),
                      *(field(key, key, pos, example=60 if pos == 5 else 0) for pos, key in enumerate(PARAMS, 5))]
        fields[T4] = [field('sequence', '分包序号', 4, low=self.base, example=self.base), field('total', '分包总数', 5, low=1, example=1),
                      field('count', '本包有效点数', 6, high=POINTS_PER_PAGE, example=3)]
        for i, axis, key, label, pos in point_fields():
            low = -32768 if self.axes[axis].signed else 0
            example = {'path_n': 80*i, 'path_e': 10*i, 'path_d': i+1}[axis] if i < 3 else 0
            fields[T4].append(field(key, label, pos, pos+1, low, low+65535, point=i+1, example=example))
        return {kind: dict(kind=kind, title=f'EB {kind:02X} · {title}', fields=fields[kind]) for kind, title in TITLES.items()}

    def open(self):
        self.suspend()
        self.counts = dict.fromkeys(TITLES, 0)
        self.last.clear()
        self.page_index = 0
        for kind in TITLES:
            if kind in self.enabled and self.send(kind):
                self.timers[kind].start(self.periods[kind])

    def stop_all(self):
        self.enabled.clear()
        self.suspend()

    def suspend(self):
        for timer in self.timers.values():
            timer.stop()

    def _path_values(self, sequence, total, slots):
        values = dict(sequence=sequence, total=total, count=len(slots))
        for i, axis, key, _, pos in point_fields():
            start = (pos - 7) % 6
            rule = self.axes[axis]
            values[key] = int.from_bytes(slots[i][start:start+2], rule.byteorder, signed=rule.signed) if i < len(slots) else 0
        return values

    def values(self, kind):
        if kind == T1:
            lon, lat = struct.unpack_from('<dd', self.boat.data[T1])
            return dict(longitude=lon, latitude=lat, **{k: self.boat.raw_field(k) for k in T1_FIELDS})
        if kind == T2:
            return {k: self.boat.raw_field(k) for k in T2_FIELDS}
        if kind == T3:
            code, params = (self.boat.data[T3][0], self.boat.data[T3][1:32]) if self.automatic[T3] else self.echo
            return dict(code=code, **dict(zip(PARAMS, params, strict=True)))
        if self.automatic[T4] and self.boat.path_pages:
            index = (self.page_index - 1) % len(self.boat.path_pages) if T4 in self.last else 0
            return self._path_values(self.base + index, len(self.boat.path_pages), self.boat.path_pages[index])
        return self._path_values(*self.path)

    def status(self, kind):
        packet = self.last.get(kind)
        return dict(running=self.timers[kind].isActive(), enabled=kind in self.enabled, interval=self.periods[kind], sent=self.counts[kind],
                    counter=packet[2] if packet else None, crc=f'{int.from_bytes(packet[-2:], "little"):04X}H' if packet else None,
                    automatic=self.automatic.get(kind), values=self.values(kind))

    def send(self, kind):
        if not self.bench.connected:
            self.suspend()
            return False
        if kind in (T1, T2):
            packet = self.boat.reading_frame(kind)
        elif kind == T3:
            packet = self.boat.echo_frame(None if self.automatic[T3] else self.echo)
        elif self.automatic[T4]:
            pages = self.boat.path_pages
            if not pages:
                return True  # The straight leg has no EB 93 pages to send.
            index = self.page_index % len(pages)
            packet = self.boat.path_frame(index + self.base, len(pages), pages[index], self.base)
            self.page_index = (index + 1) % len(pages)
        else:
            packet = self.boat.path_frame(*self.path, self.base)
        if not self.bench.send_packet(packet):
            return False
        self.last[kind] = packet
        self.counts[kind] += 1
        return True

    def _edit(self, kind, changes, automatic):
        if not isinstance(changes, dict) or changes.keys() - self.fields[kind].keys():
            raise ValueError('请按当前帧的协议字段设置参数')
        if type(automatic) is not bool or (kind not in self.automatic and automatic):
            raise ValueError('帧数据来源无效')
        if kind == T4 and automatic and not self.boat.path_pages:
            raise ValueError('还没有艇端规划路径，请选择手动分包')
        if automatic and changes:
            raise ValueError('手动填写参数时请选择手动模式')
        # Validate the entire draft before applying any fields or changing a running timer.
        for key, value in changes.items():
            spec = self.fields[kind][key]
            valid_type = type(value) in (int, float) if spec.get('fraction') else type(value) is int
            if not valid_type or not spec['min'] <= value <= spec['max']:
                raise ValueError(f'{spec["slot"]} {spec["label"]} 超出范围或数值格式不符（{spec["min"]}～{spec["max"]}）')
        values = self.values(kind) | changes
        if kind in (T1, T2):
            for key, value in changes.items():
                if key in ('longitude', 'latitude'):
                    self.boat.edit_reading(key, value)
                else:
                    self.boat.edit_raw(key, value)
        elif kind == T3 and not automatic:
            code = values['code']
            params = bytes(values[key] for key in PARAMS)
            if code not in ECHO_CODES or (code not in COMBO_CODES and any(params)):
                raise ValueError('请选择支持的功能码，空闲和开关回报的 P1～P31 应为 0')
            self.echo = code, params
        elif kind == T4 and not automatic:
            sequence, total = values['sequence'], values['total']
            if not 0 <= sequence - self.base < total:
                raise ValueError(f'分包序号应在 {self.base}～{self.base+total-1} 之间')
            slots = [bytearray() for _ in range(values['count'])]
            for i, axis, key, _, _ in point_fields():
                if i < len(slots):
                    rule = self.axes[axis]
                    slots[i].extend(values[key].to_bytes(2, rule.byteorder, signed=rule.signed))
            self.path = sequence, total, tuple(map(bytes, slots))
        if kind in self.automatic:
            self.automatic[kind] = automatic

    def operate(self, request):
        op = request.get('operation')
        if op == 'stopAll':
            self.stop_all()
            return {}
        kind = request.get('kind')
        if type(kind) is not int or kind not in TITLES or op not in ('once', 'start', 'stop'):
            raise ValueError('请选择帧和发送方式')
        timer = self.timers[kind]
        if op == 'stop':
            self.enabled.discard(kind)
            timer.stop()
        else:
            if op == 'once' and not self.bench.connected:
                raise ValueError('模拟艇链路未连接')
            interval = request.get('interval', self.periods[kind])
            if type(interval) is not int or not 1 <= interval <= MAX_INTERVAL:
                raise ValueError(f'发送周期需为 1～{MAX_INTERVAL} 毫秒的整数')
            self._edit(kind, request.get('values', {}), request.get('automatic', self.automatic.get(kind, False)))
            if self.bench.connected and (op == 'once' or not timer.isActive()) and not self.send(kind):
                raise ValueError('发送失败，请检查模拟艇链路')
            if op == 'start':
                self.enabled.add(kind)
                self.periods[kind] = interval
                if self.bench.connected:
                    timer.start(interval)
        return self.status(kind)

    def describe_event(self, event):
        """Only the simulator's history is formatted here. Direction distinguishes both EB 90 frames."""
        title, text = event['类型'], event['内容']
        if not isinstance(text, str) or (title != '遥控帧' and not title.startswith('遥测 EB ')):
            return event
        packet = bytes.fromhex(text)
        if title == '遥控帧':
            frame = decode_control(packet)
            content = {'循环码': frame.counter, '四轴': list(frame.axes), '开关功能码': f'{frame.switch_code:02X}H',
                       '组合功能码': f'{frame.combo_code:02X}H', 'P1～P31': list(frame.params)}
            checksum = packet[40:42]
        else:
            frame = decode_telemetry(packet)
            f = frame.fields
            content = {'循环码': frame.counter}
            if frame.kind == T3:
                content.update({'回报功能码': f'{f["echo_code"]:02X}H', 'P1～P31': list(f['params'])})
            else:
                values = self._path_values(f['sequence'], f['total'], f['point_slots']) if frame.kind == T4 else f
                content.update({s['slot']+' '+s['label']: values[s['key']] for s in self.schema[frame.kind]['fields']
                                if s.get('point', 0) <= f.get('point_count', 0)})
            checksum = packet[-2:]
        content['CRC16'] = f'{int.from_bytes(checksum, "little"):04X}H'
        return {**event, '方向': '艇端接收' if title == '遥控帧' else '艇端发送', '内容': content}
