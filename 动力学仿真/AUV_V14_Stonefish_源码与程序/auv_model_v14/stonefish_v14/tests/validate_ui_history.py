"""Check the compact native transport, complete history and same-session reload."""
from pathlib import Path
import argparse,json,struct,time,urllib.request
parser=argparse.ArgumentParser();parser.add_argument('--output',default='ui_history_validation.json');args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1];BASE='http://127.0.0.1:8140/api/'
def get(name):
    raw=urllib.request.urlopen(BASE+name,timeout=30).read();return json.loads(raw),len(raw)
def history_hash(rows):
    value=14695981039346656037
    for row in rows:
        values=[row['time'],row.get('fold_front_deg',0),row.get('water_mass_kg',0),*row['state'][:14],*row['wrench'],*row['model_wrench'],*row['acceleration'],*row['pump_flows_m3_s']]
        assert len(values)==37
        if 'slosh' in row:assert len(row['slosh'])==28;values.extend(row['slosh'])
        for byte in struct.pack('<'+str(len(values))+'d',*values):value=((value^byte)*1099511628211)&0xffffffffffffffff
    return format(value,'x')
def wait_history(count,expected):
    deadline=time.monotonic()+30
    while time.monotonic()<deadline:
        data=json.loads((ROOT/'results/ui_metrics.json').read_text())
        if data['history_count']==count and data.get('history_hash')==expected:return
        time.sleep(.1)
    raise AssertionError('Displayed history differs from complete server samples')
session,_=get('session');state,full_bytes=get('state');assert not state['running'];compact,ui_bytes=get('ui/state')
for key,value in compact.items():assert state[key]==value,key
rows=[]
while len(rows)<state['history_count']:
    page,_=get('ui/history?from='+str(len(rows))+'&epoch='+str(state['history_epoch']));assert page['epoch']==state['history_epoch'];assert page['rows'];rows.extend(page['rows'])
assert rows==session['history'];expected=history_hash(rows);wait_history(len(rows),expected)
restore=dict(session);restore.pop('schema',None)
request=urllib.request.Request(BASE+'action',data=json.dumps(dict(action='restore',**restore)).encode(),headers={'Content-Type':'application/json'});urllib.request.urlopen(request,timeout=30).read()
deadline=time.monotonic()+30
while time.monotonic()<deadline:
    after,_=get('state')
    if after['revision']>state['revision'] and after['history_count']==len(rows):break
    time.sleep(.05)
assert after['history_epoch']!=state['history_epoch'];wait_history(len(rows),expected);assert get('session')[0]==session
report=dict(passed=True,complete_history_count=len(rows),displayed_double_values_match=True,same_count_reload_without_duplicates=True,all_gui_values_preserved=True,full_state_bytes=full_bytes,ui_state_bytes=ui_bytes,payload_reduction=1-ui_bytes/full_bytes)
(ROOT/'results'/args.output).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
