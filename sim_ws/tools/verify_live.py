from pathlib import Path
import importlib.util,json,time,urllib.request
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parents[1];d=BASE/'native/auv_model_v14/stonefish_v14'
spec=importlib.util.spec_from_file_location('deployment_check',d/'tests/validate_deployment.py')
test=importlib.util.module_from_spec(spec);spec.loader.exec_module(test)
test.call('pause')
time.sleep(.4)
p=test.state();assert not p['error'] and p['native_rhs']
session=json.load(urllib.request.urlopen(test.URL+'/api/session'))
p=test.call('step',count=8)
assert abs(p['time']-session['time']-.16)<1e-12 and np.isfinite(p['state']).all()
saved=p['state'];new_session=json.load(urllib.request.urlopen(test.URL+'/api/session'))
test.call('reset');p=test.call('restore',**{k:v for k,v in new_session.items() if k!='schema'})
assert p['state']==saved and p['native_rhs']
assert json.load(urllib.request.urlopen(test.URL+'/api/session'))['history']==new_session['history']
time.sleep(.5)
a=np.loadtxt(d/'results/poses.txt',skiprows=1);b=np.loadtxt(d/'results/poses.txt.applied',skiprows=1)
error=float(np.max(np.abs(a-b)));assert len(a)==17 and error<1e-10
frame=d/'results/poses.txt.ppm';stamp=frame.stat().st_mtime_ns if frame.exists() else 0
(d/'results/poses.txt.ppm.request').touch()
deadline=time.monotonic()+10
while (not frame.exists() or frame.stat().st_mtime_ns==stamp) and time.monotonic()<deadline:time.sleep(.1)
assert frame.exists() and frame.stat().st_mtime_ns!=stamp
out=BASE/'verification/20261115';out.mkdir(parents=True,exist_ok=True)
Image.open(d/'results/poses.txt.ppm').save(out/'native_stonefish.png')
report={'passed':True,'native_rhs':True,'samples_advanced':8,'restored_exactly':True,'history_restored_exactly':True,'parts':len(a),'max_pose_error':error}
(out/'live_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
