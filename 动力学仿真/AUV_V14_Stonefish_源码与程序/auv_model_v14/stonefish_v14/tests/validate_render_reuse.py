"""Check cached scene invalidation, native camera controls and complete poses."""
from pathlib import Path
import json, time, urllib.request
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8140/api/'

def get(name):
    return json.load(urllib.request.urlopen(BASE + name, timeout=30))

def action(**values):
    request = urllib.request.Request(BASE + 'action', data=json.dumps(values).encode(), headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(request, timeout=30))

def metrics():
    return json.loads((ROOT/'results/ui_metrics.json').read_text())

def wait(check, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if check():
            return
        time.sleep(.04)
    raise AssertionError('Scene update timed out')

def capture(name):
    frame = ROOT/'results/poses.txt.ppm'
    old = frame.stat().st_mtime_ns if frame.exists() else 0
    Path(str(frame)+'.request').touch()
    wait(lambda: frame.exists() and frame.stat().st_mtime_ns != old)
    image = Image.open(frame).convert('RGB')
    image.save(ROOT/'results'/name)
    return np.asarray(image)[90:800, 615:1255].astype(float)

before = get('session'); assert not get('ui/state')['running']
stamp = (ROOT/'results/ui_metrics.json').stat().st_mtime_ns
wait(lambda: (ROOT/'results/ui_metrics.json').stat().st_mtime_ns != stamp)
wait(lambda: metrics()['history_count'] == len(before['history']) and 'world_reused' in metrics())
start = metrics()
wait(lambda: metrics()['world_reused'] > start['world_reused'] + 25)
wait(lambda: metrics()['world_renders'] > start['world_renders'])
report = dict(paused_frames_reused=True, full_resolution=[1880, 1100])
source = ROOT/'tests/native_ui_smoke.py'
e = {'__file__': str(source), '__name__': 'native_camera_helpers'}
exec(compile(source.read_text().split('before=state();')[0], str(source), 'exec'), e)
try:
    # Move the pointer onto the 3D viewport and use actual X11 wheel events.
    x, xt, d = e['x'], e['xt'], e['d']
    xt.XTestFakeMotionEvent(d, -1, e['rx'].value + 930, e['ry'].value + 450, 0); x.XSync(d, 0)
    original = capture('ui2_camera_before.png')
    for button in [4, 4]:
        xt.XTestFakeButtonEvent(d, button, 1, 0); xt.XTestFakeButtonEvent(d, button, 0, 0); x.XSync(d, 0)
    time.sleep(.3)
    zoomed = capture('ui2_camera_zoom.png')
    change = float(np.mean(np.abs(zoomed-original)))
    assert change > .5, change
    report.update(native_mouse_zoom_changes_scene=True, camera_pixel_mean_difference=change)
finally:
    # Stonefish scales radius by (1+s/15): opposite wheel ticks do not cancel.
    action(action='camera', operation='zoom', a=15*((15/14)**2-1), b=0)
try:
    previous = metrics()['pose_revision']
    action(action='step')
    wait(lambda: get('ui/state')['time'] > before['time'])
    wait(lambda: metrics()['pose_revision'] > previous and metrics()['rendered_pose_revision'] == metrics()['pose_revision'])
    expected = np.loadtxt(ROOT/'results/poses.txt', skiprows=1)
    applied = np.loadtxt(ROOT/'results/poses.txt.applied', skiprows=1)
    assert expected.shape == applied.shape == (17, 8)
    error = float(np.max(np.abs(expected-applied)))
    assert error < 1e-10, error
    report.update(new_model_pose_rendered=True, all_17_display_poses_match=True, pose_max_difference=error)
finally:
    restore = dict(before); restore.pop('schema', None)
    action(action='restore', **restore)
    wait(lambda: get('session') == before)
    wait(lambda: metrics()['history_count'] == len(before['history']) and metrics()['rendered_pose_revision'] == metrics()['pose_revision'])
report.update(passed=True, full_session_restored=True)
(ROOT/'results/ui2_render_validation.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
