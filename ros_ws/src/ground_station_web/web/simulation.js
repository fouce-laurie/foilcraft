/* Original-model transport and views only; no dynamics in the browser. */
(()=>{
const el=id=>document.getElementById(id);let packet=null,initialized=false,busy=false,epoch=-1,cursor=0,history=[];
const fields=[
 ['fold_front_deg','前折叠角（°）',0,50,.1],['fold_rear_deg','后折叠角（°）',0,50,.1],
 ['folding_prop_rpm','下尾推转速（rpm）',-6000,6800,1],['fixed_prop_rpm','上尾推转速（rpm）',-6000,6800,1],
 ['rudder_deg','尾舵角（°）',-25,25,.1],['glide_rudder_deg','小尾舵角（°）',-25,25,.1],
 ['piston_front_m','前活塞行程（m）',0,.2,.001],['piston_rear_m','后活塞行程（m）',0,.2,.001],
 ['main_flap_deg.0','左前襟翼角（°）',-20,20,.1],['main_flap_deg.1','右前襟翼角（°）',-20,20,.1],
 ['main_flap_deg.2','左后襟翼角（°）',-20,20,.1],['main_flap_deg.3','右后襟翼角（°）',-20,20,.1],
 ['side_wing_rotation_deg.0','左侧翼整翼转角（°）',-15,15,.1],['side_wing_rotation_deg.1','右侧翼整翼转角（°）',-15,15,.1],
 ['pump_front','前泵流量比例',0,1,.01],['pump_rear','后泵流量比例',0,1,.01],
 ['pump_front_enable','前泵启用',0,1,1],['pump_rear_enable','后泵启用',0,1,1]];
const initialNames=['北向 N（m）','东向 E（m）','深度 Down（m）','横滚（°）','俯仰（°）','航向（°）','纵向 u（m/s）','横向 v（m/s）','垂向 w（m/s）','横滚 p（rad/s）','俯仰 q（rad/s）','偏航 r（rad/s）','舱水量（L）'];
const environmentLabels=['海流北 N（m/s）','海流东 E（m/s）','海流下 D（m/s）','X 纵向力（N）','Y 横向力（N）','Z 垂向力（N）','K 横滚矩（N·m）','M 俯仰矩（N·m）','N 偏航矩（N·m）'];
environmentLabels.forEach((name,i)=>{const label=document.createElement('label');label.textContent=name;const input=document.createElement('input');input.type='number';input.id='env-'+i;input.step=i<3?'.01':'1';input.min=i<3?'-3':i<6?'-500':'-100';input.max=i<3?'3':i<6?'500':'100';input.value='0';label.append(input);el('environment-inputs').append(label);});
function applyEnvironment(){const values=environmentLabels.map((_,i)=>Number(el('env-'+i).value));return action({action:'environment',current_n_mps:values.slice(0,3),wrench_b:values.slice(3)});}
el('environment-form').addEventListener('submit',event=>{event.preventDefault();applyEnvironment();});
el('environment-clear').addEventListener('click',()=>{environmentLabels.forEach((_,i)=>el('env-'+i).value='0');applyEnvironment();});
// Use one in-flight write and coalesce pointer moves. A held stick renews its lease.
const pad=el('force-pad'), plane=el('force-plane'), limit=el('force-limit');
const planes={
  xy:{labels:['前 +X','后 −X','左','右'],force:(x,y)=>[-y,x,0]},
  xz:{labels:['上 −Z','下 +Z','后','前'],force:(x,y)=>[x,0,y]},
  yz:{labels:['上 −Z','下 +Z','左','右'],force:(x,y)=>[0,x,y]}
};
let session=null,pointer=null,sending=false,lastSend=0,revision=0,sentRevision=0;
let offset=[0,0], keys=new Set();
const buttons=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'];
function setForceStatus(text){el('force-status').textContent=text;}
function stickMoved(x,y){
  const radius=(pad.clientWidth-34)/2,length=Math.max(1,Math.hypot(x,y));
  offset=[x/length,y/length];revision++;
  pad.style.setProperty('--dx',offset[0]*radius+'px');pad.style.setProperty('--dy',offset[1]*radius+'px');
  const force=planes[plane.value].force(...offset).map(v=>Math.round(v*Number(limit.value)));
  if(session)session.force=force;
  ['x','y','z'].forEach((axis,i)=>{
    const base=session?.baseline.wrench_b[i]||0;
    const applied=Math.round(Math.max(-500,Math.min(500,base+force[i]))-base);
    el('force-'+axis).textContent=applied+' N';
  });
}
function beginStick(){
  if(session)return false;
  const env=packet?.environment;
  if(!env||!Array.isArray(env.wrench_b)||!Array.isArray(env.current_n_mps)){
    setForceStatus('等待环境反馈');return false;
  }
  session={id:globalThis.crypto?.randomUUID?.()||Date.now().toString(36)+Math.random().toString(36).slice(2),baseline:env,force:[0,0,0],ending:false};
  plane.disabled=true;limit.disabled=true;setForceStatus('施力中');
  return true;
}
function stickPayload(s,release){
  const wrench=s.baseline.wrench_b.slice();
  if(!release)s.force.forEach((v,i)=>wrench[i]=Math.max(-500,Math.min(500,wrench[i]+v)));
  return {action:'environment',current_n_mps:s.baseline.current_n_mps,wrench_b:wrench,
    stick_id:s.id,stick_force:s.force,stick_release:release};
}
async function sendStick(){
  if(!session||sending)return;
  const s=session,release=s.ending,stamp=performance.now();
  if(!release && stamp-lastSend<(sentRevision===revision?500:90))return;
  sending=true;lastSend=stamp;sentRevision=revision;
  try{
    const response=await fetch('/api/simulation/action',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(stickPayload(s,release)),keepalive:true});
    if(!response.ok)throw Error((await response.json()).error||'扰动力提交失败');
    if(release){
      session=null;plane.disabled=false;limit.disabled=false;setForceStatus('已回中');
    }
  }catch(e){
    setForceStatus(e.message);
    if(!release){s.ending=true;keys.clear();pointer=null;stickMoved(0,0);}
  }finally{
    sending=false;
    if(!release&&s.ending)sendStick();
  }
}
function releaseStick(){
  if(!session||session.ending)return;
  pointer=null;keys.clear();session.ending=true;stickMoved(0,0);setForceStatus('正在撤力');sendStick();
}
function dragStick(e){
  const rect=pad.getBoundingClientRect(),r=(pad.clientWidth-34)/2;
  stickMoved((e.clientX-rect.left-rect.width/2)/r,(e.clientY-rect.top-rect.height/2)/r);
  sendStick();
}
pad.addEventListener('pointerdown',e=>{
  if(e.button!==0||!beginStick())return;
  pad.focus();pad.setPointerCapture(e.pointerId);pointer=e.pointerId;dragStick(e);
});
pad.addEventListener('pointermove',e=>{if(pointer===e.pointerId)dragStick(e);});
for(const type of ['pointerup','pointercancel','lostpointercapture'])
  pad.addEventListener(type,e=>{if(pointer===e.pointerId)releaseStick();});
function keyMove(){
  stickMoved(Number(keys.has('ArrowRight'))-Number(keys.has('ArrowLeft')),
    Number(keys.has('ArrowDown'))-Number(keys.has('ArrowUp')));sendStick();
}
pad.addEventListener('keydown',e=>{
  if(!buttons.includes(e.key))return;
  e.preventDefault();
  if(pointer!==null||session?.ending||(!session&&!beginStick()))return;
  keys.add(e.key);keyMove();
});
pad.addEventListener('keyup',e=>{
  if(!keys.delete(e.key))return;
  if(keys.size)keyMove();else releaseStick();
});
pad.addEventListener('blur',releaseStick);
window.addEventListener('blur',releaseStick);
document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseStick();});
window.addEventListener('pagehide',()=>{
  releaseStick();
  if(session)navigator.sendBeacon('/api/simulation/action',new Blob([JSON.stringify(stickPayload(session,true))],{type:'application/json'}));
});
plane.addEventListener('change',()=>{
  ['top','bottom','left','right'].forEach((side,i)=>pad.querySelector('.pad-'+side).textContent=planes[plane.value].labels[i]);
});
limit.addEventListener('input',()=>el('force-limit-text').value=limit.value+' N');
setInterval(()=>{if(session){if(!el('page-simulation').classList.contains('active'))releaseStick();sendStick();}},100);

const id=key=>'sim-c-'+key.replace('.','-');
for(const [key,label,min,max,step] of fields){const node=document.createElement('label');node.textContent=label;const input=document.createElement('input');input.id=id(key);input.type=key.endsWith('_enable')?'checkbox':'number';input.min=min;input.max=max;input.step=step;node.append(input);el('sim-controls').append(node);}
initialNames.forEach((name,i)=>{const label=document.createElement('label');label.textContent=name;const input=document.createElement('input');input.id='sim-i-'+i;input.type='number';input.step=i<3?'.1':'.001';label.append(input);el('sim-initial').append(label);});
function number(x,n=2){return Number.isFinite(Number(x))?Number(x).toFixed(n):'—';}
function error(message){el('sim-error').hidden=!message;el('sim-error').textContent=message||'';}
async function action(value){try{const r=await fetch('/api/simulation/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(value)});const body=await r.json();if(!r.ok)throw Error(body.error||'仿真操作失败');error('');if(body.notice)showToast(body.notice);await poll(true);return body;}catch(e){error(e.message);showToast(e.message,true);return null;}}
document.querySelectorAll('[data-sim-action]').forEach(button=>button.addEventListener('click',()=>action({action:button.dataset.simAction})));
el('sim-owner').addEventListener('change',()=>action({action:'owner',owner:el('sim-owner').value}));
el('sim-command-form').addEventListener('submit',event=>{event.preventDefault();const command={main_flap_deg:[],side_wing_rotation_deg:[]};for(const [key] of fields){const input=el(id(key));const value=input.type==='checkbox'?Number(input.checked):Number(input.value);const [base,i]=key.split('.');if(i===undefined)command[base]=value;else command[base][Number(i)]=value;}action({action:'command',command,dt:Number(el('sim-dt').value)});});
el('sim-lowered').addEventListener('change',()=>action({action:el('sim-lowered').checked?'prop_pair_lower_on':'prop_pair_lower_off'}));
el('sim-apply-initial').addEventListener('click',()=>{const state=initialNames.map((_,i)=>Number(el('sim-i-'+i).value));for(let i=3;i<=5;i++)state[i]*=Math.PI/180;state[12]/=1000;action({action:'initial',state});});
el('sim-plot-mode').addEventListener('change',draw);
el('sim-stop').addEventListener('click',()=>{
 for(const key of ['folding_prop_rpm','fixed_prop_rpm','pump_front','pump_rear'])el(id(key)).value=0;
 el('sim-command-form').requestSubmit();
});
function initialize(p){
 for(const [key] of fields){const [base,i]=key.split('.'),value=i===undefined?p.command[base]:p.command[base][Number(i)];const input=el(id(key));if(input.type==='checkbox')input.checked=Boolean(value);else input.value=Number(Number(value).toFixed(Math.max(0,-Math.floor(Math.log10(Number(input.step))))));}
 el('sim-dt').value=p.dt;
 initialNames.forEach((_,i)=>{let v=p.initial[i];if(i>=3&&i<=5)v*=180/Math.PI;if(i===12)v*=1000;el('sim-i-'+i).value=Number(v).toFixed(4);});initialized=true;
}
function update(p){
 packet=p;if(!p.state||!p.command)throw Error(p.error||'正在加载原 V14 模型');if(!initialized)initialize(p);
 const bridge=p.bridge||{},manual=bridge.owner==='manual';el('sim-command-fields').disabled=!manual||bridge.emergency_stop;
 if(!manual)initialized=false;
 if(document.activeElement!==el('sim-owner'))el('sim-owner').value=bridge.owner||'manual';el('sim-owner').disabled=!bridge.ros_enabled;
 el('sim-health').textContent=p.running?'正在运行':'已暂停';el('sim-command-state').textContent=manual?'手动输入':'ROS 自动输入';
 el('sim-authority').textContent=manual?'手动调试：网页操纵直接送入原 V14，ROS 执行器指令暂不应用。':'ROS 控制：任务 → 控制器 → V14 执行适配 → 模拟传感器 → 导航。手动操纵已锁定。';
 el('sim-clock').textContent=`仿真 ${number(p.time)} s · 采样 ${number(p.dt*1000,1)} ms`;
 el('sim-rate').textContent=`2 s 窗口实时因子 ${p.running&&Number.isFinite(p.real_time_factor)?number(p.real_time_factor,3):'—'} · 每步计算 ${Number.isFinite(p.step_compute_s)?number(1000*p.step_compute_s,1):'—'} ms`;
 el('sim-bridge-health').textContent=bridge.ros_enabled?`ROS · 已发布 ${bridge.published_states||0} 次状态`:'独立调试';
 el('sim-lowered').checked=Boolean(p.prop_pair_mount?.enabled);document.querySelector('[data-sim-action="step"]').disabled=p.running;
 const env=p.environment;
 if(env&&!session&&el('force-status').textContent==='等待环境反馈')setForceStatus('就绪');
 el('environment-applied').textContent=env?`已施加海流 NED [${env.current_n_mps.map(v=>number(v,3)).join(', ')}] m/s · 外载荷 FRD [${env.wrench_b.map(v=>number(v,2)).join(', ')}] · 模型 t=${number(p.time)} s`:'后端尚未支持环境回读';
 error(p.error||'');const x=p.state,d=p.diagnostics||{},f=d.flood||{};
 const metrics=[['北 / 东（m）',`${number(x[0])} / ${number(x[1])}`],['深度 Down（m）',number(x[2])],['纵向速度（m/s）',number(x[6])],['横滚 / 俯仰（°）',`${number(x[3]*180/Math.PI)} / ${number(x[4]*180/Math.PI)}`],['舱水 / 容量（L）',`${number(x[12]*1000)} / ${number(p.capacity*1000)}`],['前 / 后泵实际流量（L/s）',(f.pump_flows_m3_s||[]).map(v=>number(v*1000)).join(' / ')],['前 / 后折叠实值（°）',`${number(p.command.fold_front_deg)} / ${number(p.command.fold_rear_deg)}`],['ROS 命令 接收 / 应用',`${bridge.commands_received||0} / ${bridge.commands_applied||0}`]];
 el('sim-readouts').replaceChildren(...metrics.map(([label,value])=>{const node=document.createElement('div');const title=document.createElement('span');title.textContent=label;const b=document.createElement('b');b.textContent=value;node.append(title,b);return node;}));
 el('sim-wrench').replaceChildren(...['X · N','Y · N','Z · N','K · N·m','M · N·m','N · N·m'].map((label,i)=>{const row=document.createElement('tr');const values=[label,number((d.total_wrench_b?.[i]||0)+(d.inertial_wrench_b?.[i]||0),3),number(d.body_acceleration?.[i],4)];for(const value of values){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}return row;}));
 if(el('sim-raw').parentElement.open)el('sim-raw').textContent=JSON.stringify({state:p.state,command:p.command,bridge:p.bridge,diagnostics:p.diagnostics},null,2);
}
async function poll(force=false){if(busy||(!force&&!el('page-simulation').classList.contains('active')))return;busy=true;try{const response=await fetch('/api/simulation/state',{cache:'no-store'});const p=await response.json();if(!response.ok)throw Error(p.error||'仿真后端离线');update(p);if(epoch!==p.history_epoch||cursor>p.history_count){epoch=p.history_epoch;cursor=0;history=[];}if(cursor<p.history_count){const r=await fetch(`/api/simulation/history?from=${cursor}&epoch=${epoch}`);const payload=await r.json();if(r.ok&&payload.epoch===epoch){cursor+=payload.rows.length;history.push(...payload.rows);if(history.length>3000)history.splice(0,history.length-3000);}}draw();}catch(e){el('sim-health').textContent='后端未连接';error(e.message);}finally{busy=false;}}
function draw(){const mode=el('sim-plot-mode').value;let configs;if(mode==='wrench')configs=[[['X',r=>r.model_wrench?.[0]],['Y',r=>r.model_wrench?.[1]]],[['Z',r=>r.model_wrench?.[2]],['K',r=>r.model_wrench?.[3]]],[['M',r=>r.model_wrench?.[4]],['N',r=>r.model_wrench?.[5]]]];else if(mode==='water')configs=[[['舱水质量 kg',r=>r.water_mass_kg]],[['前泵 L/s',r=>r.pump_flows_m3_s?.[0]*1000],['后泵 L/s',r=>r.pump_flows_m3_s?.[1]*1000]],[['横向 y m',r=>r.state[1]]]];else configs=[[['纵向 u m/s',r=>r.state[6]]],[['横滚 °',r=>r.state[3]*180/Math.PI],['俯仰 °',r=>r.state[4]*180/Math.PI]],[['折叠 °',r=>r.fold_front_deg]]];configs.forEach((series,i)=>plot(el('sim-plot-'+i),series));}
function plot(canvas,series){const ratio=window.devicePixelRatio||1,w=canvas.clientWidth,h=220;canvas.width=w*ratio;canvas.height=h*ratio;const ctx=canvas.getContext('2d');ctx.scale(ratio,ratio);const colors=['#42d4ca','#f2b75f'];ctx.font='11px sans-serif';series.forEach(([name],i)=>{ctx.fillStyle=colors[i];ctx.fillText(name,15,20+i*16);});if(history.length<2)return;let values=history.flatMap(row=>series.map(([,f])=>f(row))).filter(v=>Number.isFinite(v));if(!values.length)return;let lo=Math.min(...values),hi=Math.max(...values);if(hi-lo<1e-6){lo-=.5;hi+=.5;}const t0=history[0].time,t1=history.at(-1).time;ctx.strokeStyle='#263649';ctx.beginPath();ctx.moveTo(45,58);ctx.lineTo(45,h-25);ctx.lineTo(w-10,h-25);ctx.stroke();ctx.fillStyle='#91a3b6';ctx.fillText(number(hi,1),5,65);ctx.fillText(number(lo,1),5,h-25);ctx.fillText(`${number(t0,1)} s → ${number(t1,1)} s`,50,h-7);series.forEach(([,value],i)=>{ctx.strokeStyle=colors[i];ctx.beginPath();let started=false;for(const row of history){const v=value(row);if(!Number.isFinite(v))continue;const x=45+(w-60)*(row.time-t0)/Math.max(1e-9,t1-t0),y=h-25-(h-90)*(v-lo)/(hi-lo);if(!started){ctx.moveTo(x,y);started=true;}else ctx.lineTo(x,y);}ctx.stroke();});}
document.querySelector('[data-page="simulation"]').addEventListener('click',()=>poll(true));setInterval(()=>poll(),500);
})();
