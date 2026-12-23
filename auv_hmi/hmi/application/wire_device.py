"""Qt-thread adapter for a PC-side V1.1 link. Transport and simulator share this entry point."""

from collections import deque
from dataclasses import dataclass
from datetime import datetime
from time import monotonic

from PySide6.QtCore import QObject, QTimer, Signal

from hmi.application.buoyancy_feedback import BuoyancyTelemetry
from hmi.application.mechanism_feedback import MechanismFeedback
from hmi.application.mission_guidance import GUIDANCE_TIMEOUT_S
from hmi.application.mission_telemetry import FIX_TIMEOUT_S
from hmi.application.tuning_device import TuningReply
from hmi.application.wire_echo import EchoLedger
from hmi.protocol.frame_decoder import T1, T2, T3, T4, TelemetryStream
from hmi.protocol.frame_encoder import (
    BENCH_AXES, CONFIG_QUERY_PARAMS, EMPTY_PARAMS, MISSION_ROUTE_CODE, encode_command, octets,
)
from hmi.protocol.parameters import GROUP_CODES, GUIDANCE_METRICS, NUMERIC, SWITCHES, TARGETS, Profile

LINK_NAMES = ('无', '光纤', 'LoRa', '卫星')
LINK_KEYS = ('fiber', 'lora', 'satellite')  # EB 91 B53 bits 0–2, B54 codes 1–3.
SAFE_NAMES = ('急停', '应急抛载已动作', '超深', '超纵倾', '超横倾', '超时', '越界')
PARTS = ('forward_port_foil', 'forward_starboard_foil', 'aft_port_foil', 'aft_starboard_foil',
         'sim_servo_3', 'sim_servo_4', 'servo_9', 'servo_10', 'sim_servo_1', 'sim_servo_2')
PROTECTIONS = {GROUP_CODES[g]: g for g in ('DepthProtection', 'TimeoutProtection', 'AttitudeProtection')}
DEFAULT_REPLY_FRAMES = 5
DEFAULT_REPLY_IDLE_MS = 1000
NO_MISSION_FIX = '当前无有效艇位，无法确定任务原点'
NO_MISSION_ROUTE = '任务航线未获确认，请在第三屏重新点击航线'


@dataclass
class MissionRouteSelection:
    confirmed: bool | None = None  # None while waiting for the 38H reply.


@dataclass
class Command:
    title: str
    code: int
    params: bytes
    values: dict
    done: object
    route_selection: MissionRouteSelection | None = None
    counter: int = 0


class WireDevice(QObject):
    status_changed = Signal(str)
    frame_received = Signal(object)
    protection_received = Signal(int, object)
    deployment_preview_changed = Signal(object)
    connection_lost = Signal()
    controller_functions = ()
    controller_pages = ()

    def __init__(self, state, *, profile=None, axes=None, source='真实',
                 reply_frames=DEFAULT_REPLY_FRAMES, timeout_ms=DEFAULT_REPLY_IDLE_MS, clock=monotonic):
        super().__init__(state)
        if type(reply_frames) is not int or reply_frames < 1:
            raise ValueError('回报等待帧数必须为正整数')
        if type(timeout_ms) is not int or timeout_ms < 1:
            raise ValueError('回报停传超时毫秒数必须为正整数')
        self.state, self.source, self.clock = state, source, clock
        self.profile = profile or Profile()
        self.axes = octets(BENCH_AXES if axes is None else axes, 4, '摇杆轴')
        self.ledger = EchoLedger(state.command_exchange.emit)
        self.stream = TelemetryStream()
        self.latest, self.last_rx, self.queue = {}, {}, deque()
        self.reply_frames = reply_frames
        self.reply_idle_s = timeout_ms / 1000
        self.writer = self.writing = self.active = None
        self.pending_row = None
        self.early = None
        self.counter = self.sequence = self.generation = 0
        self.last_status = None
        self.last_valid_coordinates = {}
        self.confirmed_protections = {}
        self.deployment_preview = None
        self.path_note = ''
        self.wait_path_start = False
        self.guidance_frame = self.mission_starting = None
        self.mission_route_selection = None
        self.titles = {}
        self.link = ''
        self.connection_label = 'V1.1 · 未连接'
        self.axes_pending = False
        self.timer = QTimer(self, interval=15)
        self.timer.timeout.connect(self.tick)

    def set_status(self, label):
        if label != self.connection_label:
            self.connection_label = label
            self.status_changed.emit(label)

    def attach(self, label, writer):
        self.detach()
        self.generation += 1
        self.link, self.writer = label, writer
        self.stream = TelemetryStream()
        self.counter = 0
        self.set_status(f'{label} · 已连接')
        self.next_heartbeat = self.clock()+1
        self.timer.start()

    def detach(self, reason='连接已断开'):
        self.timer.stop()
        was_connected = self.writer is not None
        tasks = list(self.queue)
        if self.writing is not None:
            tasks.append(self.writing)
        if self.active is not None:
            tasks.append(self.active)
        self.queue.clear()
        self.axes_pending = False
        self.latest.clear()
        self.last_rx.clear()
        self.last_status = None
        self.last_valid_coordinates.clear()
        self.confirmed_protections.clear()
        if self.deployment_preview is not None:
            self.deployment_preview = None
            self.deployment_preview_changed.emit(None)
        self.path_note = ''
        self.wait_path_start = False
        self.guidance_frame = None
        self.stream.buffer.clear()
        self.writer = self.writing = self.active = self.pending_row = None
        self.early = None
        self.ledger.disconnect()
        if self.mission_route_selection is not None:
            self.mission_route_selection.confirmed = False
        if self.mission_starting is not None:
            self.mission_starting = None
            self.state.mission.cancel_start()
        if was_connected:
            if self.state.mission.guidance.source == self.source:
                self.state.mission.guidance.reset()
            self.state.mission.lose_fix()
            self.state.publish_overview({'longitude': None, 'latitude': None, 'fix_valid': False,
                                         'primary_link': 'none', **dict.fromkeys(LINK_KEYS, 'waiting')}, self.source)
            self.connection_lost.emit()
        self.set_status(f'{self.link or "V1.1"} · {reason}')
        for task in tasks:
            if task.done:
                task.done(TuningReply(error=reason))

    def request(self, send, done, *, command_title=None, command_code=None):
        # The session owns the queue, timeout and first-screen row.
        try:
            send(done)
        except (ValueError, OSError) as exc:
            done(TuningReply(error=str(exc)))

    def query_parameters(self, target, done):
        group = target[0]
        code = GROUP_CODES.get(group)
        if code in PROTECTIONS:
            self.submit(code, CONFIG_QUERY_PARAMS, self.titles.get(group, group) + '查询', done)
            return
        if group not in TARGETS:
            done(TuningReply(values={}, detail='V1.1 常发遥测未定义该组目标值'))
            return
        frame = self.latest.get(TARGETS[group][0])
        if frame is None:
            done(TuningReply(values={}, detail='等待该组艇端目标遥测'))
            return
        values, raw = self.profile.target_values(group, frame)
        age = max(0.0, self.clock() - frame.received_at)
        detail = f'艇端目标 · EB {frame.kind:02X} · {age:.2f} 秒前'
        if raw:
            detail += ' · 未定标项显示原码'
        if group == 'ServoAngles' and not self.profile.tail_target_confirmed:
            detail += ' · 垂直尾舵 B56 编号待核'
        done(TuningReply(values=values, detail=detail))

    def submit_switch(self, name, done):
        code = SWITCHES[name.removeprefix('btn')]
        self.submit(code, EMPTY_PARAMS, self.titles.get(name, name), done)

    def select_mission_route(self, route_number, done):
        selection = self.mission_route_selection = MissionRouteSelection()

        def send(receive):
            identifier = int(route_number)
            if not 1 <= identifier <= 255:
                raise ValueError('航线号须在 1～255 之间')
            params = bytes((identifier,)) + EMPTY_PARAMS[1:]
            self.submit(MISSION_ROUTE_CODE, params, f'任务航线给定 {route_number}', receive)

        def complete(reply):
            selection.confirmed = not reply.error
            if self.mission_route_selection is selection:
                done(reply)

        self.request(send, complete)

    def save_parameters(self, target, values, done):
        group = target[0]
        params = self.profile.parameters(group, values)
        self.submit(GROUP_CODES[group], params, self.titles.get(group, group),
                    done, values)

    def set_axes(self, axes):
        self.axes = octets(axes, 4, '摇杆轴')

    def send_axes(self, axes=None):
        if self.writer is None:
            return
        if axes is not None:
            self.set_axes(axes)
        self.axes_pending = True
        self.tick()

    def submit(self, code, params, title, done=None, values=None):
        mission = self.state.mission
        origin = route_selection = None
        if code == SWITCHES['StartMission']:
            fix = self.latest.get(T1)
            if fix is None or self.clock() - fix.received_at >= FIX_TIMEOUT_S:
                raise ValueError(NO_MISSION_FIX)
            origin = (fix.fields['longitude'], fix.fields['latitude'])
            if None in origin or mission.position != origin or mission.fix_source != self.source:
                raise ValueError(NO_MISSION_FIX)
            route_selection = self.mission_route_selection
            if route_selection is not None and route_selection.confirmed is False:
                raise ValueError(NO_MISSION_ROUTE)
        elif code == SWITCHES['EndMission']:
            encode_command(0, self.axes, code, params)
            # Freeze the local track even if the connection drops before the end command can be sent.
            self.mission_starting = self.guidance_frame = None
            mission.end()
        if self.writer is None:
            raise OSError('测控链路未连接')
        if len(self.queue) >= 32:
            raise ValueError('指令队列已满')
        encode_command(0, self.axes, code, params)  # validate before accepting the request
        task = Command(title, code, bytes(params), dict(values or {}), done, route_selection)
        self.queue.append(task)
        if origin is not None:
            self.mission_starting = task
            self.guidance_frame = None
            self.path_note = ''
            self.wait_path_start = False
            mission.start(origin, self.source)
        self.tick()

    def _expire_reply(self, *, idle=False):
        task, row = self.active, self.pending_row
        self.active = self.pending_row = None
        if idle:
            detail = f'连续 {self.reply_idle_s:g} 秒未收到新的 EB 92'
        else:
            detail = f'已等待 {self.reply_frames} 帧有效 EB 92，未收到匹配回报'
        self.ledger.timeout(row, detail)
        if self.profile.foilcraft_v11 and task.code == SWITCHES['StartMission']:
            self.state.mission.cancel_start()
        if task.done:
            task.done(TuningReply(error=f'{row.status}（{detail}）'))

    def tick(self):
        if self.writer is None or self.early is not None:
            return
        now = self.clock()
        if self.profile.foilcraft_v11 and now >= self.next_heartbeat:
            self.axes_pending = True
            self.next_heartbeat = now+1
        row = self.pending_row
        if row is not None and row.waiting and now >= self.reply_deadline:
            self._expire_reply(idle=True)
        if self.writing is None:
            if self.queue and self.active is None:
                task = self.queue.popleft()
                # The selection was queued ahead of this start and has completed.
                if task.route_selection is not None and not task.route_selection.confirmed:
                    if self.mission_starting is task:
                        self.mission_starting = None
                        self.state.mission.cancel_start()
                    if task.done:
                        task.done(TuningReply(error=NO_MISSION_ROUTE))
                    return
                self.writing = task
                self.axes_pending = False  # The discrete frame already carries the latest four axes.
            elif self.axes_pending:
                self.writing = Command('摇杆/心跳', 0, EMPTY_PARAMS, {}, None)
                self.axes_pending = False
            else:
                return
            self.writing.counter = self.counter
            self.wire = encode_command(self.counter, self.axes, self.writing.code, self.writing.params)
            self.offset = 0
            self.write_deadline = now + 3
        if now >= self.write_deadline:
            self.detach('发送超时，已取消未完成帧')
            return
        task, row = self.writing, self.pending_row
        # A synchronous reply from the final write belongs to the just-sent command.
        early = self.early = []
        try:
            count = self.writer(self.wire[self.offset:])
            if type(count) is not int or not 0 <= count <= len(self.wire)-self.offset:
                raise OSError('传输层写入失败')
        except OSError as exc:
            self.detach(str(exc))
            return
        finally:
            self.early = None
        if self.writing is not task:  # transport may report disconnect synchronously inside write()
            return
        self.offset += count
        if self.offset == len(self.wire):
            self.writing = None
            if self.mission_starting is task:
                self.mission_starting = None
            self.counter = (self.counter + 1) & 255
            self.state.record_communication('发送', self.link, self.source, '遥控帧', self.wire)
            if task.code:
                self.active = task
                self.reply_remaining = self.reply_frames
                self.reply_deadline = self.clock() + self.reply_idle_s
                row = self.ledger.sent(task.title, task.code, task.params)
                if self.active is not task:  # A slot may disconnect while the sent row is published.
                    return
                self.pending_row = row
            elif task.done:
                task.done(TuningReply())
        for frame in early:
            self._echo(frame, row)

    def feed(self, data):
        if self.writer is None:
            return
        errors = sum(self.stream.crc_errors.values())
        format_errors = sum(self.stream.format_errors.values())
        row = self.pending_row  # A reply may queue another send while processing this RX batch.
        for frame in self.stream.feed(data, received_at=self.clock()):
            previous = self.latest.get(frame.kind)
            self.latest[frame.kind] = frame
            self.last_rx[frame.kind] = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            self.state.record_communication('接收', self.link, self.source, f'遥测 EB {frame.kind:02X}', frame.raw)
            if frame.kind == T3:
                # B03 is shared by several telemetry kinds. Count samples, not counter gaps.
                if previous is None or frame.raw != previous.raw:
                    if self.early is None:
                        self._echo(frame, row)
                    elif len(self.early) < 64:
                        self.early.append(frame)
            elif frame.kind == T4:
                self.path_note = self._path_page(frame)
            else:
                self._telemetry(frame)
                if frame.kind == T2:
                    self._guidance(frame)
            self.frame_received.emit(frame)
        if sum(self.stream.crc_errors.values()) != errors:
            self.state.record_communication('接收', self.link, self.source, 'CRC16 错误计数', dict(self.stream.crc_errors))
        if sum(self.stream.format_errors.values()) != format_errors:
            self.state.record_communication('接收', self.link, self.source, '分包格式错误计数', dict(self.stream.format_errors))

    def _foil_status(self, f, values):
        flags, phase, mode, route, index, total, lo, hi = f['reserved']
        if flags & 0xfc != 0x40:
            return
        modes = {1:'待命', 2:'水下', 3:'起滑', 4:'水翼', 5:'入水', 6:'应急'}
        phases = ('待命','已注册','水下跟踪','转水翼','水翼跟踪','转水下','任务结束','任务异常')
        stage = f'T{phase} {phases[phase]}' if phase < len(phases) else '等待任务状态'
        current = f'S{mode} {modes[mode]}' if mode in modes else '等待模态'
        if mode in (2, 4):
            values['mode'] = dict(current=modes[mode])
        if mode in (3, 5):
            start, end = ('水下', '水翼') if mode == 3 else ('水翼', '水下')
            values['mode'] = dict(current=start, target=end)
        distance = lo + 256*hi
        remaining = f'{distance/10:.1f} m' if distance != 65535 else '待定位'
        number = f['waypoint']
        lines = [f'{current} · {stage}']
        if total:
            lines.append(f'航线 {route:02}  已到达 {index}/{total}')
            if number:
                lines.append(f'目标 {number:02}  距离 {remaining}')
                if 'cross_track' in values:
                    lines.append(f"横向偏差 {values['cross_track']:+.2f} m")
        values.update(message='\n'.join(lines), mission_summary='   |   '.join(lines),
                      mission_progress=(route, index, total, number, phase),
                      main_mode=mode, mechanics='有反馈' if flags & 2 else '待反馈',
                      navigation='正常' if flags & 1 else '无有效定位',
                      emergency='告警' if mode == 6 else '未锁存' if mode in modes else '未知',
                      energy='未提供', emergency_stop='未提供', emergency_release='未提供')
        if self.source == '模拟' and f['main_link'] not in (1,2,3):
            values['primary_link'] = 'none'
            values.update(dict.fromkeys(LINK_KEYS, 'unused'))
        elif f['main_link'] in (1,2,3):
            values['primary_link'] = LINK_KEYS[f['main_link']-1]
            for i, key in enumerate(LINK_KEYS):
                values[key] = 'offline' if f['comm_status'] & (1 << i) else 'online'

    def _guidance(self, frame):
        mission = self.state.mission
        if not mission.active or mission.task_source != self.source or self.mission_starting is not None:
            return
        f = frame.fields
        if self.profile.foilcraft_v11 and (not f['waypoint'] or f['reserved'][0] & 0xfc != 0x40):
            if mission.guidance.current and not mission.guidance.stale:
                mission.guidance.expire()
            return
        guide = mission.guidance
        previous, self.guidance_frame = self.guidance_frame, frame
        if previous and guide.source == self.source:
            old_path = previous.fields['path_id']
            replaced = old_path == f['path_id'] and any(previous.fields[k] != f[k] for k in ('waypoint', 'path_type'))
            if (replaced or old_path != f['path_id'] or f['guidance'] not in (1, 2) or guide.stale
                    or frame.received_at - previous.received_at >= GUIDANCE_TIMEOUT_S):
                if guide.discard_path(old_path, partial_only=not replaced):
                    self.wait_path_start = True
        report = {k: f[k] for k in ('path_id', 'waypoint', 'path_type', 'guidance', 'arrival')}
        report.update(origin=mission.origin, task=mission.task_id)
        report['guidance_mode'] = self.profile.guidance_modes.get(f['guidance_mode'], f['guidance_mode'])
        report.update({key: self.profile.metres(key, f[key]) for key in GUIDANCE_METRICS})
        if self.profile.foilcraft_v11 and f['reserved'][0] & 0xfc == 0x40:
            distance = int.from_bytes(f['reserved'][6:], 'little')
            report['waypoint_distance'] = distance / 10 if distance != 65535 else None
        self.state.report_mission_guidance(report, self.source)

    def _path_page(self, frame):
        # EB 93 has no path ID. Bind at receive time, only to a live EB 91 on this connection.
        mission = self.state.mission
        t2 = self.guidance_frame
        guide = mission.guidance
        if (not mission.active or t2 is None or frame.received_at - t2.received_at >= GUIDANCE_TIMEOUT_S or guide.stale
                or guide.source != self.source or not guide.current or guide.current['path_id'] != t2.fields['path_id']):
            return '等待本次任务当前连接的遥测二 B42 路径编号，本包仅保留原码'
        path_id = t2.fields['path_id']
        prefix = f'遥测二 B42 路径 {path_id} · '
        if t2.fields['guidance'] not in (1, 2) or t2.fields['path_type'] not in (1, 2):
            return prefix + '等待有效的曲线或盘旋引导，本包仅保留原码'
        base = self.profile.path_sequence_base
        if base is None:
            return prefix + '分包序号起点待确认'
        f = frame.fields
        index = f['sequence'] - base
        if not 0 <= index < f['total']:
            self.stream.format_errors[T4] += 1
            return prefix + f'分包序号与配置的起始值 {base} 不符'
        if self.wait_path_start and index != 0:
            return prefix + '上次分包已中断，等待本路径首包'
        points = [self.profile.path_point(slot) for slot in f['point_slots']]
        if any(n is None or e is None for n, e, _ in points):
            return prefix + '路径点北、东坐标待定标'
        self.wait_path_start = False
        self.state.report_mission_path(dict(path_id=path_id, sequence=index, total=f['total'], points=points), self.source)
        pages = guide.pages[path_id]
        progress = f'已收 {len(pages.pages)}/{pages.total} 包'
        if len(pages.pages) == pages.total:
            progress += f'，共 {len(pages.line)} 点'
        if guide.origin is None:
            progress += ' · 等待 WGS84 任务原点'
        return prefix + progress

    def _echo(self, frame, row):
        code, params = frame.fields['echo_code'], frame.fields['params']
        if row is not self.pending_row or (row is not None and not row.waiting):
            row = None
        if row is not None and frame.received_at >= self.reply_deadline:
            self.ledger.receive(code, params, None)
            self._expire_reply(idle=True)
            return
        # 水翼艇扩展。B04=0 不会被普通 V1.1 接收端当成成功回报。
        if (self.profile.foilcraft_v11 and row and not code and frame.raw[35:38] == b'FC!'
                and frame.raw[38] == row.sent_code and params == row.params
                and frame.raw[39] == self.active.counter):
            detail = frame.raw[40:62].rstrip(b'\0').decode('utf8', errors='replace')
            task, self.active, self.pending_row = self.active, None, None
            row.waiting, row.response_failed = False, True
            self.ledger.update(row, 0, '艇端拒绝', detail)
            if task.code == SWITCHES['StartMission']:
                self.state.mission.cancel_start()
            if task.done:
                task.done(TuningReply(error='艇端拒绝 · '+detail))
            return
        matched = self.ledger.receive(code, params, row)
        if row is None or row is not self.pending_row:
            return
        if matched is None:
            self.reply_remaining -= 1
            if self.reply_remaining == 0:
                self._expire_reply()
            else:
                self.reply_deadline = max(self.reply_deadline, frame.received_at + self.reply_idle_s)
            return

        task, self.active, self.pending_row = self.active, None, None
        if code == GROUP_CODES['Deployment']:
            # The automatic 23H echo has a shared command angle. Manual P2 is a direction.
            rule = self.profile.control_rule('editDeploymentAngle')
            angle = (rule.decode(params[1]) if rule else params[1]) if params[0] == 0 else None
            self.deployment_preview = angle
            self.deployment_preview_changed.emit(angle)
        protection = None
        if code in PROTECTIONS:
            group = PROTECTIONS[code]
            protection = {'combo' + group + 'Enabled': ('禁用', '启用')[params[0]]}
            for key, pos, width in NUMERIC[group]:
                raw = params[pos - 1:pos - 1 + width]
                rule = self.profile.tx.get(key)
                protection[key] = rule.decode(raw) if rule else str(raw[0])
            self.confirmed_protections[code] = protection
            self.protection_received.emit(code, protection)
        if task.done:
            values = protection if protection is not None and task.params == CONFIG_QUERY_PARAMS else task.values
            task.done(TuningReply(values=values, detail='已响应'))

    def _telemetry(self, frame):
        self.sequence += 1
        fields = frame.fields
        values = {key: self.profile.telemetry_value(key, fields[key]) for key in self.profile.rx
                  if key in fields and fields[key] != self.profile.missing_raw.get(key)}
        if frame.kind == T1:
            if self.profile.foilcraft_v11:
                for part, angle in zip(('forward_deployment', 'aft_deployment'), frame.raw[59:61]):
                    if angle != 255:
                        self._position(part, angle)
                        values[part] = angle
                limit = frame.raw[61]
                values['pitch_limit'] = values['roll_limit'] = limit if limit != 255 else None
            if self.profile.direct_counts:
                for key in ('heading', 'pitch', 'roll', 'depth', 'rpm_front', 'rpm_rear'):
                    values.setdefault(key, fields[key])
            lon, lat = fields['longitude'], fields['latitude']
            values.update(longitude=lon, latitude=lat, fix_valid=lon is not None and lat is not None)
            for key in ('longitude', 'latitude'):
                if fields[key] is not None:
                    self.last_valid_coordinates[key] = self.last_rx[T1]
            mode = self.profile.modes.get(fields['mode_code'])
            if mode:
                values['mode'] = {'current': mode}
            for i, part in enumerate(PARTS, 1):
                key = f'actual_servo_{i}'
                # B41, B43, …, B59 are the actual angles. B56 has an ambiguous servo number.
                if fields[key] == self.profile.missing_raw.get(key):
                    continue
                angle = values.get(key, fields[key])
                self._position(part, angle)
                values[part] = angle
        elif self.profile.foilcraft_v11:
            self._foil_status(fields, values)
        else:
            main, safety, comm, primary = (fields[key] for key in ('main_status', 'safety_status', 'comm_status', 'main_link'))
            values.update(navigation='故障' if main & 32 or main & 7 != 7 else '正常',
                          emergency='告警' if safety & 0x7f else '正常',
                          emergency_stop='已触发' if safety & 1 else '未触发',
                          emergency_release='已卸载' if safety & 2 else '未卸载')
            values['primary_link'] = LINK_KEYS[primary - 1] if 1 <= primary <= len(LINK_KEYS) else 'none'
            for i, key in enumerate(LINK_KEYS):
                values[key] = 'offline' if comm & (1 << i) else 'online'
            status = (main, safety, comm, primary)
            if status != self.last_status:
                self.last_status = status
                flags = [name for bit, name in enumerate(SAFE_NAMES) if safety & (1 << bit)]
                modes = [name for bit, name in ((3, '自动'), (4, '手动')) if main & (1 << bit)]
                link_text = LINK_NAMES[primary] if primary < len(LINK_NAMES) else f'{primary:02X}H'
                values['message'] = ' · '.join(modes + (flags or ['安全位未触发']) + ['主链路 ' + link_text])
            values['pump_level_raw'] = fields['actual_level']
            direction = fields['mast_direction']
            if direction in (0, 1):
                values['mast'] = 1 - direction  # B22: 00 up / 01 down; model: 1 up / 0 down.
                self._position('mast', values['mast'])
            energy = fields['energy']
            values['energy'] = {0: '供电中', 1: '未供电'}.get(energy, f'未知 {energy:02X}H')
            for battery in ('control', 'power'):
                capacity = battery + '_capacity'
                if capacity in values and self.profile.rx[capacity].unit == '%':
                    values[battery + '_soc'] = values[capacity]
            for side in ('forward', 'aft'):
                key = 'volume_' + side
                if key in values:
                    self.state.report_buoyancy(BuoyancyTelemetry(side, values[key], self.sequence, self.source))
        self.state.publish_overview(values, self.source)

    def _position(self, part, value):
        if self.state.parts.get(part) != (value, self.source):
            self.state.report_mechanism(MechanismFeedback(part, 'position', self.source, self.sequence, value))
