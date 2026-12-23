#!/usr/bin/env python3
"""Connect the host deployment's existing transport to the V15 worker."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
server = root / 'native/auv_model_v14/stonefish_v14/server.py'
text = server.read_text()
if 'FOIL_V15_WORKER' not in text:
    anchor = '''            self.process=subprocess.Popen(worker_command([str(ROOT/'octave.sh'),'--eval',f"addpath('{ROOT}/matlab');v14_worker()"],'''
    if anchor not in text:
        raise SystemExit('Cannot locate the deployed worker startup')
    text = text.replace(anchor, '''            worker = f"addpath('{ROOT}/matlab');v14_worker()"
            if env.get('FOIL_MODEL_VERSION') == '15':
                worker = f"addpath(getenv('FOIL_V15_WORKER'));v15_worker('{ROOT}')"
            self.process=subprocess.Popen(worker_command([str(ROOT/'octave.sh'),'--eval',worker],''', 1)
    text = text.replace("'application':'auv_v14_native','deployment'", "'application':'auv_v14_native','model_version':int(os.environ.get('FOIL_MODEL_VERSION','14')),'deployment'", 1)
    text = text.replace("session=dict(schema='auv-v14-stonefish-1',", "session=dict(schema=f\"auv-v{os.environ.get('FOIL_MODEL_VERSION','14')}-stonefish-1\",", 1)
    text = text.replace("'action','time','dt','state','initial','command','dashboard'", "'model_version','action','time','dt','state','initial','command','dashboard'")
    text = text.replace("if wave.get('enabled'):session['disturbance']={k:wave[k] for k in ('enabled','amplitude_N','period_s','origin_s')}", "if wave.get('enabled') and 'origin_s' in wave:session['disturbance']={k:wave[k] for k in ('enabled','amplitude_N','period_s','origin_s')}")
    cut = "extra=['slosh_x_m','slosh_vx_m_s'] if len("
    # Both download paths use the same state dimension, including V15.
    text = text.replace(cut+"self.latest['state'])==16 else []",
                        "extra=extra_state_columns(len(self.latest['state']))")
    text = text.replace(cut+"self.server.model.latest['state'])==16 else []",
                        "extra=extra_state_columns(len(self.server.model.latest['state']))")
    text = text.replace('class Model:', '''def extra_state_columns(size):
    slosh = ['slosh_x_m', 'slosh_vx_m_s']
    flow = ['front_pump_state_m3_s', 'rear_pump_state_m3_s']
    air = ['front_pump_air', 'rear_pump_air', 'front_pump_priming', 'rear_pump_priming']
    return {16: slosh, 18: slosh + flow, 22: slosh + flow + air}.get(size, [])

class Model:''', 1)
version = "os.environ.get('FOIL_MODEL_VERSION','14')"
text = text.replace("'正在加载 V14 原始模型…'", f"f\"正在加载 V{{{version}}} 原始模型…\"")
text = text.replace("'AUV V14 GUI:'", f"f\"AUV V{{{version}}} GUI:\"")
if text != server.read_text():
    server.write_text(text)
