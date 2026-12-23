"""水腔体积遥测使用绝对体积（mL），每缸单独标定。"""

from bisect import bisect_right
from dataclasses import dataclass
from math import isfinite


CHAMBER_NAMES = {"forward": "前浮力", "aft": "后浮力"}


@dataclass(frozen=True)
class BuoyancyCalibration:
    # (绝对体积 mL, 水侧端面在绘图有效轴向长度中的比例)，从进水端量起。
    points: tuple[tuple[float, float], ...]
    water_from_right: bool = False

    def __post_init__(self):
        if len(self.points) < 2 or any(
            not (isfinite(volume) and volume >= 0 and 0 <= position <= 1)
            for volume, position in self.points
        ) or any(
            v1 >= v2 or p1 >= p2 for (v1, p1), (v2, p2) in zip(self.points, self.points[1:])
        ) or (self.points[0][0] == 0 and self.points[0][1] != 0):
            raise ValueError("水腔标定点必须有限，且按体积和轴向位置严格递增")

    def position_for(self, volume_ml):
        if not self.points[0][0] <= volume_ml <= self.points[-1][0]:
            return None
        index = min(bisect_right(self.points, (volume_ml, 1.0)), len(self.points) - 1)
        (low, start), (high, end) = self.points[index - 1:index + 1]
        return start + (end - start) * (volume_ml - low) / (high - low)


DEMO_CALIBRATIONS = {
    chamber: BuoyancyCalibration(((0.0, 0.0), (1000.0, 1.0))) for chamber in CHAMBER_NAMES
}


@dataclass(frozen=True)
class BuoyancyTelemetry:
    chamber: str
    volume_ml: float
    sequence: int
    source: str


@dataclass(frozen=True)
class BuoyancyReading:
    sample: BuoyancyTelemetry
    position: float
    water_from_right: bool
    received_at: float
