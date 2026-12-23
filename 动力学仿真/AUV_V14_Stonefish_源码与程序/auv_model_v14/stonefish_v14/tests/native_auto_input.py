"""Check automatic command submission through the actual Stonefish controls."""
from pathlib import Path
import json,runpy,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
e=runpy.run_path(str(ROOT/'tests/native_ui_smoke.py'))
click,key,wait,hud,state=e['click'],e['key'],e['wait'],e['hud'],e['state']
before=state();assert not before['running'];original_page=hud()['control_page']
def edit(ident,value,confirm=0xff0d):
    click('fields',ident)
    for char in str(value):key(ord(char))
    key(confirm)
def settled(field,value):
    wait(lambda:abs(state()['command'][field]-value)<1e-6,12)
    wait(lambda:not hud()['dirty'],12)
report={'apply_button_removed':all(b['id']!=4 for b in hud()['buttons'])}
try:
    if hud()['control_page']!=0:click('buttons',20)
    edit(120,123);settled('folding_prop_rpm',123);report['enter_applies_immediately']=True
    edit(120,before['command']['folding_prop_rpm'],0xff09);key(0xff1b);settled('folding_prop_rpm',before['command']['folding_prop_rpm']);report['tab_applies_immediately']=True
    stroke=before['command']['piston_front_m'];plus=stroke<.199
    click('buttons',152 if plus else 151);settled('piston_front_m',stroke+(.001 if plus else -.001))
    click('buttons',151 if plus else 152);settled('piston_front_m',stroke);report['plus_minus_apply_immediately']=True
    f=next(f for f in hud()['fields'] if f['id']==220);left=e['rx'].value+f['x']-178;y=round(e['ry'].value+f['y']+28)
    xt,x,d=e['xt'],e['x'],e['d'];xt.XTestFakeMotionEvent(d,-1,round(left+214*.2),y,0);xt.XTestFakeButtonEvent(d,1,1,0)
    for position in [.8,.35]:xt.XTestFakeMotionEvent(d,-1,round(left+214*position),y,0)
    xt.XTestFakeButtonEvent(d,1,0,0);x.XFlush(d)
    settled('pump_front',round(214*.35)/214);report['slider_latest_value_applies']=True
    edit(220,before['command']['pump_front']);settled('pump_front',before['command']['pump_front'])
    edit(300,.025);wait(lambda:abs(state()['dt']-.025)<1e-9,12)
    edit(300,before['dt']);wait(lambda:abs(state()['dt']-before['dt'])<1e-9,12);report['sample_time_applies_immediately']=True
    click('buttons',21);edit(500,.123);time.sleep(.3)
    assert state()['initial']==before['initial'];report['initial_still_requires_application']=True
    edit(500,before['initial'][0]);click('buttons',20)
    after=state();assert after['state']==before['state'] and after['time']==before['time'] and after['command']==before['command']
    report['original_state_and_commands_restored']=True
finally:
    if hud()['active_edit']!=-1:key(0xff1b)
    current=state()
    if current['command']!=before['command'] or current['dt']!=before['dt']:
        request=urllib.request.Request('http://127.0.0.1:8140/api/action',data=json.dumps(dict(action='command',command=before['command'],dt=before['dt'])).encode(),headers={'Content-Type':'application/json'});urllib.request.urlopen(request).read()
    if original_page!=hud()['control_page']:click('buttons',20+original_page)
(ROOT/'results/auto_input_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
