"""Exercise the browser GUI over the local Chromium DevTools connection."""
from pathlib import Path
import json,time,urllib.request,base64,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'runtime/python'))
import websocket
pages=json.load(urllib.request.urlopen('http://127.0.0.1:9225/json'))
ws=websocket.create_connection(next(t['webSocketDebuggerUrl'] for t in pages if t['type']=='page'));seq=0;errors=[]
def call(method,params=None):
 global seq
 seq+=1;ws.send(json.dumps(dict(id=seq,method=method,params=params or {})))
 while True:
  message=json.loads(ws.recv())
  if message.get('method')=='Runtime.exceptionThrown':errors.append(message['params'])
  if message.get('id')==seq:
   if 'error' in message:raise RuntimeError(message['error'])
   return message['result']
def evaluate(expression):
    result=call('Runtime.evaluate',dict(expression=expression,returnByValue=True,awaitPromise=True))
    if 'exceptionDetails' in result:raise AssertionError(result['exceptionDetails'])
    return result['result'].get('value')
call('Runtime.enable');call('Page.enable');call('Emulation.setDeviceMetricsOverride',dict(width=1720,height=1080,deviceScaleFactor=1,mobile=False));call('Page.navigate',dict(url='http://127.0.0.1:8140'));time.sleep(2)
checks={}
checks['control_count']=evaluate("document.querySelectorAll('.control').length")
checks['plot_canvases']=evaluate("document.querySelectorAll('canvas').length")
checks['frame_width']=evaluate("document.querySelector('#frame').naturalWidth")
for label in ['状态','载荷','舱水 / 泵','机构明细']:
 evaluate("[...document.querySelectorAll('#monitor-tabs button')].find(b=>b.textContent==="+json.dumps(label)+").click()")
 checks['monitor_'+label]=evaluate("document.querySelector('#telemetry').textContent.length")>0
for label in ['运动','姿态','速度','载荷']:
 evaluate("[...document.querySelectorAll('#plot-tabs button')].find(b=>b.textContent==="+json.dumps(label)+").click()")
checks['initial_dialog']=evaluate("editInitial();document.querySelectorAll('#initial-inputs input').length")
evaluate("document.querySelector('#initial-dialog').close()")
checks['parameters_dialog']=evaluate("(async()=>{await editParameters();return document.querySelector('#parameters').value.length})()")
evaluate("document.querySelector('#parameter-dialog').close();monitor='状态';plot='运动';renderTelemetry();drawPlots()")
checks['no_js_exceptions']=not errors;checks['exceptions']=errors
checks['status']=evaluate("document.querySelector('#status').textContent")
assert checks['control_count']==19 and checks['plot_canvases']==4 and checks['frame_width']==1120 and checks['initial_dialog']==13 and checks['parameters_dialog']>1000 and checks['no_js_exceptions'],checks
image=call('Page.captureScreenshot',dict(format='png'));(ROOT/'results/gui.png').write_bytes(base64.b64decode(image['data']));(ROOT/'results/gui_validation.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print(json.dumps(checks,ensure_ascii=False,indent=2));ws.close()
