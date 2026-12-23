"""Separate ROS sample observations from expensive display force tables."""
from pathlib import Path
import shutil

BASE = Path(__file__).resolve().parents[1]
DEPLOY = BASE / 'native/auv_model_v14/stonefish_v14'
shutil.copy2(BASE / 'tools/v14_realtime_diagnostics.m', DEPLOY / 'matlab/v14_realtime_diagnostics.m')
shutil.copy2(BASE / 'tools/realtime_metrics.py', DEPLOY / 'realtime_metrics.py')
shutil.copy2(BASE / 'tools/worker_affinity.py', DEPLOY / 'worker_affinity.py')
p = DEPLOY / 'matlab/v14_partial_native_batch.m'
s = p.read_text()
s = s.replace('=v14_partial_native_batch(state,command,dt,P,time,count)',
              '=v14_partial_native_batch(state,command,dt,P,time,count,full_diagnostics)', 1)
if 'if nargin<7' not in s:
    s = s.replace('% One parameter boundary', 'if nargin<7,full_diagnostics=true;end\n% One parameter boundary', 1)
if 'd=v14_realtime_diagnostics(' not in s:
    s = s.replace('[~,d]=v14_rhs_diagnostics(state,command,Q,time,snapshot);',
                  "if full_diagnostics\n [~,d]=v14_rhs_diagnostics(state,command,Q,time,snapshot);\nelse\n d=v14_realtime_diagnostics(state,command,Q,time,snapshot,traces(:,end));\nend")
p.write_text(s)
p = DEPLOY / 'matlab/v14_worker.m'
s = p.read_text()
if 'last_dashboard_time=-inf' not in s:
    s = s.replace("reply('ready',0,'');", "last_dashboard_time=-inf;cached_dashboard=struct();\nreply('ready',0,'');", 1)
    s = s.replace("request=jsondecode(line);id=request.id;action=request.action;samples={};",
                  "request=jsondecode(line);id=request.id;action=request.action;samples={};\n  full_diagnostics=~strcmp(action,'advance') || time<last_dashboard_time || time-last_dashboard_time>=.2;")
    s = s.replace('v14_partial_native_batch(state,command,dt,P,time,count);',
                  'v14_partial_native_batch(state,command,dt,P,time,count,full_diagnostics);')
    s = s.replace('  packet.dashboard=v14_dashboard(state,command,P,d,time);',
                  "  if ~isfield(d,'compact_observation')\n   cached_dashboard=v14_dashboard(state,command,P,d,time);last_dashboard_time=time;\n  end\n  packet.dashboard=cached_dashboard;packet.dashboard_time_s=last_dashboard_time;")
s = s.replace('time-last_dashboard_time>=.2', 'time-last_dashboard_time>=.5')
s = s.replace('  packet.dashboard=cached_dashboard;packet.dashboard_time_s=last_dashboard_time;',
              "  if ~isfield(d,'compact_observation'),packet.dashboard=cached_dashboard;end\n  packet.dashboard_time_s=last_dashboard_time;")
p.write_text(s)
p = DEPLOY / 'server.py'
s = p.read_text()
if 'from realtime_metrics import RealtimeWindow' not in s:
    s = s.replace('from pacing import ContinuousPacer', 'from pacing import ContinuousPacer\nfrom realtime_metrics import RealtimeWindow')
    s = s.replace('self.pacer=ContinuousPacer();', 'self.realtime_window=RealtimeWindow();self.compute_wall=0.;self.pacer=ContinuousPacer();')
    s = s.replace('started=time.monotonic();pace_generation=None', "started=time.monotonic();before_time=float(self.latest.get('time',0.));pace_generation=None")
    s = s.replace('self.pacer.advance(packet[\'dt\']*sample_count,time.monotonic(),pace_generation)',
                  "self.pacer.advance(packet['dt']*sample_count,time.monotonic(),pace_generation)\n                        self.realtime_window.record(started,before_time,time.monotonic(),packet['time'])\n                    self.compute_wall=elapsed/sample_count")
    s = s.replace('self.pacer.reset();self.pace_wake.set()', 'self.pacer.reset();self.realtime_window.reset();self.pace_wake.set()')
    s = s.replace('step_wall=self.step_wall,history_count=', 'step_wall=self.step_wall,step_compute_s=self.compute_wall,real_time_factor=self.realtime_window.factor() if self.running else None,history_count=')
if "if 'dashboard' not in packet" not in s:
    s = s.replace("            packet['prop_pair_mount']=self.prop_pair_mount", "            if 'dashboard' not in packet and 'dashboard' in self.latest:packet['dashboard']=self.latest['dashboard']\n            packet['prop_pair_mount']=self.prop_pair_mount")
if 'from worker_affinity import' not in s:
    s = s.replace('from realtime_metrics import RealtimeWindow', 'from realtime_metrics import RealtimeWindow\nfrom worker_affinity import performance_cpus,worker_command')
    s = s.replace('self.compute_wall=0.;self.pacer=', 'self.compute_wall=0.;self.worker_cpus=performance_cpus();self.pacer=')
    s = s.replace("subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f\"addpath('{ROOT}/matlab');v14_worker()\"],", "subprocess.Popen(worker_command([str(ROOT/'octave.sh'),'--eval',f\"addpath('{ROOT}/matlab');v14_worker()\"],self.worker_cpus),")
    s = s.replace('step_compute_s=self.compute_wall,real_time_factor=', 'step_compute_s=self.compute_wall,worker_cpu_set=self.worker_cpus,real_time_factor=')
s = s.replace('except subprocess.TimeoutExpired:p.kill()',
              'except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)') if 'p.kill();p.wait(timeout=5)' not in s else s
if 'signal.signal(signal.SIGINT,signal.SIG_IGN)' not in s:
    s = s.replace('    finally:server.server_close();model.close()',
        "    finally:\n        # Finish cleanup when ROS launch repeats its shutdown signal.\n        signal.signal(signal.SIGINT,signal.SIG_IGN)\n        signal.signal(signal.SIGTERM,signal.SIG_IGN)\n        server.server_close();model.close()")
p.write_text(s)
print('Installed current-sample ROS observations and timestamped 2 Hz display tables')
