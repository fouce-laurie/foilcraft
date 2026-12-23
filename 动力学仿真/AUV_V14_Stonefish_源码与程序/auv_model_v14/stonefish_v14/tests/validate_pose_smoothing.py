"""Exercise the real viewer on synthetic pose files and a read-only mock API."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import copy
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
import threading
import time
import urllib.request
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--depth', type=float, default=0.)
parser.add_argument('--report-prefix', default='fps4')
parser.add_argument('--steps', type=int, default=12)
parser.add_argument('--interval', type=float, default=.2)
parser.add_argument('--minimum-scene-fps', type=float, default=0.)
parser.add_argument('--paused-input-check', action='store_true')
options = parser.parse_args()
report_name = options.report_prefix + ('_underwater_smoothing_validation.json' if options.depth else '_smoothing_validation.json')
packet = json.load(urllib.request.urlopen('http://127.0.0.1:8140/api/ui/state'))
packet.update(history_count=0, history_epoch=1, running=False)
packet['command'] = copy.deepcopy(packet['command'])


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        raw = json.dumps(packet).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        self.send_error(403, 'Read-only test API')


api = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=api.serve_forever, daemon=True).start()
folder = Path(tempfile.mkdtemp(prefix='pose-smoothing-', dir=ROOT / 'results'))
poses = folder / 'poses.txt'
base = np.loadtxt(ROOT / 'results/poses.txt', skiprows=1)
assert base.shape == (17, 8)
base[:, 2] += options.depth


def write_pose(t, shift):
    target = base.copy()
    target[:, 0] += shift
    lines = [f'{t:.17g} 17'] + [' '.join(f'{v:.17g}' for v in row) for row in target]
    temporary = folder / 'poses.tmp'
    temporary.write_text('\n'.join(lines) + '\n')
    temporary.replace(poses)
    return target


write_pose(100., 0.)
env = dict(os.environ, V14_CONTROL_PORT=str(api.server_port))
stonefish = Path(env.get('V14_STONEFISH_ROOT', '/home/nvidia/Documents/Codex/2026-10-27/bang/outputs/stonefish'))
env['LD_LIBRARY_PATH'] = str(stonefish / 'lib') + ':' + str(stonefish / 'deps/usr/lib/aarch64-linux-gnu') + ':' + env.get('LD_LIBRARY_PATH', '')
observed, metrics = [], []
with (ROOT / 'results' / (options.report_prefix + ('_underwater' if options.depth else '') + '_smoothing_test.log')).open('w') as log:
    process = subprocess.Popen([str(ROOT / 'build/v14_stonefish'), str(ROOT / 'assets/auv_v14.scn'), str(poses)],
                               env=env, stdout=log, stderr=log)
    try:
        deadline = time.monotonic() + 45
        while not (folder / 'ui_metrics.json').exists():
            assert process.poll() is None, 'Viewer stopped'
            assert time.monotonic() < deadline, 'Viewer startup timed out'
            time.sleep(.05)
        # Camera/asset startup has finished. Send batches at solver cadence, without
        # running the user's solver or sending it any action.
        for step in range(1, options.steps + 1):
            target = write_pose(100. + step * .16, step * .1)
            deadline = time.monotonic() + options.interval
            while time.monotonic() < deadline:
                try:
                    text = Path(str(poses) + '.applied').read_text()
                    lines = text.splitlines()
                    observed.append((float(lines[0].split()[0]), float(lines[1].split()[0])))
                    metrics.append(json.loads((folder / 'ui_metrics.json').read_text()))
                except FileNotFoundError:
                    pass
                time.sleep(.004)
        time.sleep(.3)
        actual = np.loadtxt(str(poses) + '.applied', skiprows=1)
        error = float(np.max(np.abs(actual - target)))
        assert error < 1e-10, error
        assert len(set(observed)) > 35, 'Poses still update only once per batch'
        assert all(b[0] >= a[0] for a, b in zip(observed, observed[1:])), 'Displayed time went backwards'
        assert all(base[0, 0] - 1e-10 <= x <= target[0, 0] + 1e-10 for _, x in observed), 'Extrapolated beyond solved poses'
        # A reset must replace the display immediately, including simulation time.
        target = write_pose(0., -.2)
        deadline = time.monotonic() + .3
        while time.monotonic() < deadline:
            if Path(str(poses) + '.applied').read_text().split()[0] == '0':
                break
            time.sleep(.005)
        actual = np.loadtxt(str(poses) + '.applied', skiprows=1)
        assert np.max(np.abs(actual - target)) < 1e-10, 'Reset did not snap'
        moving = [m for m in metrics if m.get('display_pose_updates_hz', 0) > 20]
        assert moving, 'No display pose rate observed'
        windows = list({m['world_renders']: m for m in moving}.values())
        steady = windows[-4:]
        scene_fps = float(np.median([m['world_renders_hz'] for m in steady]))
        report = dict(passed=scene_fps >= options.minimum_scene_fps, depth_offset_m=options.depth, model_pose_batches=options.steps, distinct_displayed_poses=len(set(observed)),
                      endpoint_max_error=error, all_17_parts_reach_exact_endpoint=True,
                      reset_snaps=True, no_extrapolation=True, live_model_actions=0,
                      median_fps=float(np.median([m['fps'] for m in moving])),
                      median_display_pose_updates_hz=float(np.median([m['display_pose_updates_hz'] for m in moving])),
                      median_model_pose_updates_hz=float(np.median([m['model_pose_updates_hz'] for m in moving])),
                      scene_renders_hz_last_moving_window=metrics[-1]['world_renders_hz'],
                      fps_last_moving_window=metrics[-1]['fps'],
                      steady_scene_fps_median=scene_fps,
                      steady_window_fps_median=float(np.median([m['fps'] for m in steady])),
                      steady_metrics=steady,
                      native_background_blurs=max(m['background_draws'] for m in moving),
                      test_directory=str(folder),
                      source_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                     for name in ('cpp/render_reuse.cpp', 'cpp/render_reuse.hpp', 'cpp/viewer.cpp', 'build/v14_stonefish')})
        if options.paused_input_check:
            # Window expose notifications are presentation events. Exercise
            # them on this temporary viewer, never on the user's window.
            import ctypes as C
            x = C.CDLL('libX11.so.6')
            x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p
            display=x.XOpenDisplay(None);assert display
            x.XDefaultRootWindow.argtypes=[C.c_void_p];x.XDefaultRootWindow.restype=C.c_ulong
            x.XQueryTree.argtypes=[C.c_void_p,C.c_ulong,C.POINTER(C.c_ulong),C.POINTER(C.c_ulong),C.POINTER(C.POINTER(C.c_ulong)),C.POINTER(C.c_uint)]
            x.XFetchName.argtypes=[C.c_void_p,C.c_ulong,C.POINTER(C.c_char_p)]
            x.XFree.argtypes=[C.c_void_p]
            x.XClearArea.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_int,C.c_uint,C.c_uint,C.c_int]
            x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p]
            def find_window(window):
                name=C.c_char_p()
                if x.XFetchName(display,window,C.byref(name)) and name.value:
                    title=name.value.decode(errors='replace');x.XFree(name)
                    if title=='AUV V14 Stonefish':return window
                root=C.c_ulong();parent=C.c_ulong();children=C.POINTER(C.c_ulong)();count=C.c_uint()
                if x.XQueryTree(display,window,C.byref(root),C.byref(parent),C.byref(children),C.byref(count)):
                    values=[children[i] for i in range(count.value)]
                    if children:x.XFree(children)
                    for child in values:
                        found=find_window(child)
                        if found:return found
            window=find_window(x.XDefaultRootWindow(display));assert window
            time.sleep(1.2)
            deadline=time.monotonic()+5.;paused=[];stamp=0
            try:
                while time.monotonic()<deadline:
                    x.XClearArea(display,window,0,0,1,1,1);x.XFlush(display)
                    path=folder/'ui_metrics.json'
                    if path.stat().st_mtime_ns!=stamp:
                        stamp=path.stat().st_mtime_ns;paused.append(json.loads(path.read_text()))
                    time.sleep(.05)
            finally:x.XCloseDisplay(display)
            steady_pause=paused[-3:]
            assert len(steady_pause)==3
            assert max(m['world_renders_hz'] for m in steady_pause)<4, 'Expose events still rerender the paused ocean'
            assert min(m['fps'] for m in steady_pause)>50, 'Paused input response below validation threshold'
            report['paused_expose_storm_checked']=True
            report['paused_metrics']=steady_pause
            assert np.max(np.abs(np.loadtxt(str(poses)+'.applied',skiprows=1)-target))<1e-10
        assert report['native_background_blurs'] == 0
        (ROOT / 'results' / report_name).write_text(json.dumps(report, indent=2))
        print(json.dumps(report, indent=2))
        assert report['passed'], f'Scene rate {scene_fps:.2f} below requested validation threshold'
    finally:
        process.terminate()
        process.wait(timeout=15)
        api.shutdown()
