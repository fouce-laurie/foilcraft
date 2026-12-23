"""Measure actual SDL render-loop frames on all history tabs, preserving state."""
from pathlib import Path
import argparse,json,statistics,time
parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--windows',type=int,default=4);args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tests/native_ui_smoke.py'
scope={'__file__':str(source),'__name__':'ui_metrics_helpers'}
exec(compile(source.read_text().split('before=state();')[0],str(source),'exec'),scope)
click,hud,state,wait=scope['click'],scope['hud'],scope['state'],scope['wait']
before=state();assert not before['running'];original=hud()['plot_page'];path=ROOT/'results/ui_metrics.json'
deadline=time.monotonic()+45
while time.monotonic()<deadline:
    if path.exists() and json.loads(path.read_text())['history_count']==before['history_count']:break
    time.sleep(.1)
else:raise TimeoutError('Full history not loaded')
report={}
try:
    for page in [3,0,1,2]:
        click('buttons',50+page);wait(lambda:hud()['plot_page']==page,20)
        last=path.stat().st_mtime_ns;rows=[];discard=1;deadline=time.monotonic()+30
        while len(rows)<args.windows and time.monotonic()<deadline:
            if path.stat().st_mtime_ns!=last:
                last=path.stat().st_mtime_ns;row=json.loads(path.read_text())
                if discard:discard-=1
                else:rows.append(row)
            time.sleep(.05)
        assert len(rows)==args.windows
        report[str(page)]=dict(fps_median=statistics.median(r['fps'] for r in rows),frame_p95_ms=max(r['frame_p95_ms'] for r in rows),consume_ms=statistics.mean(r['consume_ms'] for r in rows),paint_ms=statistics.mean(r['paint_ms'] for r in rows),chart_ms=statistics.mean(r['chart_ms'] for r in rows),history_count=before['history_count'],windows=rows)
        print('Page',page,report[str(page)]['fps_median'],'FPS',flush=True)
finally:
    click('buttons',50+original)
    after=state();assert before['state']==after['state'] and before['time']==after['time'] and before['command']==after['command']
(ROOT/'results'/args.output).write_text(json.dumps(report,indent=2))
