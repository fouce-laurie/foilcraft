"""Local X11 helper for recording only explicitly selected application windows."""
import ctypes as C
import re
import subprocess
import time


def windows():
    result=subprocess.run(['xwininfo','-root','-tree'],capture_output=True,text=True,check=True)
    return {int(m[1],16):m[2] for m in re.finditer(r'(0x[0-9a-f]+) "([^"]+)"',result.stdout)}


def wait_window(title, previous=(), timeout=60):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        found=[wid for wid,name in windows().items() if title in name and wid not in previous]
        if len(found)==1:return found[0]
        time.sleep(.2)
    raise RuntimeError('Could not identify unique new window: '+title)


def arrange(wid,x,y,width=1280,height=720):
    lib=C.CDLL('libX11.so.6')
    lib.XOpenDisplay.argtypes=[C.c_char_p];lib.XOpenDisplay.restype=C.c_void_p
    display=lib.XOpenDisplay(None)
    if not display:raise RuntimeError('X11 unavailable')
    lib.XMoveResizeWindow.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_int,C.c_uint,C.c_uint]
    lib.XRaiseWindow.argtypes=[C.c_void_p,C.c_ulong]
    lib.XSync.argtypes=[C.c_void_p,C.c_int];lib.XCloseDisplay.argtypes=[C.c_void_p]
    try:
        lib.XMoveResizeWindow(display,wid,x,y,width,height)
        lib.XRaiseWindow(display,wid);lib.XSync(display,False)
    finally:lib.XCloseDisplay(display)


def screenshot(wid,path,display=':0'):
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','x11grab',
        '-draw_mouse','0','-window_id',str(wid),'-i',display,'-frames:v','1','-y',str(path)],
        check=True,timeout=20)
