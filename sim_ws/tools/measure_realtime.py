#!/usr/bin/env python3
"""Measure real service clocks; restore the entire session after each scenario."""
from pathlib import Path
import argparse,json,time,urllib.request
BASE=Path(__file__).resolve().parents[1];d=BASE/'native/auv_model_v14/stonefish_v14'
p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=8);p.add_argument('--port',type=int,default=8140);p.add_argument('--tag',default='visible');args=p.parse_args()
url=f'http://127.0.0.1:{args.port}'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(path):
 with opener.open(url+path,timeout=10) as response:return json.load(response)
def action(name,**kw):
 before=get('/api/state')['revision']
 request=urllib.request.Request(url+'/api/action',data=json.dumps({'action':name,**kw}).encode(),headers={'Content-Type':'application/json'})
 with opener.open(request,timeout=10) as response:response.read()
 if name in ('run','pause'):return
 deadline=time.monotonic()+30
 while time.monotonic()<deadline:
  s=get('/api/state')
  if s.get('error'):raise AssertionError(s['error'])
  if s['revision']>before:return s
  time.sleep(.02)
 raise TimeoutError(name)
action('pause');time.sleep(.5);session=get('/api/session');rows=[]
try:
 for name,cmd,initial in [('stationary',{'pump_front':0,'pump_rear':0},None),('propulsion',{'folding_prop_rpm':2000,'fixed_prop_rpm':1500,'pump_front':1,'pump_rear':.5},None),('half_cabin',{'pump_front':.4,'pump_rear':.3,'fold_front_deg':20,'fold_rear_deg':20},'half')]:
  action('command',command=cmd,dt=.02)
  x=[0.]*12;x[2]=1.
  if initial:
   capacity=session['parameters']['flood']['capacity_m3'];x += [capacity*.5,capacity*.5]
  action('initial',state=x)
  action('run');time.sleep(1)
  before=get('/api/state');start=time.monotonic();time.sleep(args.seconds);end=time.monotonic();after=get('/api/state')
  action('pause');time.sleep(.5)
  assert not after.get('error'),after.get('error')
  metrics=json.loads((d/'results/ui_metrics.json').read_text()) if (d/'results/ui_metrics.json').exists() else {}
  row={'scenario':name,'wall_seconds':end-start,'simulated_seconds':after['time']-before['time'],'rtf':(after['time']-before['time'])/(end-start),'step_wall':after['step_wall'],'sample_dt':after['dt'],'native_batch':after['partial_batch'],'pitch_rad':after['state'][4],'viewer_fps':metrics.get('fps'),'gpu_ms':metrics.get('gpu_ms')};rows.append(row);print(json.dumps(row),flush=True)
finally:
 action('pause');time.sleep(.5)
 restored=action('restore',**{k:v for k,v in session.items() if k!='schema'})
 assert restored['state']==session['state']
 out=BASE/'verification/20261115_realtime';out.mkdir(exist_ok=True)
 (out/f'{args.tag}_timing.json').write_text(json.dumps({'scenarios':rows,'session_restored':True},indent=2))
