from pathlib import Path
import importlib.util,time
from PIL import Image
BASE=Path(__file__).resolve().parents[1];d=BASE/'native/auv_model_v14/stonefish_v14'
spec=importlib.util.spec_from_file_location('live_check',d/'tests/validate_deployment.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
t.call('pause');time.sleep(.3)
t.call('command',command={'pump_front':0,'pump_rear':0},dt=.02)
x=[0.]*12;x[2]=1.
t.call('initial',state=x)
time.sleep(1)
frame=d/'results/poses.txt.ppm';stamp=frame.stat().st_mtime_ns if frame.exists() else 0
(d/'results/poses.txt.ppm.request').touch()
deadline=time.monotonic()+10
while time.monotonic()<deadline:
 if frame.exists() and frame.stat().st_mtime_ns!=stamp:break
 time.sleep(.1)
assert frame.stat().st_mtime_ns!=stamp
Image.open(frame).save(BASE/'verification/20261115/native_stonefish.png')
print('Captured current original V14 window at depth 1 m, paused.')
