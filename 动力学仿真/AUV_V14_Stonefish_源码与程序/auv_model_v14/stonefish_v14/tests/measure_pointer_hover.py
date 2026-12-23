"""Read-only native hover measurement; no model commands or simulation steps."""
from pathlib import Path
import json
import time
import argparse

parser=argparse.ArgumentParser()
parser.add_argument('--output',required=True)
args=parser.parse_args()
source=Path(__file__).with_name('native_ui_smoke.py')
env={'__file__':str(source),'__name__':'native_pointer_helpers'}
exec(compile(source.read_text().split('before=state();')[0],str(source),'exec'),env)
ROOT=source.resolve().parents[1]
def metrics():return json.loads((ROOT/'results/ui_metrics.json').read_text())
before=env['state']()
assert not before['running'], 'This measurement only observes a paused session'
x,xt,d=env['x'],env['xt'],env['d']
rx,ry=env['rx'].value,env['ry'].value
time.sleep(1.2)  # Let startup/focus exposure maintenance settle.
start=metrics();samples=[];revision=(ROOT/'results/ui_metrics.json').stat().st_mtime_ns
deadline=time.monotonic()+4
while time.monotonic()<deadline:
    tick=int(time.monotonic()*100)
    xt.XTestFakeMotionEvent(d,-1,rx+820+tick%180,ry+450+tick%20,0)
    x.XSync(d,0)
    stamp=(ROOT/'results/ui_metrics.json').stat().st_mtime_ns
    if stamp!=revision:
        revision=stamp;samples.append(metrics())
    time.sleep(.008)
end=metrics();after=env['state']()
assert before['state']==after['state'] and before['time']==after['time'] and before['command']==after['command']
report=dict(simulation_advanced=False,samples=samples,
            world_renders=end['world_renders']-start['world_renders'],
            world_reused=end['world_reused']-start['world_reused'],
            average_fps=sum(s['fps'] for s in samples)/len(samples),
            worst_frame_p95_ms=max(s['frame_p95_ms'] for s in samples))
(ROOT/'results'/args.output).write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
