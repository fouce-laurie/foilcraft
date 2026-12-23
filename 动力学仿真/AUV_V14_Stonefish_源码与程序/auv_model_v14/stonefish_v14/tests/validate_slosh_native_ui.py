"""Exercise demo controls in Stonefish and check reversible session changes."""
from pathlib import Path
import csv,io,json,statistics,time,urllib.request
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8140/api/'
source=ROOT/'tests/native_ui_smoke.py';e={'__file__':str(source),'__name__':'slosh_ui_helpers'}
exec(compile(source.read_text().split('before=state();')[0],str(source),'exec'),e)
click,hud=e['click'],e['hud']
def get(name):return json.load(urllib.request.urlopen(BASE+name,timeout=30))
def action(**v):
 request=urllib.request.Request(BASE+'action',data=json.dumps(v).encode(),headers={'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(request,timeout=30))
def wait(check,timeout=30):
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  current=get('ui/state');assert not current['error'],current['error']
  if check():return
  time.sleep(.04)
 raise AssertionError('Native slosh action timed out')
before=get('session');assert not get('ui/state')['running'];report={}
try:
 click('buttons',13);wait(lambda:get('ui/state')['slosh']['active'])
 assert get('ui/state')['slosh']['enabled'] and len(get('ui/state')['state'])==16
 assert hud()['monitor_page']==6 and hud()['plot_page']==4
 report['native_preview_button']=True
 click('buttons',0);started=time.monotonic();frames=[];last=0
 while time.monotonic()-started<4:
  data=get('ui/state');assert not data['error']
  p=ROOT/'results/ui_metrics.json';stamp=p.stat().st_mtime_ns
  if stamp!=last:last=stamp;frames.append(json.loads(p.read_text()))
  time.sleep(.1)
 click('buttons',1);wait(lambda:not get('ui/state')['running']);time.sleep(.5)
 session=get('session');rows=session['history'];peak=max(abs(v) for row in rows for v in row.get('slosh',[0]*28)[10:12]);assert peak>0
 assert all(len(row['state'])==16 and len(row['slosh'])==28 for row in rows)
 assert all(abs(b['time']-a['time']-session['dt'])<1e-9 for a,b in zip(rows,rows[1:]))
 report.update(complete_samples=len(rows),peak_wall_force_N=peak,native_fps_median=statistics.median(r['fps'] for r in frames))
 csv_rows=list(csv.reader(io.StringIO(urllib.request.urlopen(BASE+'csv').read().decode())));assert all(len(row)==len(csv_rows[0])==23 for row in csv_rows)
 report['extended_state_csv_columns_correct']=True
 restore=dict(session);restore.pop('schema',None);revision=get('ui/state')['revision'];action(action='restore',**restore);wait(lambda:get('ui/state')['revision']>revision);assert get('session')==session
 report['enabled_session_reload_preserves_all_states']=True
 click('buttons',12);wait(lambda:abs(get('ui/state')['state'][15]-.25)<1e-12);report['native_excitation_button']=True
 click('buttons',14);wait(lambda:not get('ui/state')['slosh']['enabled']);assert get('session')==before;report['native_return_restores_original_session']=True
 click('buttons',11);wait(lambda:get('ui/state')['slosh']['enabled']);assert get('ui/state')['state'][:14]==before['state'];report['enabling_preserves_body_and_water_state']=True
 click('buttons',11);wait(lambda:not get('ui/state')['slosh']['enabled']);assert get('ui/state')['state']==before['state'];report['native_disable_restores_14_state_mode']=True
 click('buttons',14);wait(lambda:get('session')==before)
 report.update(passed=True,original_session_preserved=True)
finally:
 action(action='pause');time.sleep(.5)
 if get('session')!=before:
  restore=dict(before);restore.pop('schema',None);action(action='restore',**restore);wait(lambda:get('session')==before)
(ROOT/'results/slosh_native_ui_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
