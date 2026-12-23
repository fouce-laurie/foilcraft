"""航迹角速度前馈的数学回归；不启动 ROS 或仿真。"""
import math
from pathlib import Path
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'/'control'))
sys.path.insert(0,str(root/'src'/'auv14_model'))
from control.feedback_control import FeedbackControl


def test_constant_turn_reference_converges_to_requested_rate():
    controller=FeedbackControl({})
    for index in range(150):
        rate=controller.heading_reference_rate(index*.05*.1,.05)
    assert abs(rate-.1)<1e-6
    controller.reset()
    assert controller.heading_reference_rate(2.,.05)==0.


def test_wraparound_and_step_reference_remain_bounded():
    controller=FeedbackControl({})
    controller.heading_reference_rate(math.radians(179.),.1)
    rate=controller.heading_reference_rate(math.radians(-179.),.1)
    assert 0.<rate<=math.radians(10.)
    for _ in range(150):
        rate=controller.heading_reference_rate(math.radians(-179.),.1)
    assert abs(rate)<1e-10
