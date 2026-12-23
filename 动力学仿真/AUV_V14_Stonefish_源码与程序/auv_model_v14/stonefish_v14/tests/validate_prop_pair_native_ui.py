"""Click the real installation switch and verify applied Stonefish poses."""
from pathlib import Path
import json
import time
import urllib.request
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'tests/native_ui_smoke.py'
helpers = {'__file__': str(source), '__name__': 'prop_pair_ui_helpers'}
exec(compile(source.read_text().split('before=state();')[0], str(source), 'exec'), helpers)
click, hud, wait, state, key = (helpers[k] for k in ('click','hud','wait','state','key'))


def session():
    return json.load(urllib.request.urlopen('http://127.0.0.1:8140/api/session', timeout=5))


before = session()
original = hud()
assert not state()['running'] and original['active_edit'] == -1
report = {}
try:
    if original['control_page'] != 0:
        click('buttons', 20)
    initial_enabled = state()['prop_pair_mount']['enabled']
    click('buttons', 16)
    wait(lambda: state()['prop_pair_mount']['enabled'] != initial_enabled)
    changed = state()
    assert changed['state'] == before['state'] and changed['time'] == before['time']
    report['native_switch_click_applied'] = True
    meta = json.loads((ROOT / 'assets/geometry.json').read_text())
    for _ in range(80):
        poses = np.loadtxt(ROOT / 'results/poses.txt.applied', skiprows=1)
        target = np.loadtxt(ROOT / 'results/poses.txt', skiprows=1)
        if poses.shape == target.shape and np.max(np.abs(poses-target)) < 1e-10:
            break
        time.sleep(.05)
    else:
        raise AssertionError('Stonefish did not apply the updated poses')
    report['stonefish_applied_pose_max_error'] = float(np.max(np.abs(poses-target)))
    for name, point in [('folding_prop','r_prop'), ('fixed_prop','r_fixed_prop')]:
        i = meta['parts'].index(name)
        assert np.isfinite(poses[i]).all()
    frame = ROOT / 'results/poses.txt.ppm'
    old_stamp = frame.stat().st_mtime_ns
    Path(str(frame) + '.request').touch()
    wait(lambda: frame.stat().st_mtime_ns > old_stamp)
    image = Image.open(frame)
    image.save(ROOT / 'results/prop_pair_switch_native.png')
    image.crop((10, 660, 602, 775)).save(ROOT / 'results/prop_pair_switch_control.png')
    click('buttons', 16)
    wait(lambda: state()['prop_pair_mount']['enabled'] == initial_enabled)
    assert session() == before
    report['native_switch_roundtrip_restores_exact_session'] = True
    click('fields', 100)
    wait(lambda: hud()['active_edit'] == 100)
    key(ord('5')); key(ord('5')); key(0xff0d)
    # Out-of-range input stays in the editor; it cannot change the command.
    assert hud()['active_edit'] == 100
    assert state()['command'] == before['command']
    key(0xff1b)
    wait(lambda: hud()['active_edit'] == -1)
    report['native_rejects_55_deg_input'] = True
finally:
    if hud()['active_edit'] != -1:
        key(0xff1b)
    if state()['prop_pair_mount']['enabled'] != before['prop_pair_mount']['enabled']:
        click('buttons', 16)
        wait(lambda: state()['prop_pair_mount']['enabled'] == before['prop_pair_mount']['enabled'])
    if original['control_page'] != 0:
        click('buttons', 21)
assert session() == before
report['passed'] = True
(ROOT / 'results/prop_pair_native_ui_validation.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
