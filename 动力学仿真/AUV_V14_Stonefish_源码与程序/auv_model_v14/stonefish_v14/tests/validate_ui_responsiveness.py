"""Measure native input latency and rendering while solving; restore the session."""
from pathlib import Path
import argparse, json, statistics, subprocess, sys, time, urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--prefix', default='ui')
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'tests/native_ui_smoke.py'
e = {'__file__': str(source), '__name__': 'native_ui_helpers'}
exec(compile(source.read_text().split('before=state();')[0], str(source), 'exec'), e)
click, key, hud = e['click'], e['key'], e['hud']
x, xt, d, C = e['x'], e['xt'], e['d'], e['C']

def get(endpoint):
    return json.load(urllib.request.urlopen('http://127.0.0.1:8140/api/' + endpoint, timeout=30))

def until(check, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if check():
            return
        time.sleep(.003)
    raise AssertionError('Native input was not applied')

def measured_click(ident, check):
    x.XTranslateCoordinates(d, e['window'], e['root'], 0, 0, C.byref(e['rx']), C.byref(e['ry']), C.byref(e['child']))
    b = next(b for b in hud()['buttons'] if b['id'] == ident)
    xt.XTestFakeMotionEvent(d, -1, round(e['rx'].value + b['x'] + b['w']/2), round(e['ry'].value + b['y'] + b['h']/2), 0)
    x.XSync(d, 0); time.sleep(.04)
    xt.XTestFakeButtonEvent(d, 1, 1, 0); x.XSync(d, 0); time.sleep(.04)
    start = time.monotonic()
    xt.XTestFakeButtonEvent(d, 1, 0, 0); x.XSync(d, 0)
    until(check)
    return (time.monotonic() - start) * 1000

def measured_enter(check):
    code = x.XKeysymToKeycode(d, 0xff0d)
    start = time.monotonic()
    xt.XTestFakeKeyEvent(d, code, 1, 0); xt.XTestFakeKeyEvent(d, code, 0, 0); x.XSync(d, 0)
    until(check)
    return (time.monotonic() - start) * 1000

before = get('session'); original = hud(); assert not get('ui/state')['running']
report = {}
try:
    latencies = [measured_click(50 + page, lambda page=page: hud()['plot_page'] == page) for page in [0, 1, 2, 3, 1]]
    report['chart_click_to_display_ms'] = latencies
    report['chart_click_median_ms'] = statistics.median(latencies)
    if hud()['control_page'] != 0:
        click('buttons', 20)
    old_rpm = before['command']['folding_prop_rpm']
    target = 123 if old_rpm != 123 else 124
    for value in [target, old_rpm]:
        click('fields', 120)
        for char in str(value):
            key(ord(char))
        latency = measured_enter(lambda value=value: get('ui/state')['command']['folding_prop_rpm'] == value)
        until(lambda: not hud()['dirty'])
        if value == target:
            report['enter_to_applied_command_ms'] = latency
    assert get('session') == before

    metrics = ROOT / 'results/ui_metrics.json'
    process = subprocess.Popen([sys.executable, str(ROOT/'tests/validate_live_speed.py'), '--seconds', '8', '--output', args.prefix + '_running_speed_validation.json'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    rows = []; last = metrics.stat().st_mtime_ns; was_running = False
    try:
        deadline = time.monotonic() + 55
        while process.poll() is None and time.monotonic() < deadline:
            current = get('ui/state')
            if current['running']:
                if not was_running:
                    report['running_monitor_click_ms'] = measured_click(30 + ((original['monitor_page'] + 1) % 6), lambda: hud()['monitor_page'] == (original['monitor_page'] + 1) % 6)
                    was_running = True
                stamp = metrics.stat().st_mtime_ns
                if stamp != last:
                    last = stamp
                    row = json.loads(metrics.read_text())
                    if row['history_count'] > len(before['history']):
                        rows.append(row)
            time.sleep(.05)
        output, _ = process.communicate(timeout=20)
    except BaseException:
        process.terminate(); process.wait(timeout=30)
        raise
    (ROOT/'results'/(args.prefix + '_running_speed_validation.log')).write_text(output)
    assert process.returncode == 0, output
    assert len(rows) >= 4 and all(r['fps'] > 20 for r in rows), rows
    report.update(running_fps_median=statistics.median(r['fps'] for r in rows), running_frame_p95_ms=max(r['frame_p95_ms'] for r in rows), running_windows=rows, solver=json.loads((ROOT/'results'/(args.prefix + '_running_speed_validation.json')).read_text()))
finally:
    if hud()['active_edit'] != -1:
        key(0xff1b)
    if get('session') != before:
        restore = dict(before); restore.pop('schema', None)
        request = urllib.request.Request('http://127.0.0.1:8140/api/action', data=json.dumps(dict(action='restore', **restore)).encode(), headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(request, timeout=30).read()
        until(lambda: get('session') == before, 30)
    for ident, field in [(30 + original['monitor_page'], 'monitor_page'), (50 + original['plot_page'], 'plot_page'), (20 + original['control_page'], 'control_page')]:
        click('buttons', ident)
        until(lambda field=field: hud()[field] == original[field])
assert get('session') == before and not get('ui/state')['running']
report.update(passed=True, full_session_restored=True)
(ROOT/'results'/(args.prefix + '_responsiveness_validation.json')).write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
