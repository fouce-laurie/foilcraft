"""三屏共用的状态和通信事件入口。"""

from datetime import datetime
from math import isfinite
from time import monotonic

from PySide6.QtCore import QObject, QTimer, Signal, Slot

from hmi.application.buoyancy_feedback import (
    CHAMBER_NAMES, DEMO_CALIBRATIONS, BuoyancyReading, BuoyancyTelemetry,
)
from hmi.application.mechanism_feedback import MechanismFeedback
from hmi.application.mission_telemetry import MissionTelemetry, number
from hmi.application.mode_telemetry import normalize_mode


class ConsoleState(QObject):
    communication = Signal(object)
    command_exchange = Signal(object, str, str)  # 操作、发送状态、响应状态（空表示等待回包）
    link_changed = Signal(str, str, str)
    part_changed = Signal(str, float, str)
    position_changed = Signal(float, float)
    mission_preview_requested = Signal(object)  # 当前本地航线快照，供外部三维显示接口接入
    vehicle_readings = Signal(object)
    overview_changed = Signal(object, str)
    # One acquisition per packet, including a validated fix when that packet produced one.
    # A zero period marks the start of a fresh acquisition run for this source.
    telemetry_sampled = Signal(object, object, str, object)  # updated fields, fix, source, optional period_s
    buoyancy_changed = Signal(str, object, str)

    def __init__(self, parent=None, *, buoyancy_calibrations=None, buoyancy_timeout_s=15.0):
        super().__init__(parent)
        self.wire_device = None
        self.links = {}
        self.parts = {}
        self._part_sequences = {}
        self.mission = MissionTelemetry(self)
        self.position = None
        self._fix_parts = {}
        self.mission.fix_lost.connect(self._clear_fix)
        self.readings = ()
        self.overview = {}
        self.overview_source = ""
        self._overview_sources = {}
        self.buoyancy = {}
        self.buoyancy_status = dict.fromkeys(CHAMBER_NAMES, "待接收")
        self._buoyancy_sequences = {}
        self._buoyancy_calibrations = dict(buoyancy_calibrations or {})
        self._buoyancy_timeout_s = buoyancy_timeout_s
        self._buoyancy_timer = QTimer(self, interval=500)
        self._buoyancy_timer.timeout.connect(self._expire_buoyancy)

    def record_communication(self, direction, link, source, kind, data):
        """由真正收发的一端调用。字节以十六进制保留，模拟器标记为模拟。"""
        self.communication.emit({
            "时间": datetime.now().astimezone().isoformat(timespec="milliseconds"),
            "方向": direction, "链路": link, "来源": source, "类型": kind,
            "内容": data.hex(" ") if isinstance(data, bytes) else data,
        })

    @Slot(str, str, str)
    def publish_link(self, link, status, source):
        self.links[link] = status, source
        self.link_changed.emit(link, status, source)

    @Slot(object)
    def report_mechanism(self, feedback):
        """实际遥测和完成回执使用同一入口。解码适配器须提供递增的样本序号。"""
        if not isinstance(feedback, MechanismFeedback) or feedback.kind not in ("position", "completed"):
            return False
        if not isinstance(feedback.value, (int, float)) or not isfinite(feedback.value):
            return False
        key = feedback.part, feedback.source
        if feedback.sequence <= self._part_sequences.get(key, -1):
            return False
        confirmed = self.parts.get(feedback.part)
        if confirmed and confirmed[1] == "真实" and feedback.source == "模拟":
            return False
        self._part_sequences[key] = feedback.sequence
        self.parts[feedback.part] = feedback.value, feedback.source
        self.part_changed.emit(feedback.part, feedback.value, feedback.source)
        return True

    @Slot(object)
    def report_buoyancy(self, sample):
        """艇端适配器转换为绝对 mL 后调用。跨线程使用 Qt 排队信号。"""
        if (not isinstance(sample, BuoyancyTelemetry) or sample.chamber not in CHAMBER_NAMES
                or sample.source not in ("模拟", "真实")):
            return False
        chamber, source = sample.chamber, sample.source
        current = self.buoyancy.get(chamber)
        key = chamber, source
        sequence, volume = sample.sequence, sample.volume_ml
        priority_ignored = current is not None and current.sample.source == "真实" and source == "模拟"
        if priority_ignored:
            result = "已使用真实遥测"
        elif type(sequence) is not int or sequence < 0:
            result = "无效序号"
        elif sequence <= self._buoyancy_sequences.get(key, -1):
            result = "乱序遥测"
        else:
            self._buoyancy_sequences[key] = sequence
            calibrations = DEMO_CALIBRATIONS if source == "模拟" else self._buoyancy_calibrations
            calibration = calibrations.get(chamber)
            if type(volume) not in (int, float) or (type(volume) is float and not isfinite(volume)):
                result = "无效体积"
            elif calibration is None:
                result = "真实缸体待标定"
            else:
                position = calibration.position_for(volume)
                if position is None:
                    result = "体积超出量程"
                else:
                    self.buoyancy[chamber] = BuoyancyReading(
                        sample, position, calibration.water_from_right, monotonic(),
                    )
                    result = "有效"
                    if not self._buoyancy_timer.isActive():
                        self._buoyancy_timer.start()
        self.record_communication("接收", "模拟链路" if source == "模拟" else "艇端遥测",
                                  source, "浮力体积遥测", {
                                      "通道": CHAMBER_NAMES[chamber], "序号": sequence,
                                      "体积": str(volume), "单位": "mL", "校验": result,
                                  })
        if not priority_ignored and (result == "有效" or self.buoyancy_status[chamber] != "遥测过期"):
            self._publish_buoyancy(chamber, result)
        return result == "有效"

    def _publish_buoyancy(self, chamber, status):
        self.buoyancy_status[chamber] = status
        self.buoyancy_changed.emit(chamber, self.buoyancy.get(chamber), status)

    def _expire_buoyancy(self):
        now = monotonic()
        active = False
        for chamber, reading in self.buoyancy.items():
            if now - reading.received_at < self._buoyancy_timeout_s:
                active = True
            elif self.buoyancy_status[chamber] != "遥测过期":
                self._publish_buoyancy(chamber, "遥测过期")
        if not active:
            self._buoyancy_timer.stop()

    def _clear_fix(self):
        self.position = None
        self._fix_parts.clear()

    @Slot(object, str)
    def report_mission_execution(self, report, source):
        """Accept one complete execution snapshot from the device adapter."""
        self.mission.report(report, source)
        self.record_communication('接收', '模拟链路' if source=='模拟' else '遥测链路',
                                  source, '任务执行反馈', report)

    @Slot(object, str)
    def report_mission_guidance(self, report, source):
        """One decoded guidance snapshot in metres, with the task's WGS84 origin."""
        self.mission.guidance.report(report, source)

    @Slot(object, str)
    def report_mission_path(self, path, source):
        """Ordered N/E/D points for one path_id, in metres (a list or a numbered page)."""
        self.mission.guidance.path(path, source)

    @Slot(float, float)
    def publish_position(self, longitude, latitude, *, period_s=None):
        """实机适配器提交 WGS84 经度、纬度。跨线程使用 Qt 排队信号。"""
        fix = self._accept_position(longitude, latitude, '真实')
        if fix is not None:
            self.telemetry_sampled.emit({}, fix, "真实", period_s)

    def _accept_position(self, longitude, latitude, source):
        if number(longitude) and number(latitude) and -180 <= longitude <= 180 and -90 <= latitude <= 90:
            self.mission.fix(longitude, latitude, source)  # May expire the previous fix synchronously.
            self.position = longitude, latitude
            self.position_changed.emit(longitude, latitude)
            return self.position
        self.mission.lose_fix()
        return None

    @Slot(object)
    def publish_vehicle_readings(self, readings):
        self.readings = tuple(readings)
        self.vehicle_readings.emit(self.readings)

    def overview_field_source(self, key):
        return self._overview_sources.get(key, "")

    @Slot(object, str)
    def publish_overview(self, values, source, *, period_s=None):
        """Merge validated telemetry from a device adapter on the Qt thread."""
        update = {key: value for key, value in values.items()
                  if source != "模拟" or self._overview_sources.get(key) != "真实"}
        if "mode" in update:
            try:
                update["mode"] = normalize_mode(update["mode"])
            except ValueError:
                del update["mode"]  # Keep the last valid mode and still publish the rest of the packet.
        previous_primary = self.overview.get('primary_link')
        primary_changed = 'primary_link' in update and update['primary_link'] != previous_primary
        self.overview.update(update)
        self._overview_sources.update(dict.fromkeys(update, source))
        for link in ("satellite", "lora", "fiber"):
            if link in update:
                self.publish_link(link, update[link], source)
            elif primary_changed and link in (previous_primary, update['primary_link']) and link in self.links:
                # A selection-only update changes the role of the old and new links.
                self.link_changed.emit(link, *self.links[link])
        fix = None
        coordinates = ("longitude", "latitude")
        if update.get("fix_valid") in (False, "无效"):
            self.mission.lose_fix()
        elif self.overview.get("fix_valid") not in (False, "无效") and any(key in update for key in coordinates):
            for key in coordinates:
                if key in update:
                    self._fix_parts[key] = (source, update[key])
            if all(self._fix_parts.get(key, (None,))[0] == source for key in coordinates):
                fix = self._accept_position(*(self._fix_parts[key][1] for key in coordinates), source=source)
        if "heading" in update and self.overview.get("fix_valid") not in (False, "无效"):
            self.mission.bearing(update["heading"])
        if update:
            self.overview_source = source
            self.telemetry_sampled.emit(update, fix, source, period_s)
            self.overview_changed.emit(update, source)
