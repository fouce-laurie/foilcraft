"""Read-only wire telemetry details. Numeric fields keep their wire value until calibrated."""

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QDialog, QLabel, QLayout, QPlainTextEdit, QPushButton, QTabWidget, QVBoxLayout

from hmi.application.wire_device import LINK_NAMES, SAFE_NAMES
from hmi.protocol.frame_decoder import RPM_FIELDS, SERVO_NAMES, T1, T2, T3, T4, TELEMETRY_KINDS, T1_FIELDS, T2_FIELDS, telemetry_span
from hmi.protocol.frame_encoder import POINT_SIZE
from hmi.protocol.parameters import GUIDANCE_METRICS

T1_LABELS = ('INS状态 DVL状态 GNSS状态 航行模态 目标航速 实际航速 目标航深 实际航深 目标航向 实际航向 俯仰 横滚 '
             '推进器1目标转速 推进器1实际转速 推进器2目标转速 推进器2实际转速').split() + [
    label + suffix for label in SERVO_NAMES for suffix in ('目标角', '实际角')
]
T2_LABELS = ('加速度X 加速度Y 加速度Z 角速度X 角速度Y 角速度Z DVL速度X DVL速度Y DVL速度Z DVL高度 '
             '前浮力目标 前浮力实际 后浮力目标 后浮力实际 泵方向 目标水位 实际水位 出水速度 桅杆方向 '
             '前舱电流 前舱功率 后舱电流 后舱功率 供电状态 控制电池容量 控制电池温度 控制电池电流 控制电池功率 '
             '动力电池容量 动力电池温度 动力电池电流 动力电池功率 目标航点 引导状态 引导模式 横向偏差 到航点三维距离 '
             '到达判定 路径编号 航段起点北 航段起点东 航段终点北 航段终点东 前视点北 前视点东 前视距离 路径类型 '
             '主控运行 安全保护 通信状态 当前主链路').split()
ENUMS = {'pump_direction': ('排水', '吸水'), 'mast_direction': ('起', '落'), 'energy': ('供电中', '未供电'),
         'main_link': LINK_NAMES, 'guidance': ('无效', '有效', '到点', '等待', '异常'),
         'arrival': ('未到达', '进入半径', '已到达', '等待'), 'path_type': ('直线', '曲线', '盘旋')}


def enum_text(key, value):
    labels = ENUMS[key]
    return labels[value] if value < len(labels) else f'未知 {value:02X}H'


def field_text(frame, key, profile):
    raw = frame.fields[key]
    digits = 4 if key in RPM_FIELDS else 2
    text = f'{raw:0{digits}X}H'
    if profile.foilcraft_v11:
        if raw == profile.missing_raw.get(key) or (frame.kind == T2 and raw == 255 and key not in profile.rx and key not in ('waypoint', 'path_id')):
            return text + '  未提供或超量程'
        if key == 'main_status':
            return text + ('  自动任务' if raw & 8 else '  无活动目标')
    if key in ENUMS:
        text += '  ' + enum_text(key, raw)
    elif key == 'mode_code' and raw in profile.modes:
        text += '  ' + profile.modes[raw]
    elif key == 'guidance_mode':
        text += '  ' + profile.guidance_modes.get(raw, '模式码待确认')
    elif key == 'main_status':
        text += '  ' + '、'.join([name + ('在线' if raw & (1 << i) else '离线')
                                for i, name in enumerate(('Jetson', 'MCU_A', 'MCU_B'))] +
                               [name for i, name in enumerate(('自动', '手动', '系统故障'), 3) if raw & (1 << i)])
    elif key == 'safety_status':
        text += '  ' + ('、'.join(s for i,s in enumerate(SAFE_NAMES) if raw & (1 << i)) or '未触发')
    elif key == 'comm_status':
        labels = ('光纤离线', 'LoRa离线', '卫星离线', 'MCU_A异常', 'MCU_B异常', '导航通信异常', '通信异常', '底层驱动异常')
        text += '  ' + ('、'.join(s for i,s in enumerate(labels) if raw & (1 << i)) or '正常')
    elif key in profile.rx and (key != 'target_servo_9' or profile.tail_target_confirmed):
        value = profile.telemetry_value(key, raw)
        text += f'  {value:g} {profile.rx[key].unit}'.rstrip()
    elif key in GUIDANCE_METRICS:
        text += '  待定标'
    return text


def details(frame, device):
    fields = frame.fields
    lines = [f'接收链路 {device.link}    循环码 {frame.counter:02X}H    CRC16 {int.from_bytes(frame.raw[62:], "little"):04X}H']
    if frame.kind == T2:
        mission = device.state.mission
        if mission.guidance.source == device.source:
            view = mission.guidance.display(mission.position, mission.fix_source)
            lines.extend(s for s in (view['tip'], view['notice']) if s)
    if frame.kind == T3:
        lines += [f'B04    指令回报功能码    {fields["echo_code"]:02X}H',
                  'B05–B35    ' + fields['params'].hex(' ').upper()]
    elif frame.kind == T4:
        lines += [device.path_note, f'B04    分包序号    {fields["sequence"]}',
                  f'B05    分包总数    {fields["total"]}', f'B06    有效点数    {fields["point_count"]}']
        for i, slot in enumerate(fields['point_slots']):
            start = 7 + i * POINT_SIZE
            coords = device.profile.path_point(slot)
            values = '    '.join(f'{axis} {v:g} m' if v is not None else f'{axis} 待定标'
                                 for axis, v in zip('北东下', coords))
            lines.append(f'B{start:02}–B{start + POINT_SIZE - 1:02}    点 {i + 1}    {slot.hex(" ").upper()}    {values}')
        lines.append('B61–B62    预留    ' + fields['reserved'].hex(' ').upper())
    else:
        if frame.kind == T1:
            for key, span in (('longitude', 'B04–B11  经度'), ('latitude', 'B12–B19  纬度')):
                value = fields[key]
                latest = device.last_valid_coordinates.get(key, '-')
                lines.append(f'{span}    {value:.6f}°' if value is not None else f'{span}    -    上次有效 {latest}')
        if frame.kind == T1 and device.profile.foilcraft_v11:
            for index, name in enumerate(('前收放机构角度','后收放机构角度','姿态保护阈值'), 59):
                text = f'{frame.raw[index]}°' if frame.raw[index] != 255 else '未提供'
                lines.append(f'B{index+1}    {name}    {text}')
        names, keys = (T1_LABELS, T1_FIELDS) if frame.kind == T1 else (T2_LABELS, T2_FIELDS)
        for label, key in zip(names, keys, strict=True):
            span = telemetry_span(frame.kind, key)
            lines.append(f'{span}    {label}    {field_text(frame, key, device.profile)}')
        if frame.kind == T2:
            if device.profile.foilcraft_v11:
                lines.append(device.state.overview.get('mission_summary', '等待航点信息'))
            label = '扩展区' if device.profile.foilcraft_v11 else '预留'
            lines.append(f'B55–B62    {label}    ' + fields['reserved'].hex(' ').upper())
    return '\n'.join([*lines, '', '原始 64 字节', frame.raw.hex(' ').upper()])


class WireInspector(QDialog):
    def __init__(self, window, device):
        super().__init__(window)
        self.device = device
        self.setWindowTitle('V1.1 遥测详情')
        self.resize(740, 600)
        layout = QVBoxLayout(self)
        self.status = QLabel(self)
        layout.addWidget(self.status)
        self.tabs = QTabWidget(self)
        self.pages = []
        for name in ('遥测一 · 导航与机构', '遥测二 · 传感器与引导', '遥测三 · 指令回报', '遥测四 · 路径点'):
            page = QPlainTextEdit(self.tabs)
            page.setReadOnly(True)
            page.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
            self.tabs.addTab(page, name)
            self.pages.append(page)
        layout.addWidget(self.tabs)
        self.timer = QTimer(self, interval=250)
        self.timer.timeout.connect(self.refresh)
        self.tabs.currentChanged.connect(self.refresh)

    def refresh(self, *_):
        i = self.tabs.currentIndex()
        kind = TELEMETRY_KINDS[i]
        frame = self.device.latest.get(kind)
        self.status.setText(self.device.connection_label + (f'    最近接收 {self.device.last_rx[kind]}（本机）' if frame else '') +
                            f'    CRC 错误 {self.device.stream.crc_errors[kind]}' +
                            (f'    分包错误 {self.device.stream.format_errors[kind]}' if kind == T4 else ''))
        text = details(frame, self.device) if frame else '-'
        page = self.pages[i]
        if page.toPlainText() != text:
            bar = page.verticalScrollBar()
            pos = bar.value()
            page.setPlainText(text)
            bar.setValue(pos)

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)


def install_overview_readouts(window, device):
    def update(frame):
        f = frame.fields
        if device.profile.foilcraft_v11:
            if frame.kind == T2:
                mode = device.state.overview.get('main_mode')
                label = window.findChild(QLabel, 'headerMode')
                if mode not in (2,3,4,5):
                    label.setText({1:'待命',6:'应急'}.get(mode, '等待模态'))
            return
        if frame.kind == T1 and f['mode_code'] not in device.profile.modes:
            window.findChild(QLabel, 'headerMode').setText(f'模态码 {f["mode_code"]}')
        if frame.kind != T2:
            return

        def reading(key):
            rule = device.profile.rx.get(key)
            return f'{rule.decode(f[key]):g} {rule.unit}'.rstrip() if rule else str(f[key])
        for battery in ('control','power'):
            capacity = battery + '_capacity'
            rule = device.profile.rx.get(capacity)
            if rule is None or rule.unit != '%':
                window.findChild(QLabel, battery + 'BatteryPercent').setText(reading(capacity))
            window.findChild(QLabel, battery + 'BatteryCurrent').setText('电流　' + reading(battery + '_amps'))
            window.findChild(QLabel, battery + 'BatteryVoltage').setText('温度 ' + reading(battery + '_temp') + '　功率 ' + reading(battery + '_power'))

    device.frame_received.connect(update)
    if T2 in device.latest:
        update(device.latest[T2])


def install_wire_panel(window, device, screen):
    if screen == 'first':
        from .wire_overview import install_wire_overview
        install_overview_readouts(window, device)
        install_wire_overview(window, device)
    inspector = WireInspector(window, device)
    button = QPushButton('遥测详情' if screen == 'first' else '引导详情', window)
    button.setObjectName('btnWireDetails')
    if screen == 'first':
        window.findChild(QLayout, 'overviewActions').insertWidget(0, button)
    else:
        window.findChild(QLayout, 'mapControls').addWidget(button)
        inspector.tabs.setCurrentIndex(1)
    button.clicked.connect(inspector.show)
    if screen == 'first':
        footer = window.findChild(QLabel, 'overviewFooter')
        summary = None
        if device.profile.foilcraft_v11:
            for battery in ('control','power'):
                window.findChild(QLabel, battery + 'BatteryPercent').setText('未提供')
            summary = QLabel('等待 V1.1 任务遥测', window)
            summary.setObjectName('hmiMissionSummary')
            summary.setAlignment(Qt.AlignmentFlag.AlignCenter)
            summary.setStyleSheet('background:#09283b; color:#72e6ff; font-size:16px; font-weight:bold; padding:5px;')
            window.findChild(QLayout, 'overviewCenter').insertWidget(1, summary)
        timer = QTimer(window, interval=250)
        def footer_status():
            text = [device.connection_label]
            for kind in TELEMETRY_KINDS:
                frame = device.latest.get(kind)
                age = device.clock() - frame.received_at if frame else None
                ttl = 1.5 if device.profile.foilcraft_v11 else .12
                status = '-' if age is None else '过期' if age > ttl else '在线'
                if device.profile.foilcraft_v11 and kind == T3:
                    status = '已回报' if frame else '待指令'
                if device.profile.foilcraft_v11 and kind == T4 and not frame:
                    continue
                if kind == T4 and frame:
                    status = '已接收'  # Path-response pages need not be periodic.
                text.append(f'{kind:02X} {status}')
            if T2 in device.latest and not device.profile.foilcraft_v11:
                f = device.latest[T2].fields
                text.append('主链路 ' + enum_text('main_link', f['main_link']))
                text.append('光纤' + ('离线' if f['comm_status'] & 1 else '在线'))
            if summary is not None:
                last = device.latest.get(T2)
                if not last or device.clock() - last.received_at > 1.5:
                    summary.setText('等待任务遥测 · EB 91 未收到或已过期')
                else:
                    summary.setText(device.state.overview.get('mission_summary', '等待任务状态'))
            footer.setText('  ·  '.join(text))
        timer.timeout.connect(footer_status)
        timer.start()
        footer_status()
    return inspector
