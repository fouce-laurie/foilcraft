#!/usr/bin/env python3
"""Exercise the supplied Octave worker and CAD pose exporter, without ROS."""
from pathlib import Path
import importlib.util, json, os, sys, time
BASE=Path(__file__).resolve().parents[1]
d=BASE/'native/auv_model_v14/stonefish_v14'
sys.path.insert(0,str(d))
import server
model=server.Model(viewer=False)
try:
    deadline=time.monotonic()+60
    while (model.meta is None or 'time' not in model.latest) and not model.error and time.monotonic()<deadline: time.sleep(.05)
    assert model.parameters is not None and not model.error, model.error
    assert model.parameters['buoy']['lookup_enable']
    assert len(model.meta['parts'])==17
    before=model.latest['time'];history_before=len(model.history)
    model.submit({'action':'step','count':8})
    deadline=time.monotonic()+60
    while model.latest['time']==before and not model.error and time.monotonic()<deadline: time.sleep(.05)
    assert not model.error,model.error
    assert abs(model.latest['time']-before-.16)<1e-12
    assert len(model.history)-history_before==8
    for row in model.history: assert len(row['state'])==14
    result={'passed':True,'time':model.latest['time'],'samples':len(model.history)-history_before,'parts':len(model.meta['parts']),'buoyancy_lookup_enabled':True,'diagnostic_fields':list(model.latest['diagnostics'])}
    (d/'results/runtime_validation.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='diagnostic_fields'}))
finally:
    model.close()
