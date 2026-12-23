#!/usr/bin/env python3
"""Real original-V14 ROS mixed-mode mission with live application-window capture.

No synthetic vehicle animation or substituted dynamics. Initial GUI preparation
waits for start_recording.flag so screenshots can be checked before the mission.
"""
import argparse,csv,gzip,hashlib,json,math,os,signal,subprocess,tarfile,time,urllib.request
from pathlib import Path
from x11_record_windows import windows,wait_window,arrange,screenshot
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output',type=Path,required=True);p.add_argument('--backend-port',type=int,default=8220);p.add_argument('--web-port',type=int,default=8845);p.add_argument('--ros-domain',type=int,default=222);p.add_argument('--duration',type=float,default=650)
a=p.parse_args();out=a.output.resolve();mission=json.loads((out/'mission.json').read_text())
if (out/'result.json').exists():raise RuntimeError('Choose a fresh output; refusing to replace a recorded result')
assert len(mission['waypoints'])==5 and [w['required_mode'] for w in mission['waypoints']]==['AUV','AUV','FOIL','FOIL','FOIL']
paths=[*sorted((ROOT/'ros_ws/src').rglob('*.py')),*sorted((ROOT/'sim_ws/tools').glob('*.py')),*sorted((ROOT/'sim_ws/src/v14_native_bridge').rglob('*.py')),ROOT/'sim_ws/src/v14_native_bridge/config/native_ros.yaml',ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml',ROOT/'sim_ws/native/auv_model_v14/stonefish_v14/matlab/v14_ros_command.m',ROOT/'ros_ws/src/ground_station_web/web/index.html',ROOT/'ros_ws/src/ground_station_web/web/app.js',ROOT/'ros_ws/src/ground_station_web/web/style.css',out/'mission.json']
manifest={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in paths};(out/'source_manifest.json').write_text(json.dumps(manifest,indent=2))
with tarfile.open(out/'source_snapshot.tar.gz','w:gz') as archive:
 for f in paths:archive.add(f,arcname=str(f.relative_to(ROOT)))
(out/'arguments.json').write_text(json.dumps(vars(a),default=str,indent=2))
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def request(path,payload=None,web=False):
 req=urllib.request.Request(f'http://127.0.0.1:{a.web_port if web else a.backend_port}'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 with opener.open(req,timeout=10) as response:return json.load(response)
def action(name,**kw):return request('/api/action',dict(action=name,**kw))
def wait_revision(revision):
 deadline=time.monotonic()+25
 while time.monotonic()<deadline:
  state=request('/api/state')
  if state['revision']>revision and not state['running']:return state
  time.sleep(.04)
 raise RuntimeError('Paused model update timeout')
def stop(process):
 if process and process.poll() is None:
  os.killpg(process.pid,signal.SIGINT)
  try:process.wait(timeout=15)
  except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGTERM);process.wait(timeout=10)
for port in (a.backend_port,a.web_port):
 try:
  opener.open(f'http://127.0.0.1:{port}/api/state',timeout=1)
 except OSError:pass
 else:raise RuntimeError(f'Port {port} occupied; existing session preserved')
env=dict(os.environ,ROS_DOMAIN_ID=str(a.ros_domain),ROS_LOCALHOST_ONLY='1',FOILCRAFT_ROOT=str(ROOT),PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',FOILCRAFT_ALLOCATION_TRACE=str(out/'allocation_trace.jsonl'))
logs={name:(out/name).open('w') for name in ('stack.log','firefox.log','recording.log')}
stack=browser=recorder=None;rows=[];events=[];outcome='not_evaluated';error=None;record_start=None;record_end=None;capture={};started=time.monotonic()
try:
 before=windows()
 stack=subprocess.Popen(['bash',str(ROOT/'sim_ws/tools/run_connected.sh'),'headless:=false',f'backend_port:={a.backend_port}',f'web_port:={a.web_port}'],cwd=ROOT,env=env,stdout=logs['stack.log'],stderr=subprocess.STDOUT,start_new_session=True)
 deadline=time.monotonic()+90
 while time.monotonic()<deadline:
  try:
   plant=request('/api/state');ros=request('/api/state',web=True)
   if 'state' in plant:break
  except (OSError,ValueError):pass
  time.sleep(.2)
 else:raise RuntimeError('ROS/model startup timeout')
 assert not plant['running'] and plant['time']<.05,'Fresh idle instance required'
 session=request('/api/session');assert max(abs(v) for v in session['parameters']['env']['current_n'])==0,'This mission requires zero current including S3'
 capacity=session['parameters']['flood']['capacity_m3'];revision=plant['revision'];action('initial',state=[0.,0.,1.,0.,0.,0.,0.,0.,0.,0.,0.,0.,capacity]);wait_revision(revision)
 (out/'initial_session.json').write_text(json.dumps(request('/api/session')))
 viewer=wait_window('AUV V14',before);arrange(viewer,0,35)
 profile=out/'firefox_profile';profile.mkdir(exist_ok=True)
 (profile/'user.js').write_text('user_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("browser.startup.homepage_override.mstone", "ignore");\nuser_pref("datareporting.policy.dataSubmissionEnabled", false);\nuser_pref("network.proxy.type", 0);\nuser_pref("layout.css.devPixelsPerPx", "0.8");\n')
 before_browser=windows()
 browser=subprocess.Popen(['/snap/bin/firefox','--no-remote','--profile',str(profile),'--new-window',f'http://127.0.0.1:{a.web_port}'],env=env,stdout=logs['firefox.log'],stderr=subprocess.STDOUT,start_new_session=True)
 web=wait_window('FOILCRAFT',before_browser,timeout=90);arrange(web,0,805)
 time.sleep(3)
 screenshot(viewer,out/'stonefish_before.png');screenshot(web,out/'console_before.png')
 capture={'stonefish_window':viewer,'console_window':web,'display':os.environ.get('DISPLAY',':0'),'method':'ffmpeg x11grab of these two application window IDs only','arranged_geometry':'1280x720 each; side-by-side encoded video','plant_current_n_mps':session['parameters']['env']['current_n'],'stack_pid':stack.pid,'browser_pid':browser.pid}
 (out/'gui_ready.json').write_text(json.dumps(capture,indent=2));print('GUI_READY',json.dumps(capture),flush=True)
 deadline=time.monotonic()+600
 while not (out/'start_recording.flag').exists():
  if time.monotonic()>deadline:raise RuntimeError('GUI review deadline exceeded')
  time.sleep(.2)
 command=['ffmpeg','-hide_banner','-loglevel','warning','-thread_queue_size','512','-f','x11grab','-draw_mouse','0','-framerate','15','-window_id',str(viewer),'-i',capture['display'],'-thread_queue_size','512','-f','x11grab','-draw_mouse','0','-framerate','15','-window_id',str(web),'-i',capture['display'],'-filter_complex','[0:v]scale=1280:720,setsar=1[l];[1:v]scale=1280:720,setsar=1[r];[l][r]hstack=inputs=2[v]','-map','[v]','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart','-metadata','title=Live Stonefish and FOILCRAFT five waypoint test','-y',str(out/'stonefish_five_waypoints.mp4')]
 record_start=time.time();recorder=subprocess.Popen(command,env=env,stdin=subprocess.PIPE,stdout=logs['recording.log'],stderr=subprocess.STDOUT,start_new_session=True,text=True);time.sleep(2)
 if recorder.poll() is not None:raise RuntimeError('Window recording failed before mission start')
 capture.update(recording_start_unix_s=record_start,ffmpeg_command=command)
 (out/'recording_metadata.json').write_text(json.dumps(capture,indent=2))
 action('owner',owner='ros');action('run');time.sleep(1.2)
 ack=request('/api/mission',mission,web=True);(out/'publication.json').write_text(json.dumps(ack,indent=2))
 deadline=time.monotonic()+20
 while time.monotonic()<deadline:
  r=request('/api/state',web=True);ack=r.get('ack') or {}
  if ack.get('mission_id')==mission['mission_id']:
   (out/'registration_ack.json').write_text(json.dumps(ack,ensure_ascii=False,indent=2))
   if not ack.get('accepted'):raise RuntimeError('Mission rejected: '+str(ack))
   break
  time.sleep(.1)
 else:raise RuntimeError('Mission acknowledgement timeout')
 run_start=time.monotonic();previous=None;last_print=-10;finished_since=None
 with (out/'telemetry.jsonl').open('w') as stream:
  while time.monotonic()-run_start<a.duration*5:
   plant=request('/api/state');ros=request('/api/state',web=True);t=plant['time'];row={k:plant.get(k) for k in ('time','state','command','error','bridge','viewer_active','step_wall')};row['wall_unix_s']=time.time();row['video_elapsed_s']=row['wall_unix_s']-record_start;row['ros']={k:ros.get(k) for k in ('quality','position','mode','mission','feedback','guidance','foil_depth','control_status','safety_event')};rows.append(row);stream.write(json.dumps(row)+'\n');stream.flush()
   mode=(ros.get('mode') or {}).get('state');task=ros.get('mission') or {};key=(mode,task.get('phase'),task.get('current_index'))
   if key!=previous:
    event={'time_s':t,'video_elapsed_s':row['video_elapsed_s'],'mode':mode,'phase':task.get('phase'),'waypoint_index':task.get('current_index'),'detail':task.get('detail')};events.append(event);print('EVENT',json.dumps(event,ensure_ascii=False),flush=True);previous=key
   if t-last_print>=10:print(json.dumps({'time_s':round(t,2),'mode':mode,'waypoint':task.get('current_index'),'z':round(plant['state'][2],3),'u':round(plant['state'][6],2),'status':ros.get('control_status')},ensure_ascii=False),flush=True);last_print=t
   if recorder.poll() is not None:raise RuntimeError('Recording stopped during mission')
   if not plant.get('viewer_active'):raise RuntimeError('Stonefish viewer exited during recording')
   if plant.get('error'):outcome='model_error';error=plant['error'];break
   if mode=='S6' or task.get('phase')=='T7':outcome='ros_emergency';break
   if max(abs(v) for v in plant['state'][3:5])>math.radians(25) or not -2.5<plant['state'][2]<8:outcome='attitude_depth_guard';break
   if mode=='S5' and plant['state'][2]>2:outcome='reentry_depth_guard';break
   if task.get('phase')=='T6' and task.get('current_index')==5 and mode=='S2':
    if finished_since is None:finished_since=t
    if t-finished_since>=5:outcome='mission_finished';break
   if t>=a.duration:outcome='duration_reached';break
   time.sleep(.2)
  else:outcome='wall_timeout'
 action('pause');time.sleep(.2);screenshot(viewer,out/'stonefish_after.png');screenshot(web,out/'console_after.png');record_end=time.time();recorder.stdin.write('q\n');recorder.stdin.flush();recorder.wait(timeout=30)
 if recorder.returncode:raise RuntimeError('Video encoder exited with error')
 capture.update(recording_end_unix_s=record_end,wall_duration_s=record_end-record_start);(out/'recording_metadata.json').write_text(json.dumps(capture,indent=2))
 (out/'final_session.json').write_text(json.dumps(request('/api/session')))
 plant=request('/api/state');history=[];cursor=0
 while cursor<plant['history_count']:
  part=request(f'/api/ui/history?from={cursor}&epoch={plant["history_epoch"]}')['rows']
  if not part:break
  history.extend(part);cursor+=len(part)
 with gzip.open(out/'history.json.gz','wt') as stream:json.dump(history,stream)
 with (out/'trajectory.csv').open('w',newline='') as stream:
  writer=csv.writer(stream);writer.writerow(['time_s','north_m','east_m','down_m','roll_rad','pitch_rad','yaw_rad','u_mps','v_mps','w_mps','p_rad_s','q_rad_s','r_rad_s','water_m3','air_equivalent_m3'])
  for r in history:writer.writerow([r['time'],*r['state']])
except BaseException as exc:
 error=repr(exc)
 if outcome=='not_evaluated':outcome='harness_error'
 print('ERROR',error,flush=True)
 try:action('pause')
 except Exception:pass
finally:
 if recorder and recorder.poll() is None:
  try:recorder.stdin.write('q\n');recorder.stdin.flush();recorder.wait(timeout=15)
  except Exception:stop(recorder)
 stop(browser);stop(stack)
 for log in logs.values():log.close()
 (out/'events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2));(out/'result.json').write_text(json.dumps({'outcome':outcome,'error':error,'wall_duration_s':time.monotonic()-started,'samples':len(rows),'events':events,'last':rows[-1] if rows else None,'current_schedule':'All phases zero current; no impulses','video':'stonefish_five_waypoints.mp4','recording_start_unix_s':record_start,'recording_end_unix_s':record_end},ensure_ascii=False,indent=2));print('RESULT',outcome,error,flush=True)
