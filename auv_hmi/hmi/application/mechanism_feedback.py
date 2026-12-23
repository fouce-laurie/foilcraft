"""从已解码的反馈更新模型，不把指令目标值当作实际位置。"""

from dataclasses import dataclass
from typing import Literal


FeedbackKind = Literal["accepted", "failed", "position", "completed"]


@dataclass(frozen=True, slots=True)
class MechanismFeedback:
    part: str
    kind: FeedbackKind
    source: str
    sequence: int
    value: float | None = None


def mast_completion(status, direction, sequence, source):
    """V0.9 动力控制遥测的桅杆状态和起落方向字段已经解码后使用。"""
    if status != 0x02 or direction not in (0x00, 0x01):
        return None
    # 协议的方向值 00 是起、01 是落。模型内部约定 1=起、0=落。
    return MechanismFeedback("mast", "completed", source, sequence, float(direction == 0x00))
