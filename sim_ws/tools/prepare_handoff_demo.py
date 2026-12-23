#!/usr/bin/env python3
"""Prepare a fresh connected instance for the documented straight AUV demo."""
import argparse
import json
import time
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--backend-port', type=int, default=8140)
parser.add_argument('--web-port', type=int, default=8765)
parser.add_argument('--mission-id', default='handoff_20261117_auv_straight')
parser.add_argument('--output', type=Path, default=Path('sim_ws/verification/20261117_handoff_demo'))
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
opener = build_opener(ProxyHandler({}))

def request(path, payload=None, *, web=False):
    port = args.web_port if web else args.backend_port
    req = Request(f'http://127.0.0.1:{port}{path}',
                  data=None if payload is None else json.dumps(payload).encode(),
                  headers={'Content-Type': 'application/json'})
    with opener.open(req, timeout=8) as response:
        return json.load(response)

def action(name, **values):
    return request('/api/action', {'action': name, **values})

deadline = time.monotonic() + 50
while True:
    try:
        plant = request('/api/state')
        if 'state' in plant:
            break
    except (OSError, ValueError):
        pass
    if time.monotonic() > deadline:
        raise RuntimeError('V14 backend did not become ready')
    time.sleep(.2)
ros = request('/api/state', web=True)
if plant.get('running') or plant['time'] > .05 or (ros.get('mission') or {}).get('mission_id'):
    raise RuntimeError('Demo setup requires a fresh idle instance; existing session was preserved')
session = request('/api/session')
(args.output/'before_setup_session.json').write_text(json.dumps(session))
capacity = session['parameters']['flood']['capacity_m3']
revision = plant['revision']
action('initial', state=[0., 0., 1., 0., 0., 0., 0., 0., 0., 0., 0., 0., capacity])
deadline = time.monotonic() + 20
while request('/api/state')['revision'] <= revision:
    if time.monotonic() > deadline:
        raise RuntimeError('Initial state update timed out')
    time.sleep(.05)
action('owner', owner='ros')
action('run')
time.sleep(1.2)
mission = {'mission_id': args.mission_id, 'waypoints': [
    {'north_m': n, 'east_m': 0., 'down_m': 1., 'acceptance_radius_m': 2., 'required_mode': 'AUV'}
    for n in (100., 600.)]}
ack = request('/api/mission', mission, web=True)
(args.output/'mission.json').write_text(json.dumps({'mission': mission, 'publication': ack}, indent=2))
rows = []
with (args.output/'startup_telemetry.jsonl').open('w') as stream:
    for _ in range(12):
        plant = request('/api/state')
        ros = request('/api/state', web=True)
        row = {'plant': plant, 'ros': ros}
        rows.append(row)
        stream.write(json.dumps(row) + '\n')
        stream.flush()
        if plant.get('error') or (ros.get('mode') or {}).get('state') == 'S6':
            action('pause')
            raise RuntimeError('Demo startup failed; session paused, inspect startup_telemetry.jsonl')
        time.sleep(.5)
last = rows[-1]
if (last['ros'].get('mode') or {}).get('state') != 'S2' or last['plant']['state'][6] <= .1:
    action('pause')
    raise RuntimeError('AUV control did not establish forward motion; inspect startup_telemetry.jsonl')
report = {'description': 'Live original V14 + ROS straight AUV waypoint demonstration; not six-case acceptance',
          'backend_port': args.backend_port, 'web_port': args.web_port,
          'ros_domain_id': 225, 'running': last['plant']['running'],
          'time_s': last['plant']['time'], 'state': last['plant']['state'],
          'mode': last['ros'].get('mode'), 'mission': last['ros'].get('mission'),
          'control_status': last['ros'].get('control_status'),
          'viewer_active': last['plant'].get('viewer_active')}
(args.output/'startup_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps(report, ensure_ascii=False, indent=2))
