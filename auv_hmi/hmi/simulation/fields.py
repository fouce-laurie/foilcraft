"""Field definitions shared by the local simulator and telemetry validation."""

from dataclasses import asdict, dataclass
from math import isfinite
from pathlib import Path
from xml.etree import ElementTree

from hmi.application.buoyancy_feedback import DEMO_CALIBRATIONS
from hmi.application.mode_telemetry import MODES
from hmi.application.pid_outputs import PID_OUTPUT_FIELDS
from hmi.application.propulsion import MAX_RPM
from hmi.protocol.frame_decoder import SERVO_NAMES


SERVO_LABELS = ("垂直转向舵", "垂直尾翼", "前主从动切换", "后主从动切换", "前左水翼", "前右水翼",
                "后左水翼", "后右水翼", "左辅助翼", "右辅助翼")
SERVO_PARTS = ("sim_servo_1", "sim_servo_2", "sim_servo_3", "sim_servo_4", "forward_port_foil",
               "forward_starboard_foil", "aft_port_foil", "aft_starboard_foil", "servo_9", "servo_10")
LINK_OPTIONS = {"offline": "未连接", "online": "已连接", "waiting": "等待", "error": "异常"}
SYSTEM_OPTIONS = ("待接收", "正常", "告警", "故障")


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    unit: str = ""
    example: object = None
    minimum: float | None = None
    maximum: float | None = None
    options: tuple = ()
    text: bool = False
    when: tuple = ()

    def validate(self, value):
        if self.options:
            allowed = [item[0] if isinstance(item, tuple) else item for item in self.options]
            if value not in allowed:
                raise ValueError(f"{self.label}的选项无效")
        elif self.text:
            if not isinstance(value, str) or not value.strip() or len(value) > 160:
                raise ValueError(f"{self.label}需要 1–160 个字符")
            value = value.strip()
        else:
            if type(value) not in (int, float) or not -1e9 <= value <= 1e9 or not isfinite(value):
                raise ValueError(f"{self.label}需要有限数值")
            if ((self.minimum is not None and value < self.minimum)
                    or (self.maximum is not None and value > self.maximum)):
                raise ValueError(f"{self.label}超出范围")
        return value


def telemetry_groups(deployment_limits):
    f = Field
    return {
        "navigation": ("导航与姿态", (
            f("fix_valid", "定位有效性", example="有效", options=("有效", "无效")),
            f("longitude", "经度", "°", 120.123456, -180, 180), f("latitude", "纬度", "°", 30.234567, -90, 90),
            f("speed", "实测航速", "m/s", 2.5, 0), f("heading", "航向", "°", 125, 0, 360),
            f("pitch", "俯仰", "°", 8, -90, 90), f("roll", "横滚", "°", -12, -180, 180),
            *(f(f"angular_{axis}", f"角速度 {axis.upper()}", "rad/s", value)
              for axis, value in zip("xyz", (.08, -.03, 0))),
        )),
        "targets": ("艇端目标值（第二屏查询）", (
            f("target_depth", "目标航深", "m", 6, 0), f("target_speed", "目标航速", "m/s", 2.4, 0),
            f("target_heading", "目标航向", "°", 95, 0, 360),
            f("target_rpm_front", "推进器 1 目标转速", "r/min", 1200, 0, MAX_RPM),
            f("target_rpm_rear", "推进器 2 目标转速", "r/min", 1500, 0, MAX_RPM),
            f("target_volume_forward", "前浮力目标", "mL", 500, 0), f("target_volume_aft", "后浮力目标", "mL", 450, 0),
            f("target_level", "排水目标水位", "m", 1.2, 0),
            *(f(f"target_servo_{i}", f"{label}目标角", "°", i, -180, 180) for i,label in enumerate(SERVO_NAMES,1)),
        )),
        "propulsion": ("推进器", (
            f("rpm_front", "推进器 1 实测转速", "r/min", 1100, 0, MAX_RPM),
            f("rpm_rear", "推进器 2 实测转速", "r/min", 840, 0, MAX_RPM),
            f("propulsor_temp", "推进器温度", "°C", 32, -273.15),
        )),
        "hull": ("艇体与舱段", tuple(
            field for side, label, example in (("forward", "前", (.24, .38, 3.2, 76)), ("aft", "后", (.19, .31, 2.9, 68)))
            for field in (f(f"{side}_wave", f"{label}部波高", "m", example[0], 0),
                          f(f"{side}_level", f"{label}舱液位", "m", example[1], 0),
                          f(f"{side}_current", f"{label}舱电流", "A", example[2]),
                          f(f"{side}_power", f"{label}舱功率", "W", example[3]))
        )),
        "mechanisms": ("收放机构与桅杆", (
            *(f(part, label, "°", example, *deployment_limits[part]) for part, label, example in
              (("forward_deployment", "前收放机构实测角", 12), ("aft_deployment", "后收放机构实测角", 16))),
            f("mast", "桅杆位置", example="1", options=(("0", "放下"), ("1", "升起"))),
        )),
        "servos": ("舵机实测角", tuple(
            f(part, label, "°", example, -180, 180) for part, label, example in
            zip(SERVO_PARTS, SERVO_LABELS, (8, -6, 5, -5, 10, -8, 6, -4, 3, -3))
        )),
        "buoyancy": ("浮力水腔", tuple(
            f(f"volume_{side}", f"{label}水腔体积", "mL", example,
              DEMO_CALIBRATIONS[side].points[0][0], DEMO_CALIBRATIONS[side].points[-1][0])
            for side, label, example in (("forward", "前", 650), ("aft", "后", 350))
        )),
        "safety": ("安全与应急", (
            f("depth", "实测深度", "m", 6.2, 0), f("pitch_limit", "纵倾阈值", "°", 25, 0, 180),
            f("roll_limit", "横倾阈值", "°", 30, 0, 180), f("timeout", "超时阈值", "s", 20, 0),
            f("emergency_stop", "急停状态", example="未触发", options=("未触发", "已触发")),
            f("emergency_release", "应急卸载", example="未卸载", options=("未卸载", "已卸载", "故障")),
        )),
        "power": ("电池与供电", tuple(
            field for source, label, example in (("control", "控制", (78, 2.4, 24.3)), ("power", "动力", (65, 8.1, 48.2)))
            for field in (f(f"{source}_soc", f"{label}电池电量", "%", example[0], 0, 100),
                          f(f"{source}_amps", f"{label}电池电流", "A", example[1]),
                          f(f"{source}_volts", f"{label}电池电压", "V", example[2], 0))
        )),
        "systems": ("通信与系统状态", (
            f("satellite", "卫星通信", example="online", options=tuple(LINK_OPTIONS.items())),
            f("lora", "LoRa 通信", example="online", options=tuple(LINK_OPTIONS.items())),
            f("fiber", "光纤通信", example="online", options=tuple(LINK_OPTIONS.items())),
            f("primary_link", "当前主通信链路", example="fiber",
              options=(("none", "无"), ("fiber", "光纤"), ("lora", "LoRa"), ("satellite", "卫星"))),
            *(f(key, title, example="正常", options=SYSTEM_OPTIONS) for key, title in
              (("navigation", "航控系统"), ("energy", "能源系统"), ("mechanics", "机构系统"), ("emergency", "应急系统"))),
            f("message", "系统消息", example="模拟艇端已发送演示遥测", text=True),
        )),
        "pid_outputs": ("PID 控制量（第二屏）", tuple(f(*spec) for spec in PID_OUTPUT_FIELDS)),
    }


COMMAND_SECTIONS = {
    "航行器控制": ("Depth", "Speed", "Heading", "Drainage", "Buoyancy", "Deployment", "ConfigurationChange", "DriveMode"),
    "阈值与导航": ("DepthProtection", "TimeoutProtection", "AttitudeProtection", "NavigationMode"),
    "执行机构": ("ServoAngles", "PropulsorSpeed"),
}


def command_groups(deployment_limits):
    path = Path(__file__).resolve().parents[1] / "ui" / "forms" / "second.ui"
    root = ElementTree.parse(path)
    widgets = {widget.get("name"): widget for widget in root.iter("widget")}
    result = {}
    for section, keys in COMMAND_SECTIONS.items():
        for key in keys:
            layout = root.find(f'.//layout[@name="params{key}"]')
            fields = []
            for widget in layout.iter("widget"):
                kind, name = widget.get("class"), widget.get("name")
                if kind not in ("QComboBox", "QLineEdit"):
                    continue
                label = widgets.get("label" + name.removeprefix("edit").removeprefix("combo"))
                caption = label.findtext('property[@name="text"]/string') if label is not None else name
                unit = widget.findtext('property[@name="placeholderText"]/string') or ""
                options = tuple(widget.findall('item/property[@name="text"]/string'))
                allowed = tuple(item.text for item in options)
                low, high, when = None, None, ()
                if kind == "QComboBox":
                    unit = ""
                elif key == "ServoAngles":
                    caption = SERVO_LABELS[int(name.removeprefix("editServoAnglesServo")) - 1]
                if name == "editDeploymentAngle":
                    unit, when = "°", ("comboDeploymentMode", "自动")
                    low = max(limits[0] for limits in deployment_limits.values())
                    high = min(limits[1] for limits in deployment_limits.values())
                elif name == "comboDeploymentDirection":
                    when = ("comboDeploymentMode", "手动")
                elif name == "editNavigationModeLongitude":
                    low, high = -180, 180
                elif name == "editNavigationModeLatitude":
                    low, high = -90, 90
                example = allowed[0] if allowed else 20 if name == "editDeploymentAngle" else 0
                fields.append(Field(name, caption, unit, example, low, high, allowed, when=when))
            title = widgets[f"btn{key}Send"].findtext('property[@name="text"]/string')
            result[key] = section, title, tuple(fields)
    return result


def page_schema(telemetry, commands):
    return {
        "modes": MODES,
        "telemetry": [{"key": key, "label": label, "fields": [asdict(field) for field in fields]}
                      for key, (label, fields) in telemetry.items()],
        "commands": [{"key": key, "section": section, "label": label, "fields": [asdict(field) for field in fields]}
                     for key, (section, label, fields) in commands.items()],
    }
