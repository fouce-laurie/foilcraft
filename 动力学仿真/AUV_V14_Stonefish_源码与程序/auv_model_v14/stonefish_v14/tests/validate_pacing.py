"""Exercise the real coordinator loop with deterministic computation durations."""
from pathlib import Path
import hashlib
import io
import json
import math
import queue
import sys
import threading
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import server
from pacing import ContinuousPacer


def scenario(work, command_during_wait=False):
    clock = [0.]
    starts, samples = [], []
    model = server.Model.__new__(server.Model)
    model.lock = threading.RLock()
    model.requests = queue.Queue()
    model.running = True
    model.closed = False
    model.error = ''
    model.log = io.StringIO()
    model.ipc = ROOT / 'results/pacer-mock-no-files'
    model.pacer = ContinuousPacer()
    model.latest = {}
    commands = []

    class Wake:
        injected = False

        def clear(self):
            pass

        def set(self):
            pass

        def wait(self, seconds):
            if command_during_wait and not self.injected:
                self.injected = True
                clock[0] += min(.02, seconds)
                model.requests.put(dict(action='command', command={}))
                return True
            clock[0] += seconds
            if len(samples) == len(work):
                model.closed = True
            return False

    model.pace_wake = Wake()
    model.receive = lambda: dict(action='ready', dt=.02, time=0.)
    model.accept = lambda packet: setattr(model, 'latest', packet)

    def rpc(action, **values):
        if action == 'command':
            commands.append(clock[0])
            clock[0] += .01
            return dict(action='command', dt=.02, time=len(samples) * .16)
        assert action == 'step' and values['count'] == 8
        index = len(samples)
        assert index < len(work)
        starts.append(clock[0])
        clock[0] += work[index]
        samples.append(dict(time=(index + 1) * .16, count=8))
        if index + 1 == len(work) and model.pacer.remaining(clock[0]) <= 0 and work[index] >= .16:
            model.closed = True
        return dict(action='step', dt=.02, time=samples[-1]['time'], samples=[{}] * 8)

    model.rpc = rpc
    with patch.object(server.subprocess, 'Popen', return_value=object()), patch.object(server.time, 'monotonic', side_effect=lambda: clock[0]):
        model.loop()
    assert not model.error, model.error + model.log.getvalue()
    assert len(samples) == len(work)
    return dict(simulated_seconds=len(work) * .16, wall_seconds=clock[0],
                legacy_wall_seconds=sum(max(.16, value) for value in work),
                step_starts=starts, samples=samples, commands_at=commands)


recovery = scenario([.10, .24, .10, .10])
assert math.isclose(recovery['wall_seconds'], .64, abs_tol=1e-12)
assert math.isclose(recovery['legacy_wall_seconds'], .72, abs_tol=1e-12)
fast = scenario([.01] * 6)
assert math.isclose(fast['wall_seconds'], .96, abs_tol=1e-12), 'Solver ran ahead of the clock'
slow = scenario([.20] * 4)
assert math.isclose(slow['wall_seconds'], .80, abs_tol=1e-12), 'Slow work was hidden or skipped'
input_case = scenario([.10] * 4, command_during_wait=True)
assert input_case['commands_at'][0] < .16, 'Control waited for the entire idle interval'
assert input_case['step_starts'][1] >= .16 - 1e-12, 'Control caused simulation to run ahead'
assert math.isclose(input_case['wall_seconds'], .64, abs_tol=1e-12)
pacer = ContinuousPacer()
old = pacer.begin(0.)
pacer.reset()
new = pacer.begin(10.)
assert pacer.advance(.16, 10.1, old) == 0. and pacer.due == 10.
assert math.isclose(pacer.advance(.16, 10.1, new), .06, abs_tol=1e-12)
pacer.reset()
assert pacer.remaining(100.) == 0.
report = dict(passed=True, backend='deterministic synthetic durations in actual Model.loop',
              no_solver_samples_dropped=True, stale_batch_reset_safe=True,
              fast_work_does_not_run_ahead=True, controls_interrupt_idle_wait=True,
              sustained_slow_work_remains_visible=True, live_model_modified=False,
              spike_recovery=recovery, fast=fast, slow=slow, input_case=input_case,
              source_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                             for name in ('server.py', 'pacing.py', 'tests/validate_pacing.py')})
(ROOT / 'results/pacing_validation.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
