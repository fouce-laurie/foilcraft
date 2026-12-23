#!/usr/bin/env python3
from pathlib import Path
import shutil
BASE=Path(__file__).resolve().parents[1];d=BASE/'native/auv_model_v14/stonefish_v14'
p=d/'server.py';s=p.read_text()
if 'self.bridge=None' not in s:
 s=s.replace('self.focus_revision=0;self.prop_pair_mount=None','self.focus_revision=0;self.prop_pair_mount=None;self.bridge=None')
 s=s.replace("packet=self.rpc(rpc_action,**request);batch_wall=", """if action=='step' and self.bridge is not None and 'state' in self.latest:
                    control=self.bridge.command_request(self.latest,self.parameters)
                    if control is not None:rpc_action='advance';request.update(control)
                packet=self.rpc(rpc_action,**request)
                if rpc_action=='advance':packet['action']='step'
                batch_wall=""")
 s=s.replace("        action=body.get('action')", """        action=body.get('action')
        if action=='owner':
            if self.bridge is None:raise ValueError('ROS桥未启用，当前仅手动调试')
            self.bridge.bank.set_owner(body.get('owner'));return {'notice':'控制来源已切换'}
        if action=='advance':raise ValueError('advance仅用于内部ROS适配器')
        if self.bridge is not None:
            bank=self.bridge.bank
            if bank.emergency and action in ('command','parameters','load_session','restore','prop_pair_lower_on','prop_pair_lower_off'):
                raise ValueError('应急停止已锁存，请先通过ROS安全链复位')
            if bank.owner=='ros' and action in ('command','parameters','load_session','restore','prop_pair_lower_on','prop_pair_lower_off','disturbance_on','slosh_on','slosh_preview','slosh_kick','slosh_return'):
                raise ValueError('请先切换到手动调试；ROS控制时不接受手动执行器输入')""")
 s=s.replace('            return result\n    def session', """            result['bridge']=self.bridge.status() if self.bridge is not None else {'owner':'manual','ros_enabled':False}
            result['capabilities']={'slosh':bool(result.get('slosh',{}).get('enabled',False)),'original_model':True}
            return result
    def session""")
 s=s.replace('    def close(self):\n        self.closed=True;',"""    def close(self):
        if self.closed:return
        if self.bridge is not None:
            from v14_native_bridge.runtime import detach
            detach(self.bridge);self.bridge=None
        self.closed=True;""")
 s=s.replace('    def stop(*_):raise KeyboardInterrupt',"""    if os.environ.get('V14_ROS_BRIDGE')=='1':
        from v14_native_bridge.runtime import attach
        model.bridge=attach(model)
    def stop(*_):raise KeyboardInterrupt""")
 # Default data endpoint is the existing ROS ground station, not another web UI.
 s=s.replace("if self.path in ('/','/index.html'):return self.send((ROOT/'web/index.html').read_bytes(),'text/html; charset=utf-8')", "if self.path in ('/','/index.html'):return self.send({'application':'V14 simulation backend','ground_station':'http://127.0.0.1:8765'})")
 p.write_text(s)
p=d/'matlab/v14_worker.m';s=p.read_text()
if "case {'step','advance'}" not in s:
 s=s.replace("case 'step'", "case {'step','advance'}",1)
 needle="    validateattributes(count,{'numeric'},{'scalar','integer','>=',1,'<=',8});"
 s=s.replace(needle,needle+"\n    if strcmp(action,'advance'),[command,P]=v14_ros_command(command,request.command,P,dt*count);action='step';end")
 p.write_text(s)
shutil.copy2(BASE/'tools/v14_ros_command.m',d/'matlab/v14_ros_command.m')
# Remove native actuation HUD completely; keep only camera, screenshot and FPS.
p=d/'cpp/viewer.cpp';s=p.read_text()
if 'V14HUD hud_' in s:
 s=s.replace('#include "hud.hpp"','#include <thread>')
 s=s.replace(' V14HUD hud_;','')
 s=s.replace(',hud_(std::filesystem::path(poses).parent_path().string())','')
 a=s.index(' void KeyDown(SDL_Event* event) override {');b=s.index(' void DoHUD() override {',a)
 s=s[:a]+''' void KeyDown(SDL_Event* event) override {
  // Only camera movement and window close; no local pause/step/actuator controls.
  const auto k=event->key.keysym.sym;
  if(k==SDLK_ESCAPE||k==SDLK_w||k==SDLK_a||k==SDLK_s||k==SDLK_d||k==SDLK_q||k==SDLK_z)
   sf::GraphicalSimulationApp::KeyDown(event);
 }
'''+s[b:]
 s=s.replace('  hud_.draw(getGUI(),getWindowWidth(),getWindowHeight());','')
 s=s.replace('if(!hud_.handle_event(event)){','{')
 s=s.replace('  consume_total_+=hud_.consume_ms;paint_total_+=hud_.paint_ms;chart_total_+=hud_.chart_ms;++metrics_count_;','  ++metrics_count_;')
 s=s.replace('hud_.plotted_points()','0').replace('hud_.history_size()','0').replace('hud_.history_hash()','0')
 p.write_text(s)
print('Linked original model coordinator hooks; removed native actuation HUD.')

p=d/'server.py';s=p.read_text()
s=s.replace("'pid':os.getpid()}", "'pid':os.getpid(),'ros_enabled':self.server.model.bridge is not None,'web_port':int(os.environ.get('V14_WEB_PORT','8765')),'ros_domain_id':os.environ.get('ROS_DOMAIN_ID','0')}")
p.write_text(s)

p=d/'server.py';s=p.read_text();s=s.replace("'web_port':int(os.environ.get('V14_WEB_PORT','8765'))}","'web_port':int(os.environ.get('V14_WEB_PORT','8765')),'ros_domain_id':os.environ.get('ROS_DOMAIN_ID','0')}");p.write_text(s)

p=d/'matlab/v14_worker.m';s=p.read_text()
s=s.replace("if strcmp(action,'advance'),[command,P]=", "if strcmp(action,'advance'),dt=.02;[command,P]=")
p.write_text(s)

# ROS closed-loop observations must not be delayed by the display batch.
p=d/'server.py';s=p.read_text()
s=s.replace("count=min(8,max(1,int(.16/dt)))", "count=1 if self.bridge is not None else min(8,max(1,int(.16/dt)))")
s=s.replace("if action not in ('step','command','initial','reset','restore','parameters'):","if action not in ('step','command','initial','reset','restore','parameters','velocity_impulse'):")
p.write_text(s)
p=d/'matlab/v14_worker.m';s=p.read_text()
if "case 'velocity_impulse'" not in s:
 s=s.replace("   case 'command'", """   case 'velocity_impulse'
    delta=request.delta(:);validateattributes(delta,{'numeric'},{'real','finite','numel',6});
    state(7:12)=state(7:12)+delta;
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
   case 'command'""",1)
p.write_text(s)

# Display files belong to the model IPC directory. Separate HTTP/DDS instances
# must not race over one poses.tmp or show another instance's renderer frame.
p=d/'server.py';s=p.read_text()
for name in ('poses.tmp','poses.txt','camera.tmp','poses.txt.camera'):
 s=s.replace("ROOT/'results/"+name+"'", "self.ipc/'"+name+"'")
s=s.replace("ROOT/'results/poses.txt.ppm'", "self.server.model.ipc/'poses.txt.ppm'")
p.write_text(s)

# Paired-pod position is an authorized actuator in the same ROS advance.
# Preserve state, time, controller ownership and trajectory history on a move.
p=d/'server.py';s=p.read_text()
needle="                    if control is not None:rpc_action='advance';request.update(control)"
replacement="""                    if control is not None:
                        lowered=control.pop('prop_pair_lowered',None)
                        if lowered is not None and bool(lowered)!=bool(self.prop_pair_mount and self.prop_pair_mount['enabled']):
                            parameters,mount_update=set_lowered(self.parameters,self.prop_pair_mount,bool(lowered))
                            request['prop_pair_offset_b']=parameters['geom']['prop']['offset_rear_tip_b']
                        rpc_action='advance';request.update(control)"""
if needle in s:s=s.replace(needle,replacement)
p.write_text(s)
p=d/'matlab/v14_worker.m';s=p.read_text()
needle="    if strcmp(action,'advance'),dt=.02;[command,P]="
replacement="""    if strcmp(action,'advance') && isfield(request,'prop_pair_offset_b')
     validateattributes(request.prop_pair_offset_b,{'numeric'},{'real','finite','numel',3});
     P.geom.prop.offset_rear_tip_b=request.prop_pair_offset_b(:);
    end
    if strcmp(action,'advance'),dt=.02;[command,P]="""
if "isfield(request,'prop_pair_offset_b')" not in s:s=s.replace(needle,replacement)
needle="  if any(strcmp(action,{'ready','environment','parameters','snapshot','restore','slosh_on','slosh_off','slosh_preview'}))"
s=s.replace(needle,needle+" || (exist('request','var') && isfield(request,'prop_pair_offset_b'))") if needle+" ||" not in s else s
p.write_text(s)

# The automatic paired-pod actuator has fixed 18 cm travel; motor separation
# remains an independent geometry parameter.
p=d/'prop_pair.py';s=p.read_text()
old="""    relative = np.asarray(parameters['fixed_prop']['offset_from_folding_b'], dtype=float)
    distance = -float(relative[2])
    if enabled and (distance <= 0 or np.any(np.abs(relative[:2]) > 1e-12)):
        raise ValueError('整体下移要求上推进器位于下推进器正上方')
    shift = [0., 0., distance if enabled else 0.]"""
s=s.replace(old,"    shift = [0., 0., .18 if enabled else 0.]")
p.write_text(s)
