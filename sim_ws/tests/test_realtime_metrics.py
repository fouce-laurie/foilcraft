"""Actual wall-clock progress must include slow computation and waits."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('realtime_metrics', Path(__file__).resolve().parents[1] / 'tools/realtime_metrics.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_slow_steps_are_not_reported_as_realtime():
    window = module.RealtimeWindow()
    for i in range(100):
        window.record(i * .14, i * .02, (i + 1) * .14, (i + 1) * .02)
    assert abs(window.factor() - 1. / 7.) < 1e-10


def test_paced_steps_include_idle_wall_time_and_pause_resets():
    window = module.RealtimeWindow()
    for i in range(100):
        window.record(i * .02, i * .02, i * .02 + .005, (i + 1) * .02)
    assert .99 < window.factor() < 1.02
    window.reset()
    assert window.factor() is None
    window.record(5., 0., 5.01, .02)
    assert window.factor() is None
