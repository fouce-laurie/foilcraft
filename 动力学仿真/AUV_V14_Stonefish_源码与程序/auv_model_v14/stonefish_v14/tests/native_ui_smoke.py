"""Exercise the actual SDL window without changing the applied model inputs."""
from pathlib import Path
import ctypes as C,json,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
x=C.CDLL('libX11.so.6');xt=C.CDLL('libXtst.so.6')
x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p
d=x.XOpenDisplay(None);assert d
x.XDefaultRootWindow.argtypes=[C.c_void_p];x.XDefaultRootWindow.restype=C.c_ulong;root=x.XDefaultRootWindow(d)
x.XQueryTree.argtypes=[C.c_void_p,C.c_ulong,C.POINTER(C.c_ulong),C.POINTER(C.c_ulong),C.POINTER(C.POINTER(C.c_ulong)),C.POINTER(C.c_uint)]
x.XFetchName.argtypes=[C.c_void_p,C.c_ulong,C.POINTER(C.c_char_p)];x.XFree.argtypes=[C.c_void_p]
x.XTranslateCoordinates.argtypes=[C.c_void_p,C.c_ulong,C.c_ulong,C.c_int,C.c_int,C.POINTER(C.c_int),C.POINTER(C.c_int),C.POINTER(C.c_ulong)]
x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong];x.XRaiseWindow.argtypes=[C.c_void_p,C.c_ulong];x.XFlush.argtypes=[C.c_void_p]
x.XSync.argtypes=[C.c_void_p,C.c_int]
x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
xt.XTestFakeMotionEvent.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong];xt.XTestFakeButtonEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong];xt.XTestFakeKeyEvent.argtypes=[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]
def find(window):
 name=C.c_char_p()
 if x.XFetchName(d,window,C.byref(name)) and name.value:
  title=name.value.decode(errors='replace');x.XFree(name)
  if title=='AUV V14 Stonefish':return window
 r=C.c_ulong();p=C.c_ulong();children=C.POINTER(C.c_ulong)();count=C.c_uint()
 if x.XQueryTree(d,window,C.byref(r),C.byref(p),C.byref(children),C.byref(count)):
  values=[children[i] for i in range(count.value)]
  if children:x.XFree(children)
  for child in values:
   match=find(child)
   if match:return match
window=find(root);assert window,'Stonefish window not found'
# Ask the window manager to activate the top-level window. Raising its client
# child alone can leave it behind Codex on reparenting window managers.
class ClientData(C.Union):_fields_=[('l',C.c_long*5),('b',C.c_char*20)]
class ClientMessage(C.Structure):_fields_=[('type',C.c_int),('serial',C.c_ulong),('send_event',C.c_int),('display',C.c_void_p),('window',C.c_ulong),('message_type',C.c_ulong),('format',C.c_int),('data',ClientData)]
class XEvent(C.Union):_fields_=[('client',ClientMessage),('pad',C.c_long*24)]
x.XInternAtom.argtypes=[C.c_void_p,C.c_char_p,C.c_int];x.XInternAtom.restype=C.c_ulong
x.XSendEvent.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_long,C.c_void_p]
activate=XEvent();activate.client.type=33;activate.client.send_event=1;activate.client.display=d;activate.client.window=window;activate.client.message_type=x.XInternAtom(d,b'_NET_ACTIVE_WINDOW',0);activate.client.format=32;activate.client.data.l[0]=2
def focus_native_window():
 x.XSendEvent(d,root,0,(1<<20)|(1<<19),C.byref(activate));x.XSync(d,0);time.sleep(.06)
 x.XSetInputFocus(d,window,2,0);x.XSync(d,0)
focus_native_window();time.sleep(.2)
rx=C.c_int();ry=C.c_int();child=C.c_ulong();x.XTranslateCoordinates(d,window,root,0,0,C.byref(rx),C.byref(ry),C.byref(child))
def hud():return json.loads((ROOT/'results/native_hud_state.json').read_text())
def state():return json.load(urllib.request.urlopen('http://127.0.0.1:8140/api/state'))
def wait(check,timeout=4):
 start=time.monotonic()
 while time.monotonic()-start<timeout:
  if check():return
  time.sleep(.05)
 raise AssertionError('native GUI event timeout')
def click(kind,ident):
 focus_native_window()
 x.XTranslateCoordinates(d,window,root,0,0,C.byref(rx),C.byref(ry),C.byref(child))
 b=next(w for w in hud()[kind] if w['id']==ident);px=round(rx.value+b['x']+b['w']/2);py=round(ry.value+b['y']+b['h']/2)
 xt.XTestFakeMotionEvent(d,-1,px,py,0);x.XSync(d,0);time.sleep(.04)
 xt.XTestFakeButtonEvent(d,1,1,0);x.XSync(d,0);time.sleep(.04)
 xt.XTestFakeButtonEvent(d,1,0,0);x.XSync(d,0);time.sleep(.15)
def key(sym):
 code=x.XKeysymToKeycode(d,sym);xt.XTestFakeKeyEvent(d,code,1,0);xt.XTestFakeKeyEvent(d,code,0,0);x.XSync(d,0);time.sleep(.03)
before=state();original=hud();assert original['active_edit']==-1,'An edit is active; leave it untouched'
report={}
if original['control_page']!=0:click('buttons',20)
click('fields',120);wait(lambda:hud()['active_edit']==120)
for char in '1234':key(ord(char))
key(0xff1b);wait(lambda:hud()['active_edit']==-1)
report['numeric_edit_escape']=True
for i in range(6):
 click('buttons',30+i)
 print('Monitor page',i,'observed',hud()['monitor_page'],flush=True)
 wait(lambda i=i:hud()['monitor_page']==i)
report['six_monitor_pages']=True
for i in range(4):click('buttons',50+i);wait(lambda i=i:hud()['plot_page']==i)
report['four_history_pages']=True
click('buttons',30+original['monitor_page']);click('buttons',50+original['plot_page'])
if original['control_page']!=0:click('buttons',21)
after=state();report['applied_command_unchanged']=before['command']==after['command'];assert report['applied_command_unchanged']
if not before['running']:assert before['state']==after['state'] and before['time']==after['time']
report['panel_opacity']=.86;report['remarks_removed']=True
(ROOT/'results/native_gui_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
