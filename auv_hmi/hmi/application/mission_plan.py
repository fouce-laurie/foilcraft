"""地图任务的本地数据模型。此模块可独立于 Qt 读取和保存路线。"""

import json
from dataclasses import asdict, dataclass

from hmi.application.mode_telemetry import MODES


WAYPOINT_TYPES = ("起始", "航行", "作业", "结束")
_ENDPOINT_TYPES = ("起始", "结束")


@dataclass
class Waypoint:
    longitude: float
    latitude: float
    kind: str = "航行"
    depth: float | None = None
    speed: float | None = None
    heading: float | None = None
    mode: str | None = None
    hold_seconds: int | None = None
    holding_radius: float | None = None
    arrival_radius: float | None = None
    task_radius: float | None = None
    safety_radius: float | None = None
    entry_depth: float | None = None
    acceleration_distance: float | None = None
    acceleration_speed: float | None = None
    coordinate_system: str = "WGS84"
    number: str = ""
    next_number: str | None = None

    def coordinates(self):
        return self.longitude, self.latitude, self.coordinate_system


def waypoint_id(text, caption="航点号"):
    digits = text.strip().lstrip("0")
    if not digits or not digits.isascii() or not digits.isdecimal():
        raise ValueError(f"{caption}须为正整数")
    return digits.zfill(2)


def following_id(number):
    return f"{int(number) + 1:02d}"


@dataclass
class Route:
    number: str
    name: str
    waypoints: list[Waypoint]

    def __post_init__(self):
        # 旧版本的航点只记录了行序。按原来的显示编号还原其相邻关系。
        if self.waypoints and all(not point.number for point in self.waypoints):
            for index, point in enumerate(self.waypoints, 1):
                point.number = f"{index:02d}"
                point.next_number = following_id(point.number)
        # 旧草稿曾把地图上的重合标记存为类型。保留原行和坐标，还原为单一端点类型。
        for i, point in enumerate(self.waypoints):
            if point.kind == "起终同点":
                point.kind = "结束" if i > 0 and i == len(self.waypoints) - 1 else "起始"
        self._unique_endpoints()

    def _unique_endpoints(self, edited=None):
        claimed = {edited.kind} if edited is not None else set()
        for point in reversed(self.waypoints):
            if point is edited or point.kind not in _ENDPOINT_TYPES:
                continue
            if point.kind in claimed:
                point.kind = "航行"
            else:
                claimed.add(point.kind)

    def endpoint_indices(self):
        """显式端点优先。草稿以首末行补齐，只有单点航线共用一行。"""
        if not self.waypoints:
            return None, None
        last = len(self.waypoints) - 1
        start = next((i for i, p in enumerate(self.waypoints) if p.kind == "起始"), None)
        end = next((i for i, p in enumerate(self.waypoints) if p.kind == "结束"), None)
        if start is None:
            start = 1 if last > 0 and end == 0 else 0
        if end is None:
            end = last - 1 if last > 0 and start == last else last
        return start, end

    def proposed_number(self, position):
        numbers = {point.number for point in self.waypoints}
        if position:
            target = self.waypoints[position - 1].next_number
            if target and target not in numbers:
                return target
        reserved = {point.next_number for point in self.waypoints}
        number = max(map(int, numbers), default=0) + 1
        while f"{number:02d}" in reserved:
            number += 1
        return f"{number:02d}"

    def _check_point(self, point, replacing=None):
        if point.kind not in WAYPOINT_TYPES:
            raise ValueError("请选择有效的航点类型")
        point.number = waypoint_id(point.number)
        if point.next_number:
            point.next_number = waypoint_id(point.next_number, "下一航点号")
        if any(i != replacing and other.number == point.number for i, other in enumerate(self.waypoints)):
            raise ValueError(f"本航线已有航点 {point.number}，请更换航点号")

    def insert_point(self, position, point):
        self._check_point(point)
        if position:
            self.waypoints[position - 1].next_number = point.number
        self.waypoints.insert(position, point)
        if point.kind in _ENDPOINT_TYPES:
            self._unique_endpoints(point)

    def _redirect(self, old_number, new_number):
        for point in self.waypoints:
            if point.next_number == old_number:
                point.next_number = new_number

    def replace_point(self, index, point):
        self._check_point(point, replacing=index)
        old_number = self.waypoints[index].number
        self.waypoints[index] = point
        if point.kind in _ENDPOINT_TYPES:
            self._unique_endpoints(point)
        if point.number != old_number:
            self._redirect(old_number, point.number)

    def delete_point(self, index):
        point = self.waypoints.pop(index)
        successor = point.next_number if point.next_number != point.number else None
        self._redirect(point.number, successor)


def encode_routes(routes):
    """保存编辑用的 JSON，艇端协议组帧由 protocol 层负责。"""
    return json.dumps(
        {"version": 2, "routes": [asdict(route) for route in routes]},
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
    ) + "\n"
