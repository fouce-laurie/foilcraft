const $ = (id) => document.getElementById(id);
const state = { data: null, route: [], routeMission: null, routeSubmittedAt: 0,
  mapBounds: new WeakMap(), mapViews: new WeakMap(), trendRows: [], trendSignature: '', trendStamp: 0 };
const pageNames = { overview: '飞行状态', systems: '设备与调试', mission: '任务航线', simulation:'仿真调试' };
const phaseNames = {T0:'等待任务',T1:'准备执行',T2:'AUV 航点跟踪',T3:'转水翼',T4:'FOIL 航点跟踪',T5:'转 AUV',T6:'任务结束处理',T7:'应急处置'};
const modeNames = {S1:'上电待命',S2:'AUV 模态',S3:'转换模态',S4:'水翼模态',S5:'退出水翼',S6:'应急模态'};
let toastTimer;
let cameraFetchController=null,cameraRequestSerial=0,cameraObjectUrl=null;

function showToast(text, bad=false) {
  const el=$('toast'); el.textContent=text; el.style.borderColor=bad?'#8b4650':'#3b6472';
  el.classList.add('show'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>el.classList.remove('show'),3000);
}
function num(value, digits=2) { return Number.isFinite(value) ? value.toFixed(digits) : '—'; }
function receivedFresh(sample, now, maxAge) {
  return Number.isFinite(sample?.received_at) && now-sample.received_at<=maxAge;
}
function updateGuidanceReadouts(guidance, foilDepth, phase, now=Date.now()/1000) {
  const fresh=receivedFresh(guidance,now,2), valid=fresh&&guidance.valid===true;
  const tracking=valid&&(phase==='T2'||phase==='T4');
  const set=(id,value,unit,digits)=>{$(id).textContent=Number.isFinite(value)?num(value,digits)+unit:'—';};
  set('target-speed',valid?guidance.target_speed_mps:undefined,'',1);
  set('distance',tracking?guidance.distance_to_waypoint_m:undefined,' m',1);
  set('cross-track',tracking?guidance.cross_track_error_m:undefined,' m',2);
  set('course-ref',valid&&Number.isFinite(guidance.course_rad)?guidance.course_rad*180/Math.PI:undefined,'°',1);
  set('down-ref',valid?guidance.target_down_m:undefined,' m',2);
  set('foil-setpoint',receivedFresh(foilDepth,now,1)?foilDepth.target_m:undefined,' m',2);
  if(!tracking)$('cross-track').textContent=!guidance?'等待数据':!fresh?'数据过期':!valid?'引导无效':'非航点跟踪';
}
function badge(el, kind, text) { el.className=`health-tag ${kind||''}`.trim(); el.textContent=text; }
function led(id, good) { $(id).className=`led ${good?'good':'bad'}`; }

function loadDraft() {
  try {
    const saved=JSON.parse(localStorage.getItem('foilcraft-route')||'null');
    if (saved && Array.isArray(saved.route)) {state.route=saved.route;state.routeMission=saved.missionId||null;}
  } catch (_) { state.route=[]; }
  renderRoute();
}
function saveDraft() { localStorage.setItem('foilcraft-route',JSON.stringify({route:state.route,missionId:state.routeMission})); }

document.querySelectorAll('.nav-item').forEach(btn=>btn.addEventListener('click',()=>navigate(btn.dataset.page)));
document.querySelectorAll('[data-go]').forEach(btn=>btn.addEventListener('click',()=>navigate(btn.dataset.go)));
function navigate(page) {
  document.querySelectorAll('.nav-item').forEach(b=>b.classList.toggle('active',b.dataset.page===page));
  document.querySelectorAll('.page').forEach(p=>p.classList.toggle('active',p.id===`page-${page}`));
  $('page-title').textContent=pageNames[page]||pageNames.overview;
  requestAnimationFrame(drawMaps);
}

$('refresh-btn').addEventListener('click',()=>refresh(true));
$('add-waypoint').addEventListener('click',()=>addWaypointFromForm());
$('fit-map').addEventListener('click',fitMissionMap);
$('zoom-in').addEventListener('click',()=>zoomMissionMap(.8));
$('zoom-out').addEventListener('click',()=>zoomMissionMap(1.25));
$('submit-mission').addEventListener('click',submitMission);
$('cancel-mission').addEventListener('click',cancelMission);
$('reset-btn').addEventListener('click',requestReset);
$('ready-btn').addEventListener('click',()=>setReadiness(true));
$('unready-btn').addEventListener('click',()=>setReadiness(false));
$('apply-tuning').addEventListener('click',applyTuning);
$('camera-feed').addEventListener('error',()=>{
  // Keep the last decoded frame visible; updateCameraPanel marks it stale.
  // Hiding the image on a transient 410 caused the live panel to flash blank.
  $('camera-state').textContent='新相机帧加载失败 · 保留最后成功帧';
});

async function applyTuning() {
  const names=['cruise_speed_mps','foil_cruise_speed_mps','lookahead_m','slowdown_distance_m'];
  const ids=['tune-auv-speed','tune-foil-speed','tune-lookahead','tune-slowdown'];
  const values=ids.map(id=>Number($(id).value));
  if(!values.every(Number.isFinite))return showToast('调参值必须是有效数字。',true);
  $('apply-tuning').disabled=true;$('tuning-status').textContent='正在提交到 path_planner…';
  try {
    const response=await post('/api/control-parameters',Object.fromEntries(names.map((name,i)=>[name,values[i]])));
    $('tuning-status').textContent='参数已更新并生效';showToast('航迹引导参数已更新。');
  } catch(error) {
    $('tuning-status').textContent=error.message;showToast(error.message,true);
  } finally {$('apply-tuning').disabled=false;}
}

function addWaypoint(north,east) {
  const down=Number($('wp-down').value), radius=Number($('wp-radius').value), mode=$('wp-mode').value;
  const wp={north_m:Number(north),east_m:Number(east),down_m:down,acceptance_radius_m:radius,required_mode:mode};
  if (mode==='FOIL' && state.data?.foil_available!==true) return showToast('当前控制配置未启用 FOIL，请使用 AUV 航点。',true);
  if (![wp.north_m,wp.east_m,down,radius].every(Number.isFinite) || radius<.2 || radius>1000 || down < -10 || down > 70) {
    showToast('请检查航点坐标、深度和到达半径。',true); return;
  }
  state.route.push(wp); saveDraft(); renderRoute(); drawMaps();
}
function addWaypointFromForm() { addWaypoint($('wp-north').value,$('wp-east').value); }

function renderRoute() {
  const list=$('waypoint-list'); $('wp-count').textContent=state.route.length;
  if (!state.route.length) {
    list.innerHTML='<div class="empty-route"><span>⌖</span><b>还没有航点</b><small>填写坐标或点击地图来创建任务路线</small></div>';
    $('route-summary').textContent='0 个 · 0 m'; return;
  }
  list.innerHTML=state.route.map((w,i)=>`<div class="waypoint-item"><span class="waypoint-index">${String(i+1).padStart(2,'0')}</span><div><strong>航点 ${i+1}</strong><small>N ${num(w.north_m,1)} · E ${num(w.east_m,1)} · D ${num(w.down_m,1)} m · R ${num(w.acceptance_radius_m,1)} m</small></div><span class="mode-chip ${w.required_mode==='FOIL'?'foil':''}">${w.required_mode}</span><button class="wp-delete" data-delete="${i}" title="删除航点">×</button></div>`).join('');
  list.querySelectorAll('[data-delete]').forEach(b=>b.addEventListener('click',()=>{
    state.route.splice(Number(b.dataset.delete),1); if(!state.route.length)state.routeMission=null;
    saveDraft();renderRoute();drawMaps();
  }));
  let length=0; for(let i=1;i<state.route.length;i++) length+=Math.hypot(state.route[i].north_m-state.route[i-1].north_m,state.route[i].east_m-state.route[i-1].east_m);
  $('route-summary').textContent=`${state.route.length} 个 · ${num(length,0)} m`;
}

async function post(path,payload) {
  const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const result=await response.json(); if(!response.ok) throw new Error(result.error||`HTTP ${response.status}`); return result;
}
async function submitMission() {
  if (!state.route.length) return showToast('请先添加至少一个航点。',true);
  if (state.route.some(w=>w.required_mode==='FOIL') && state.data?.foil_available!==true) return showToast('草稿中含有 FOIL 航点，当前配置不支持；请删除后按 AUV 模态重新添加。',true);
  if (!confirm(`下发包含 ${state.route.length} 个航点的任务？控制器将按 AUV / FOIL 模态状态机执行。`)) return;
  $('submit-mission').disabled=true;
  try {
    const response=await post('/api/mission',{waypoints:state.route});
    state.routeMission=response.mission_id;state.routeSubmittedAt=Date.now();saveDraft();$('route-status').className='route-status good';$('route-status').textContent=`任务已提交：${response.mission_id}`;
    showToast('任务已提交，等待 mission_manager 注册确认。');
  } catch(error) { $('route-status').className='route-status bad';$('route-status').textContent=error.message;showToast(error.message,true); }
  finally { $('submit-mission').disabled=false; }
}
async function cancelMission() {
  const m=state.data?.mission;
  if (!m?.mission_id) return showToast('当前没有活动任务。',true);
  if (!confirm('结束任务并回待命：缓慢减速，保持姿态，低速收翼并停止推进。是否继续？')) return;
  try { await post('/api/cancel',{mission_id:m.mission_id});showToast('取消请求已发送，正在执行受控收尾。'); }
  catch(error) {showToast(error.message,true);}
}
async function requestReset() {
  if (state.data?.mode?.state!=='S6') return;
  if (!confirm('确认提交人工复位请求？排除故障后还需重新确认 AUV 就绪。')) return;
  try {const r=await post('/api/safety/reset',{operator:'local_operator'});showToast(r.detail);}
  catch(error){showToast(error.message,true);}
}
async function setReadiness(ready) {
  if (ready && !confirm('请确认艇体、导航、设备和安全条件已准备好进入 AUV 模态。确认就绪？')) return;
  try {const r=await post('/api/readiness',{ready});showToast(r.detail);}
  catch(error){showToast(error.message,true);}
}

// Read-only overview telemetry. The actuator API has feedback, not the MCU command.
const visualTelemetryClock={stamp:null,observedAt:null};
const visualFresh=(s,now,limit=1)=>Number.isFinite(s?.received_at)&&now-s.received_at>=-0.25&&now-s.received_at<=limit;
const visualStampNear=(a,b,limit)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=limit;
const visualDeg=v=>Number.isFinite(v)?v*180/Math.PI:undefined;
function visualWrapAngle(v){
  const a=visualDeg(v);
  return Number.isFinite(a)?((a+180)%360+360)%360-180:undefined;
}
function visualSnapshot(d,now,clock,connected=true){
  const t=d?.controller_telemetry,p=d?.position,f=d?.feedback,v=d?.velocity;
  const sim=visualFresh(d?.simulation,now)&&d.simulation.ros_enabled===true;
  const truth=visualFresh(d?.truth,now)&&d.truth.frame_id==='world_ned';
  const paused=sim&&d.simulation.running===false;
  const mf=d?.mode?.state, nav=visualFresh(p,now)&&p.frame_id==='map_ned';
  const currentMode=mf==='S4'&&t?.mode==='S4';
  const active=connected&&!paused&&currentMode&&visualFresh(t,now)&&t?.active===true
    && Number.isFinite(t.stamp)&&t.stamp>0&&!!t.diagnostics
    && (!nav||visualStampNear(t.stamp,p.stamp,.6));
  const q=d?.quality;
  const td=active?t.diagnostics:{};
  const supplied=Number.isFinite(f?.stamp)&&f.stamp>0;
  // Feedback lacks a wall receive time in /api/state. A fresh ROS anchor
  // and advance of the observed header prevent a frozen feedback packet
  // from being relabeled online by another topic.
  const anchors=[nav?p.stamp:undefined, truth?d.truth.stamp:undefined,
    visualFresh(t,now)?t.stamp:undefined];
  const anchored=supplied&&anchors.some(stamp=>visualStampNear(stamp,f.stamp,.45));
  if(anchored&&connected&&!paused&&(clock.stamp===null||f.stamp>clock.stamp
      ||f.stamp<clock.stamp-2&&anchors.some(stamp=>visualStampNear(stamp,f.stamp,.12)))){
    clock.stamp=f.stamp;
    clock.observedAt=now;
  }
  const alive=anchored&&supplied&&f.stamp===clock.stamp&&now-clock.observedAt<=1;
  const fbOK=connected&&!paused&&f?.valid===true&&alive;
  const real=fbOK?f:{};
  const odomOK=connected&&!paused&&nav&&q?.valid===true&&q?.velocity_fresh===true
    &&visualStampNear(p.stamp,v?.stamp,.25)&&visualStampNear(q.stamp,v?.stamp,.25);
  const poseOK=connected&&!paused&&nav&&q?.valid===true
    &&visualStampNear(p.stamp,q.stamp,.25);
  const navPair=active&&(!nav||visualStampNear(t.stamp,p.stamp,.25));
  const result={
    mode:mf,
    source:!connected?'连接中断':paused?'仿真已暂停':!d?'等待遥测':sim||truth?'仿真遥测':'ROS 遥测（来源未确认）',
    feedbackText:!connected?'连接中断':paused?'仿真暂停':!f?'等待':!f.valid?'无效':!alive?'过期 / 时标未确认':'在线',
    controlText:!connected?'连接中断':paused?'仿真暂停':active?'S4 目标有效':t&&currentMode?'未使能 / 过期':'等待 S4 控制',
    feedbackStamp:fbOK?f.stamp:undefined, controllerStamp:active?t.stamp:undefined,
    commandFresh:fbOK?f.command_fresh:undefined,
    channels:{
      fp:[td.target_surfaces_deg?.[0],real.foil_deg?.[0]],
      fs:[td.target_surfaces_deg?.[1],real.foil_deg?.[1]],
      rp:[td.target_surfaces_deg?.[2],real.foil_deg?.[2]],
      rs:[td.target_surfaces_deg?.[3],real.foil_deg?.[3]],
      rudder:[td.main_rudder_deg,real.rudder_deg],
      fold:[td.target_rpm,real.propeller_rpm],
      fixed:[undefined,real.fixed_propeller_rpm],
      // Legacy key north_mps stores twist.linear.x of base_link odometry.
      // navigation_fusion.py publishes body u/v/w; this is not world north.
      surge:[td.target_speed_mps,odomOK&&navPair?v.north_mps:undefined],
      depth:[td.target_down_m,poseOK&&navPair?p.down_m:undefined],
      course:[visualWrapAngle(td.course_reference_rad??td.target_course_rad),visualWrapAngle(td.actual_course_rad)],
      bank:[visualDeg(td.bank_reference_rad),poseOK&&navPair?visualDeg(p.roll_rad):undefined],
      heave:[td.desired_acceleration?.[0],td.achieved_acceleration?.[0]]
    }
  };
  return result;
}
function updateFlightVisual(data,connected=true,now=Date.now()/1000){
  if(!$('act-visual'))return;
  const v=visualSnapshot(data,now,visualTelemetryClock,connected);
  $('av-mode').textContent=v.mode?(v.mode+' · '+(modeNames[v.mode]||'未知模态')):'等待模态';
  $('av-source').textContent=v.source;
  $('av-source').dataset.feed=Number.isFinite(v.feedbackStamp)||Number.isFinite(v.controllerStamp)?'fresh':'unknown';
  const set=(id,s)=>{const e=$(id);if(e&&e.textContent!==s)e.textContent=s;};
  const stamp=x=>Number.isFinite(x)?' · ROS '+x.toFixed(2)+' s':'';
  set('av-controller-time','控制器：'+v.controlText+stamp(v.controllerStamp));
  const command=v.commandFresh===undefined?'':v.commandFresh?'':' · 反馈称命令非新鲜';
  set('av-feedback-time','执行器：'+v.feedbackText+stamp(v.feedbackStamp)+command);
  const dt=Math.abs(v.controllerStamp-v.feedbackStamp);
  set('av-timing',Number.isFinite(dt)?'目标与反馈样本时差 '+Math.round(dt*1000)+' ms':'缺测不显示数值；固定桨独立目标未发布');
  const mask={fp:[220,108],fs:[380,108],rp:[235,191],rs:[365,191],rudder:[300,207]};
  const gauge={surge:8,depth:2,course:180,bank:20,heave:.6};
  // Gauge domains are display scales, not controller limits.
  for(const [k,values] of Object.entries(v.channels)){
    values.forEach((value,i)=>{
      const side=i===0?'target':'real',id='av-'+k+'-'+side,glyph=$(id+'-glyph');
      const usable=Number.isFinite(value),motor=k==='fold'||k==='fixed';
      const str=motor?num(value,0)+(usable?' rpm':''):mask[k]?num(value,1)+(usable?'°':''):num(value,k==='course'||k==='bank'?1:k==='heave'?3:2);
      set(id,str);
      if(!glyph)return;
      if(!usable){glyph.setAttribute('hidden','');return;}
      glyph.removeAttribute('hidden');
      if(motor){
        glyph.setAttribute('stroke-dasharray',Math.min(100,Math.abs(value)/50)+' 100');
      }else if(mask[k]){
        glyph.setAttribute('transform','rotate('+Math.max(-60,Math.min(60,value*2))+' '+mask[k][0]+' '+mask[k][1]+')');
      }else{
        const pct=Math.max(1,Math.min(99,50+50*value/gauge[k]));
        glyph.style.setProperty('--av-position',pct+'%');
      }
    });
  }
}

function update(stateData) {
  updateFlightVisual(stateData);
  state.data=stateData;
  recordTrendData(stateData);
  const water=stateData.ballast;
  $('ballast-state').textContent=(water?.valid && Date.now()/1000-water.received_at<=2) ? `连通舱水量（前/后等分显示）${num(water.water_l[0],1)} / ${num(water.water_l[1],1)} L；对应容量 ${num(water.capacity_l[0],1)} / ${num(water.capacity_l[1],1)} L；估计可排 ${num(water.drainable_l[0],1)} / ${num(water.drainable_l[1],1)} L；泵流量 ${num(water.pump_flow_lps[0],2)} / ${num(water.pump_flow_lps[1],2)} L/s；净流量 ${num(water.net_flow_lps[0],2)} / ${num(water.net_flow_lps[1],2)} L/s；前/后下部进水口浸水 ${water.inlet_open.map(v=>v?'是':'否').join('/')}；水重 ${num(water.water_mass_kg,1)} kg。${stateData.ballast_control_status||''}` : '连通舱：等待有效水量与泵反馈';
  const foilAvailable=stateData.foil_available===true;
  const foilOption=$('wp-mode').querySelector('option[value=FOIL]');
  foilOption.disabled=!foilAvailable;
  foilOption.textContent=foilAvailable?'FOIL · 水翼':'FOIL · 当前配置未启用';
  if (!foilAvailable && $('wp-mode').value==='FOIL') $('wp-mode').value='AUV';
  $('tune-foil-speed').disabled=!foilAvailable;
  $('mode-availability').textContent=foilAvailable?'当前控制配置允许 FOIL 任务；转换仍须通过实测门限。':(stateData.foil_available===false?'当前配置仅支持 AUV 任务，水翼控制未启用。':'等待控制器确认可用模态，暂不接受 FOIL 任务。');
  const m=stateData.mode, mission=stateData.mission, pos=stateData.position, q=stateData.quality, f=stateData.feedback, r=stateData.readiness, g=stateData.guidance, d=stateData.foil_depth;
  const truth=stateData.truth;
  const foilDepthFresh=!!d && Number.isFinite(d.received_at)
    && Date.now()/1000-d.received_at<=1.;
  const syncReadouts=[$('sync-overview'),$('sync-route')];
  const truthFresh=!!truth && Date.now()/1000-truth.received_at<=1.;
  const navFresh=!!pos && Date.now()/1000-(pos.received_at||0)<=1.;
  const sim=stateData.simulation;
  const simPaused=!!sim && sim.running===false && Date.now()/1000-(sim.received_at||0)<=1.;
  const connected=navFresh||truthFresh||simPaused;
  $('conn-dot').classList.toggle('online',connected);
  $('conn-text').textContent=simPaused?'仿真已暂停 · 保留当前状态':navFresh?'ROS 导航在线':(truthFresh?'Stonefish 在线 · 导航待更新':'遥测中断 · 显示最后状态');
  const telemetryAlert=$('telemetry-alert');
  telemetryAlert.hidden=connected;
  if(!connected)telemetryAlert.textContent='Stonefish 真值与导航位姿均超过 1 秒未更新。页面保留最后数据；请检查仿真器与 ROS 2 连接。';
  $('footer-stamp').textContent=stateData.updated_at?`最后更新 ${new Date(stateData.updated_at*1000).toLocaleTimeString('zh-CN',{hour12:false})}`:'等待数据';
  $('system-updated').textContent=stateData.updated_at?`更新于 ${new Date(stateData.updated_at*1000).toLocaleTimeString('zh-CN',{hour12:false})}`:'尚未收到数据';
  const mode=m?.state||'S—';$('mode-pill').className=`pill ${mode==='S6'?'bad':(m?.navigation_enabled?'good':'')}`;$('mode-pill').innerHTML=`<i></i>${mode} · ${modeNames[mode]||'等待状态'}`;
  $('state-code').textContent=mode;$('state-name').textContent=modeNames[mode]||'待连接';$('state-detail').textContent=m?.detail||'等待 mode/current';
  document.querySelectorAll('.state-track span').forEach(el=>el.classList.toggle('current',el.textContent===mode));
  const phase=mission?.phase||'T0';$('overview-phase').textContent=`${phase} · ${phaseNames[phase]||phase}`;$('system-phase').textContent=`${phase} · ${phaseNames[phase]||phase}`;
  $('overview-task').textContent=mission?.mission_id?`任务 ${mission.mission_id}`:'等待任务下发';$('overview-detail').textContent=mission?.detail||'连接 ROS 2 后，任务状态和航点进度将在这里更新。';
  $('system-mission-detail').textContent=mission?.detail||'等待任务状态';$('mission-id').textContent=mission?.mission_id||'—';
  const total=mission?.total_waypoints||0, idx=mission?.current_index||0; $('wp-progress').textContent=total?(idx>=total?`航点已到达 ${total} / ${total}`:`目标航点 ${idx+1} / ${total}`):'尚无航点';$('progress-fill').style.width=total?`${Math.min(100,idx/total*100)}%`:'0%';
  document.querySelectorAll('#task-states [data-phase]').forEach(el=>{const n=Number(el.dataset.phase.slice(1)),current=Number(phase.slice(1));el.classList.toggle('current',phase===el.dataset.phase);el.classList.toggle('past',Number.isFinite(current)&&n<current);});
  $('north').textContent=num(pos?.north_m);$('east').textContent=num(pos?.east_m);$('down').textContent=num(pos?.down_m);$('heading').textContent=Number.isFinite(pos?.heading_rad)?num(pos.heading_rad*180/Math.PI,1):'—';
  const attitude=pos||truth;
  const roll=Number.isFinite(attitude?.roll_rad)?attitude.roll_rad*180/Math.PI:NaN;
  const pitch=Number.isFinite(attitude?.pitch_rad)?attitude.pitch_rad*180/Math.PI:NaN;
  $('att-roll').textContent=num(roll,1);$('att-pitch').textContent=num(pitch,1);
  const foilAngles=Array.isArray(f?.foil_deg)?f.foil_deg:[];
  const mean=(values)=>values.length?values.reduce((sum,value)=>sum+Number(value),0)/values.length:NaN;
  $('foil-angle-front').textContent=num(mean(foilAngles.slice(0,2)));
  $('foil-angle-rear').textContent=num(mean(foilAngles.slice(2,4)));
  $('link-angle-front').textContent=num(f?.front_fold_deg);$('link-angle-rear').textContent=num(f?.rear_fold_deg);
  const ballastFresh=water?.valid&&Date.now()/1000-(water.received_at||0)<=2;
  const cabinWater=ballastFresh?(water.water_l||[]).reduce((sum,value)=>sum+(Number(value)||0),0):NaN;
  const cabinCapacity=ballastFresh?(water.capacity_l||[]).reduce((sum,value)=>sum+(Number(value)||0),0):NaN;
  $('cabin-water').textContent=num(cabinWater,1);$('cabin-capacity').textContent=`/ ${num(cabinCapacity,1)} L`;
  badge($('vessel-live'),connected?'good':'warn',simPaused?'仿真暂停':connected?'LIVE · ROS':'遥测过期');
  drawVessel(stateData);
  drawTrends();
  const alignedTruth=stateData.aligned_truth;
  const alignedPosition=stateData.aligned_position;
  const sameAlignedStamp=Number.isFinite(alignedTruth?.stamp)
    && alignedTruth.stamp===alignedPosition?.stamp;
  const sameAlignedFrame=alignedTruth?.frame_id==='world_ned'
    && alignedPosition?.frame_id==='map_ned'
    && sameAlignedStamp;
  if(truthFresh && navFresh && sameAlignedFrame){
    const error=Math.hypot(alignedTruth.north_m-alignedPosition.north_m,
      alignedTruth.east_m-alignedPosition.east_m,alignedTruth.down_m-alignedPosition.down_m);
    const sampleDelta=truth.stamp-pos.stamp;
    const alignment=stateData.alignment_source==='camera'?'同一相机帧':'同一仿真时刻';
    syncReadouts.forEach(el=>{el.textContent=`${alignment}位置差 ${num(error,2)} m · 最新样本时差 ${num(sampleDelta,3)} s`;el.classList.remove('stale');});
  }else if(truthFresh && navFresh && pos?.frame_id==='map_ned' && truth?.frame_id==='world_ned'){
    const sampleDelta=truth.stamp-pos.stamp;
    syncReadouts.forEach(el=>{el.textContent=`导航/真值最新样本时差 ${num(sampleDelta,3)} s · 等待相机帧对齐`;el.classList.add('stale');});
  }else if(truthFresh){
    syncReadouts.forEach(el=>{el.textContent='Stonefish 真值在线；等待新鲜导航估计';el.classList.add('stale');});
  }else{
    syncReadouts.forEach(el=>{el.textContent='仿真真值离线；显示导航估计';el.classList.add('stale');});
  }
  const speed=stateData.position?.speed_mps;$('speed').textContent=num(speed);
  updateGuidanceReadouts(g,d,phase);
  $('foil-front').textContent=foilDepthFresh?num(d.front_m,3):'—';
  $('foil-rear').textContent=foilDepthFresh?num(d.rear_m,3):'—';
  $('foil-target').textContent=foilDepthFresh?num(d.target_m,2):'—';
  const foilDepthAge=foilDepthFresh?Math.max(0,Date.now()/1000-d.received_at):0;
  $('foil-depth-age').textContent=foilDepthFresh?`LIVE · ${foilDepthAge.toFixed(1)} s`:'数据过期或非水翼模态';
  const emergency=mode==='S6';$('safety-banner').classList.toggle('hidden',!emergency);$('reset-btn').classList.toggle('hidden',!emergency);
  $('ready-btn').disabled=!['S1','S6'].includes(mode);$('unready-btn').disabled=!['S1','S6'].includes(mode);
  $('safety-title').textContent=emergency?'应急状态已锁存':'应急监测';$('safety-text').textContent=stateData.safety_event?.detail||m?.detail||'等待故障事件';
  badge($('safety-badge'),emergency?'bad':'good',emergency?'S6 锁存':'正常');
  led('ready-led',!!r?.auv_ready);$('ready-text').textContent=r?(r.auv_ready?'就绪':'未就绪'):'等待反馈';
  led('nav-led',!!q?.valid);$('nav-text').textContent=q?(q.valid?'有效':'无效'):'等待反馈';
  led('act-led',!!f?.valid);$('act-text').textContent=f?(f.valid?'有效':'无效'):'等待反馈';
  const navGood=!!q?.valid;badge($('nav-health'),navGood?'good':'warn',navGood?'有效':'无效 / 等待');$('nav-detail').textContent=q?.detail||'等待 navigation/quality';$('position-source').textContent=q?.position_source||'—';$('velocity-source').textContent=q?.velocity_source||'—';
  for (const [id,value] of [['ins-fresh',q?.ins_fresh],['dvl-fresh',q?.velocity_fresh],['depth-fresh',q?.depth_fresh],['fix-fresh',q?.horizontal_fix_fresh],['command-fresh',f?.command_fresh]]) {
    const el=$(id);
    el.textContent=value==null?'等待':yesNo(value);
    el.dataset.signal=value==null?'unknown':value?'good':'warn';
  }
  badge($('act-health'),f?.valid?'good':'warn',f?.valid?'反馈有效':'无有效反馈');
  const actuatorValue=(id,value,unit,digits=1)=>{
    $(id).textContent=f?.valid&&Number.isFinite(value)?value.toFixed(digits)+unit:'—';
  };
  ['front-port','front-starboard','rear-port','rear-starboard'].forEach((id,i)=>{
    const angle=f?.foil_deg?.[i], dial=$(id).previousElementSibling;
    actuatorValue(id,angle,'°');
    dial.hidden=!f?.valid||!Number.isFinite(angle);
    if(!dial.hidden)dial.style.setProperty('--angle',(-angle)+'deg');
  });
  actuatorValue('fold-front',f?.front_fold_deg,'°');
  actuatorValue('fold-rear',f?.rear_fold_deg,'°');
  actuatorValue('main-rpm',f?.propeller_rpm,' rpm',0);
  actuatorValue('upper-rpm',f?.fixed_propeller_rpm,' rpm',0);
  actuatorValue('glide-angle',f?.glide_rudder_deg,'°');
  actuatorValue('glide-percent',f?.glide_deploy*100,'%',0);
  $('feedback-age').textContent=Number.isFinite(f?.stamp)?f.stamp.toFixed(2)+' s':'—';
  $('control-status').textContent=stateData.control_status||'等待 control/status';badge($('control-health'),stateData.control_status?.includes('active')?'good':'',stateData.control_status?'在线':'等待');
  if(state.routeMission && mission?.mission_id===state.routeMission){$('route-status').className='route-status good';$('route-status').textContent=`${phase} · ${mission.detail}`;}
  else if(state.routeMission && stateData.ack?.mission_id===state.routeMission){$('route-status').className=`route-status ${stateData.ack.accepted?'good':'bad'}`;$('route-status').textContent=stateData.ack.reason;}
  else if(state.routeMission){
    $('route-status').className='route-status';
    if(Date.now()-state.routeSubmittedAt<15000)$('route-status').textContent='任务已提交，等待状态机注册确认。';
    else if(mission?.mission_id)$('route-status').textContent=`当前任务 ${mission.mission_id}；本地草稿尚未下发。`;
    else $('route-status').textContent='上次任务未在本次仿真恢复；本地航线草稿可重新下发。';
  }
  if(pos?.speed_mps===undefined && stateData.velocity){$('speed').textContent=num(stateData.velocity.speed_mps);}
  const telemetry=stateData.controller_telemetry,tfresh=telemetry&&Date.now()/1000-telemetry.received_at<2;
  badge($('telemetry-health'),!tfresh?'warn':telemetry.overrun?'warn':'good',!tfresh?'过期 / 等待':telemetry.overrun?'计算超时':'在线');
  const td=telemetry?.diagnostics, measurement=stateData.current_measurement;
  const mfresh=measurement&&pos&&Math.abs(pos.stamp-measurement.stamp)<.5&&Date.now()/1000-measurement.received_at<2&&['S2','S3','S5'].includes(mode)&&pos.down_m>.15;
  const vector=(v,d=3)=>Array.isArray(v)?v.map(x=>num(x,d)).join(' / '):'—';
  const groups={'航迹与推进':[['控制律',tfresh&&telemetry.active?td?.controller:'未使能 / 数据过期'],
    ['AUV 转弯状态',tfresh&&td?.turn_status?td.turn_status:'非 AUV 航迹控制'],
    ['AUV 相对水速 / 转弯参考',tfresh&&Number.isFinite(td?.relative_forward_mps)?`${num(td.relative_forward_mps,2)} m/s / ${num(td.turn_rate_reference_rad_s*180/Math.PI,2)}°/s`:'—'],
    ['双推进器实际位置',stateData.feedback?stateData.feedback.prop_pair_lowered?'整体下移 18 cm':'原位':'等待反馈'],
    ['双推进器实际转速',stateData.feedback?`${num(stateData.feedback.propeller_rpm,0)} / ${num(stateData.feedback.fixed_propeller_rpm,0)} RPM`:'等待反馈'],
    ['速度 / 深度 / 航向环',tfresh&&telemetry.active?`${num(td?.target_speed_mps,2)} m/s / ${num(td?.target_down_m,2)} m / ${num(td?.target_course_rad*180/Math.PI,1)}°`:'—']],
    '控制周期':[['计算耗时 / 周期预算',tfresh?`${num(telemetry.cycle_ms,1)} / ${num(telemetry.budget_ms,1)} ms`:'—'],
    ['最近250次 P95 / 累计超时',tfresh?`${num(telemetry.cycle_p95_ms,1)} ms / ${telemetry.overruns} (${num(100*telemetry.overruns/Math.max(1,telemetry.cycles),1)}%)`:'—']],
    '海流感知':[['DVL 测量海流 N / E / D',mfresh?`${vector(measurement.vector_mps)} m/s · 合速 ${num(Math.hypot(...measurement.vector_mps),3)} m/s`:'无有效测量（出水 / 过期）'],
    ['控制器海流输入',tfresh&&telemetry.current_valid?`${vector(telemetry.current_n_mps)} m/s`:'当前未使用 DVL 海流']],
    '控制分配':[['分配求解 / 翼面与舵限位',tfresh&&td?`${td.solver_success?'收敛':'未收敛'} / ${telemetry.surface_limit_count} 翼、${telemetry.rudder_limit_count} 舵`:'—'],
    ['垂向 / 横滚 / 俯仰 / 偏航目标加速度',tfresh?vector(td?.desired_acceleration):'—'],
    ['分配器预测可实现加速度',tfresh?vector(td?.achieved_acceleration):'—'],
    ['垂向 / 横滚 / 俯仰 / 偏航分配残差',tfresh?vector(td?.allocation_residual):'—'],
    ['扰动观测残差（m/s²；rad/s²）',tfresh&&td?.disturbance_observer_enabled?vector(td.load_estimate):'未启用 / 当前控制律不含观测器']],
    '水翼与回收':[['水翼航迹 / 艏向差',tfresh&&mode==='S4'&&Number.isFinite(td?.drift_angle_rad)?`${num(td.drift_angle_rad*180/Math.PI,2)}°`:'—'],
    ['水翼实际航迹转速 / 参考',tfresh&&mode==='S4'&&Number.isFinite(td?.course_rate_rad_s)?`${num(td.course_rate_rad_s*180/Math.PI,2)} / ${num(td.turn_reference_rad_s*180/Math.PI,2)}°/s`:'—'],
    ['协调转弯横滚参考',tfresh&&Number.isFinite(td?.bank_reference_rad)?`${num(td.bank_reference_rad*180/Math.PI,2)}°`:'当前控制律无协调横滚参考'],
    ['回收阶段 / 舱水 / 折翼目标',tfresh&&td?.recovery_phase?`${td.recovery_phase} / ${num(100*td.water_fraction,1)}% / ${num(td.fold_target_deg,1)}°`:'非 S5 回收'],
    ['压载控制器',stateData.ballast_control_status||'等待']]};
  const container=$('controller-readouts');
  Object.entries(groups).forEach(([heading,readings],index)=>{
    let group=container.children[index];
    if(!group){
      group=document.createElement('section');
      const title=document.createElement('h4');title.textContent=heading;group.append(title);
      for(const [name] of readings){
        const row=document.createElement('div'),label=document.createElement('span');
        label.textContent=name;row.append(label,document.createElement('b'));group.append(row);
      }
      container.append(group);
    }
    if(heading==='控制周期'){
      let meter=group.querySelector('progress');
      if(!meter){
        meter=document.createElement('progress');
        meter.setAttribute('aria-label','计算耗时占周期预算');
        group.append(meter);
      }
      meter.hidden=!(tfresh&&Number.isFinite(telemetry.cycle_ms)&&telemetry.budget_ms>0);
      if(!meter.hidden){
        meter.max=telemetry.budget_ms;
        meter.value=telemetry.cycle_ms;
        meter.classList.toggle('over-budget',telemetry.cycle_ms>telemetry.budget_ms);
      }
    }
    readings.forEach(([,value],i)=>{
      const field=group.children[i+1].lastElementChild;
      const display=value??'—';
      if(field.textContent!==display)field.textContent=display;
    });
  });
  updateTuningPanel(stateData.planner_params);
  updateCameraPanel(stateData.camera);
  drawMaps();
}
function yesNo(v){return v?'正常':'失效 / 过期';}

function recordTrendData(data) {
  const p=data.position||data.truth, f=data.feedback, b=data.ballast, d=data.foil_depth;
  const stamps=[p?.stamp,f?.stamp,b?.stamp,d?.stamp].map(v=>Number.isFinite(v)?v:'').join('|');
  if(!stamps.replaceAll('|','')||stamps===state.trendSignature)return;
  if(Number.isFinite(p?.stamp)&&state.trendStamp&&p.stamp<state.trendStamp){state.trendRows=[];state.trendSignature='';}
  state.trendSignature=stamps;
  if(Number.isFinite(p?.stamp))state.trendStamp=p.stamp;
  const wet=b?.valid&&Date.now()/1000-(b.received_at||0)<=2;
  const freshDepth=d&&Date.now()/1000-(d.received_at||0)<=1;
  const wings=Array.isArray(f?.foil_deg)?f.foil_deg:[];
  state.trendRows.push({time:p?.stamp||f?.stamp||b?.stamp||Date.now()/1000,
    roll:p?.roll_rad*180/Math.PI,pitch:p?.pitch_rad*180/Math.PI,heading:p?.heading_rad*180/Math.PI,
    speed:p?.speed_mps??data.velocity?.speed_mps,down:p?.down_m,foilDepth:freshDepth?(d.front_m+d.rear_m)/2:NaN,
    foilFront:wings.length>=2?(Number(wings[0])+Number(wings[1]))/2:NaN,
    foilRear:wings.length>=4?(Number(wings[2])+Number(wings[3]))/2:NaN,
    foldFront:f?.front_fold_deg,foldRear:f?.rear_fold_deg,
    waterFront:wet?b.water_l?.[0]:NaN,waterRear:wet?b.water_l?.[1]:NaN,
    flowFront:wet?b.net_flow_lps?.[0]:NaN,flowRear:wet?b.net_flow_lps?.[1]:NaN});
  if(state.trendRows.length>1800)state.trendRows.splice(0,state.trendRows.length-1800);
}

// The camera follows heading. Body coordinates below use forward, starboard and up.
const drawVessel = (() => {
  const canvas = $('vessel-canvas'), ctx = canvas.getContext('2d');
  const rad = Math.PI / 180;
  const clamp = (x, lo, hi) => Math.max(lo, Math.min(x, hi));
  let azimuth = .53, elevation = .52, drag, frame = 0, previous = 0;
  let target, pose, hasFoils = false;
  function repaint() {
    if (!frame) frame = requestAnimationFrame(render);
  }
  canvas.onpointerdown = e => {
    drag = [e.clientX, e.clientY];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = e => {
    if (!drag) return;
    azimuth += (e.clientX-drag[0]) * .009;
    elevation = clamp(elevation + (e.clientY-drag[1])*.009, -.65, 1.45);
    drag = [e.clientX,e.clientY];
    repaint();
  };
  canvas.onlostpointercapture = () => { drag = null; };
  $('vessel-reset').onclick = () => { azimuth = .53; elevation = .52; repaint(); };
  new ResizeObserver(repaint).observe(canvas);

  function render(now) {
    frame = 0;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h || !target) return;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(w*ratio) || canvas.height !== Math.round(h*ratio)) {
      canvas.width = Math.round(w*ratio); canvas.height = Math.round(h*ratio);
    }
    const blend = 1-Math.exp(-Math.min(100,now-previous)/75);
    previous = now;
    let moving = false;
    pose = target.map((v,i) => {
      if (!Number.isFinite(v) || !Number.isFinite(pose?.[i])) return v;
      let diff = v-pose[i];
      if (i < 2) diff = Math.atan2(Math.sin(diff),Math.cos(diff));
      if (Math.abs(diff)<.0002) return v;
      moving = true;
      return pose[i]+diff*blend;
    });
    ctx.setTransform(ratio,0,0,ratio,0,0);
    ctx.clearRect(0,0,w,h);
    const [roll,pitch] = pose;
    const ca=Math.cos(azimuth), sa=Math.sin(azimuth), ce=Math.cos(elevation), se=Math.sin(elevation);
    const scale=Math.min(w/4.15,(h-40)/(2.8+1.7*Math.abs(Math.sin(pitch))));
    function project([x,y,z], body=true) {
      if (body) {
        [y,z]=[y*Math.cos(roll)+z*Math.sin(roll),z*Math.cos(roll)-y*Math.sin(roll)];
        [x,z]=[x*Math.cos(pitch)-z*Math.sin(pitch),x*Math.sin(pitch)+z*Math.cos(pitch)];
      }
      const near=x*sa+y*ca, depth=near*ce+z*se, k=scale*8/(8-depth);
      return [w*.49+(x*ca-y*sa)*k,h*.49+(near*se-z*ce)*k,depth];
    }
    function path(points) {
      ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    }
    ctx.lineWidth=.65; ctx.strokeStyle='#314656';
    for(let i=-6;i<=6;i++){
      const t=i*.65;
      for(const ends of [[[t,-4,-1.12],[t,4,-1.12]],[[-4,t,-1.12],[4,t,-1.12]]]){
        path(ends.map(p=>project(p,false)));ctx.stroke();
      }
    }
    const faces=[];
    function face(vertices,fill,stroke=fill) {
      const points=vertices.map(p=>project(p));
      faces.push({points,fill,stroke,depth:points.reduce((sum,p)=>sum+p[2],0)/points.length});
    }
    function prism(bottom,top,cap,side,edge) {
      bottom.forEach((p,i)=>{
        const j=(i+1)%bottom.length;
        face([p,bottom[j],top[j],top[i]],side,edge);
      });
      face(bottom,side,edge);face(top,cap,edge);
    }
    // Faceted open hull with a continuous chine and separate bow and stern decks.
    const stations=[[-1.77,.055],[-1.59,.19],[-1.25,.29],[-.9,.32],[-.45,.33],[0,.33],[.45,.32],[.9,.30],[1.22,.245],[1.47,.16],[1.69,.075],[1.79,.008]];
    function section([x,b]) {
      return [[x,-b,.12],[x,-b*.94,-.045],[x,-b*.63,-.17],[x,0,-.22],[x,b*.63,-.17],[x,b*.94,-.045],[x,b,.12]];
    }
    stations.slice(1).forEach((s,i)=>{
      const a=section(stations[i]),b=section(s);
      const colors=['#9ab1bf','#607d90','#3e5466','#435d70','#658195','#adc0c9'];
      colors.forEach((color,j)=>face([a[j],a[j+1],b[j+1],b[j]],color));
      if(i<2 || i>=8) face([a[0],a[6],b[6],b[0]],'#c6d4d9','#a6bdc7');
      else for(const j of [0,6]){
        const inner=p=>[p[0],p[1]*.82,p[2]+.012];
        face([a[j],b[j],inner(b[j]),inner(a[j])],'#c9dce1');
      }
    });
    face(section(stations[0]),'#8da4b1');
    for(let i=0;i<2;i++){
      const x=i===0?.56:-.60;
      const corners=z=>[[-.43,-.215],[.43,-.215],[.43,.215],[-.43,.215]].map(([dx,y])=>[x+dx,y,z]);
      const level=pose[8+i];
      // Raised cutaway windows expose the whole indicated liquid column.
      const base=.005,top=.235;
      face(corners(base),'#203e51');
      if(Number.isFinite(level)&&level>0)
        prism(corners(base),corners(base+(top-base)*level),'#68dbe8','#227ca5','#56bdd5');
      prism(corners(base),corners(top),'rgba(156,219,240,.07)','rgba(119,194,215,.07)','#799eaf');
      const sign=i===0?1:-1,fold=pose[2+i]*rad;
      const hinge=sign*.53, tip=hinge+sign*.99*Math.cos(fold), z=-.18-.99*Math.sin(fold);
      for(const offset of [-.036,.036]){
        const rod=[[hinge+offset,-.04,-.14],[tip+offset,-.04,z],[tip+offset+.033,-.04,z],[hinge+offset+.033,-.04,-.14]];
        prism(rod,rod.map(([x,y,z])=>[x,y+.08,z]),hasFoils?'#dba6d7':'#687580',hasFoils?'#946298':'#53606c','#957f9d');
      }
      for(let j=0;j<2;j++){
        const side=j?1:-1,angle=pose[4+2*i+j]*rad;
        const wing=[[.12,.014],[.085,.63],[-.025,.78],[-.125,.75],[-.18,.014]].map(([dx,y])=>[tip+dx*Math.cos(angle),side*y,z+dx*Math.sin(angle)]);
        prism(wing.map(([x,y,z])=>[x,y,z-.028]),wing,hasFoils?'#ccdf48':'#76818b',hasFoils?'#798b2b':'#515c64',hasFoils?'#e5ef89':'#8c969e');
      }
    }
    faces.sort((a,b)=>a.depth-b.depth);
    ctx.lineWidth=.65;ctx.lineJoin='round';
    for(const {points,fill,stroke} of faces){
      path(points);ctx.closePath();ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle=stroke;ctx.stroke();
    }
    const [bx,by]=project([1.79,0,.12]);
    ctx.font='11px sans-serif';ctx.fillStyle='#dfebeb';ctx.fillText('艏',clamp(bx+5,5,w-20),clamp(by-5,35,h-10));
    if(moving) repaint();
  }
  return data => {
    const p=data.position||data.truth||{}, f=data.feedback||{}, b=data.ballast||{};
    hasFoils=!!f.valid;
    const levels=[0,1].map(i=>{
      const water=b.water_l?.[i], capacity=b.capacity_l?.[i];
      const valid=b.valid && Date.now()/1000-b.received_at<=2 && Number.isFinite(water) && Number.isFinite(capacity) && capacity>0;
      const fraction=valid?clamp(water/capacity,0,1):NaN;
      const el=$(i?'vessel-rear-level':'vessel-front-level');
      el.textContent=valid?`${water.toFixed(1)} L · ${Math.round(fraction*100)}%`:'—';
      el.previousElementSibling.firstElementChild.style.width=(valid?fraction*100:0)+'%';
      return fraction;
    });
    $('vessel-heading').textContent='随航向视图 · 航向 '+(Number.isFinite(p.heading_rad)?((p.heading_rad/rad%360+360)%360).toFixed(1)+'°':'—');
    target=[p.roll_rad||0,p.pitch_rad||0,f.front_fold_deg||0,f.rear_fold_deg||0,...[0,1,2,3].map(i=>f.foil_deg?.[i]||0),...levels];
    repaint();
  };
})();

function drawTrends() {
  if(!$('trend-attitude'))return;
  const seconds=Number($('trend-window').value)||60,now=state.trendRows.at(-1)?.time||0;
  const rows=state.trendRows.filter(row=>now-row.time<=seconds);
  $('trend-count').textContent=`${rows.length} samples`;
  const headingOrigin=rows.find(row=>Number.isFinite(row.heading))?.heading||0;
  plotTrend($('trend-attitude'),rows,[['横滚',r=>r.roll,'#d7ef28'],['俯仰',r=>r.pitch,'#5598ff'],['航向 Δ',r=>Number.isFinite(r.heading)?((r.heading-headingOrigin+540)%360)-180:NaN,'#f2f1e8']]);
  plotTrend($('trend-motion'),rows,[['速度',r=>r.speed,'#d7ef28'],['Down',r=>r.down,'#5598ff'],['翼浸深',r=>r.foilDepth,'#f2f1e8']]);
  plotTrend($('trend-actuators'),rows,[['前翼',r=>r.foilFront,'#d7ef28'],['后翼',r=>r.foilRear,'#5598ff'],['前连杆',r=>r.foldFront,'#e17be8'],['后连杆',r=>r.foldRear,'#54d7b2']]);
  plotTrend($('trend-ballast'),rows,[['前舱',r=>r.waterFront,'#d7ef28'],['后舱',r=>r.waterRear,'#5598ff'],['前净流',r=>r.flowFront,'#e17be8'],['后净流',r=>r.flowRear,'#54d7b2']]);
}

function plotTrend(canvas,rows,series) {
  const ratio=window.devicePixelRatio||1,w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
  canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
  const ctx=canvas.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,w,h);
  const left=36,right=8,top=7,bottom=20,plotW=w-left-right,plotH=h-top-bottom;
  ctx.strokeStyle='#26313d';ctx.lineWidth=1;
  for(let i=0;i<4;i++){const y=top+plotH*i/3;ctx.beginPath();ctx.moveTo(left,y);ctx.lineTo(w-right,y);ctx.stroke();}
  if(rows.length<2)return;
  const all=series.flatMap(([,get])=>rows.map(get)).filter(Number.isFinite);if(!all.length)return;
  let lo=Math.min(...all),hi=Math.max(...all);if(hi-lo<1e-5){const pad=Math.max(.5,Math.abs(hi)*.08);lo-=pad;hi+=pad;}
  ctx.font='8px monospace';ctx.fillStyle='#788592';ctx.fillText(num(hi,1),2,top+7);ctx.fillText(num(lo,1),2,top+plotH);
  const start=rows[0].time,end=rows.at(-1).time;
  series.forEach(([name,get,color],index)=>{ctx.strokeStyle=color;ctx.lineWidth=1.5;ctx.beginPath();let started=false;
    rows.forEach(row=>{const value=get(row);if(!Number.isFinite(value)){started=false;return;}const x=left+plotW*(row.time-start)/Math.max(1e-9,end-start),y=top+plotH*(hi-value)/(hi-lo);if(!started){ctx.moveTo(x,y);started=true;}else ctx.lineTo(x,y);});ctx.stroke();
    const lx=left+index%2*(plotW/2),ly=h-5-Math.floor(index/2)*9;ctx.fillStyle=color;ctx.fillRect(lx,ly-6,5,2);ctx.fillText(name,lx+8,ly);
  });
  ctx.fillStyle='#788592';ctx.fillText(`${num(end-start,1)} s`,Math.max(left,w-38),h-5);
}

$('trend-window')?.addEventListener('change',drawTrends);
window.addEventListener('resize',()=>{if(state.data){drawVessel(state.data);drawTrends();drawMaps();}});

function updateTuningPanel(values) {
  const keys=['cruise_speed_mps','foil_cruise_speed_mps','lookahead_m','slowdown_distance_m'];
  const ids=['tune-auv-speed','tune-foil-speed','tune-lookahead','tune-slowdown'];
  if(!values){badge($('tuning-health'),'warn','等待规划器');return;}
  badge($('tuning-health'),'good','规划器在线');
  ids.forEach((id,i)=>{const input=$(id);if(document.activeElement!==input)input.value=Number(values[keys[i]]).toFixed(i<2?1:0);});
  if($('tuning-status').textContent==='等待规划器参数')$('tuning-status').textContent='已读取运行参数';
}

function updateCameraPanel(camera) {
  const fresh=!!camera&&Date.now()/1000-camera.received_at<3;
  const img=$('camera-feed'),empty=$('camera-empty');
  const cameraStamp=Number(camera?.stamp),referenceStamp=Number(state.data?.truth?.stamp??state.data?.position?.stamp);
  const simDelta=Number.isFinite(cameraStamp)&&cameraStamp>0&&Number.isFinite(referenceStamp)&&referenceStamp>0
    ? `相机−真值 ${num(cameraStamp-referenceStamp,2)} s` : '仿真时间待同步';
  const wallAge=fresh?`${Math.max(0,Date.now()/1000-camera.received_at).toFixed(1)} s 前收到`:'';
  if(!camera){$('camera-state').textContent='等待画面';return;}
  if(!fresh){
    $('camera-state').textContent=img.dataset.loadedFrame
      ? `相机帧已过期 · 保留最后成功画面 · ${simDelta}` : '等待相机画面';
    return;
  }
  const frame=String(camera.frame_id||camera.received_at);
  if(img.dataset.failedFrame===frame){
    $('camera-state').textContent=img.dataset.loadedFrame
      ? `新帧不可用 · 保留最后成功帧 · ${simDelta}` : '相机新帧暂不可用';
    return;
  }
  const imageCurrent=img.dataset.loadedFrame===frame;
  $('camera-state').textContent=imageCurrent
    ? `${camera.width} × ${camera.height} · LIVE · ${simDelta} · 橙圈=相机帧位置 · ${wallAge}`
    : `相机帧同步中 · 保留上一成功画面 · ${simDelta}`;
  empty.classList.add('hidden');
  if(img.dataset.loadedFrame===frame||img.dataset.loadingFrame===frame)return;
  img.dataset.frame=frame;img.dataset.loadingFrame=frame;
  if(cameraFetchController)cameraFetchController.abort();
  const controller=new AbortController(),serial=++cameraRequestSerial;
  cameraFetchController=controller;
  fetch(`/api/camera.png?frame=${encodeURIComponent(frame)}`,{cache:'no-store',signal:controller.signal})
    .then(response=>{if(!response.ok)throw new Error(`HTTP ${response.status}`);return response.blob();})
    .then(blob=>new Promise((resolve,reject)=>{
      const url=URL.createObjectURL(blob),probe=new Image();
      probe.onload=()=>resolve(url);probe.onerror=()=>{URL.revokeObjectURL(url);reject(new Error('PNG 解码失败'));};probe.src=url;
    }))
    .then(url=>{
      if(serial!==cameraRequestSerial){URL.revokeObjectURL(url);return;}
      const previous=cameraObjectUrl;
      img.src=url;img.dataset.loadedFrame=frame;delete img.dataset.failedFrame;img.classList.add('visible');
      empty.classList.add('hidden');cameraObjectUrl=url;
      if(previous)URL.revokeObjectURL(previous);
    })
    .catch(error=>{
      if(error.name==='AbortError'||serial!==cameraRequestSerial)return;
      img.dataset.failedFrame=frame;
      $('camera-state').textContent=img.dataset.loadedFrame
        ? `新帧不可用 · 保留最后成功帧 · ${simDelta}` : '相机图像暂不可用';
      if(!img.dataset.loadedFrame)empty.querySelector('small').textContent='等待有效相机帧';
    })
    .finally(()=>{if(serial===cameraRequestSerial)delete img.dataset.loadingFrame;});
}

function coordBounds(canvas, guide) {
  const d=state.data||{}, valid=p=>Array.isArray(p)&&p.length>=2&&Number.isFinite(p[0])&&Number.isFinite(p[1]);
  const route=state.route.map(w=>[+w.north_m,+w.east_m]).filter(valid);
  // Waypoints define the planning scale. A stale or failed simulator sample
  // must not zoom the editor out to hundreds of kilometres.
  let points=route.slice();
  const dynamic=[...(d.path||[]),...(d.track||[]),...(d.truth_track||[]),
    ...(d.position?[[d.position.north_m,d.position.east_m]]:[]),
    ...(d.truth?[[d.truth.north_m,d.truth.east_m]]:[]),
    ...(d.camera_aligned_truth?[[d.camera_aligned_truth.north_m,d.camera_aligned_truth.east_m]]:[])].filter(valid);
  if(canvas.id==='overview-map'){
    points=points.concat(dynamic);
    const aligned=d.camera_aligned_position;
    if(aligned&&valid([aligned.north_m,aligned.east_m]))points.push([aligned.north_m,aligned.east_m]);
    if(guide)points=points.concat(guide.los.filter(valid),guide.arc.filter(valid));
  }else if(route.length){
    const rn=route.map(p=>p[0]),re=route.map(p=>p[1]);
    const span=Math.max(Math.max(...rn)-Math.min(...rn),Math.max(...re)-Math.min(...re),50);
    const margin=Math.max(100,span*.25);
    points.push(...dynamic.filter(p=>p[0]>=Math.min(...rn)-margin&&p[0]<=Math.max(...rn)+margin&&p[1]>=Math.min(...re)-margin&&p[1]<=Math.max(...re)+margin));
  }else{
    // With no planned route, use recent telemetry so old dead-reckoning drift
    // cannot dominate the live map.
    points.push(...dynamic.slice(-250));
  }
  let n0=-50,n1=50,e0=-50,e1=50;
  if(points.length){n0=Math.min(...points.map(p=>p[0]));n1=Math.max(...points.map(p=>p[0]));e0=Math.min(...points.map(p=>p[1]));e1=Math.max(...points.map(p=>p[1]));}
  const w=canvas.clientWidth,h=canvas.clientHeight,pad=Math.max(30,Math.min(44,Math.round(Math.min(w,h)*.07)));
  const plotW=Math.max(w-2*pad,1),plotH=Math.max(h-2*pad,1);
  const ns=Math.max(n1-n0,30)*1.25,es=Math.max(e1-e0,30)*1.25;
  const mpp=Math.max(ns/plotH,es/plotW),centerN=(n0+n1)/2,centerE=(e0+e1)/2;
  return boundsFromView({centerN,centerE,mpp},w,h,pad);
}
function boundsFromView(view,w,h,pad) {
  const plotW=Math.max(w-2*pad,1),plotH=Math.max(h-2*pad,1);
  const halfN=view.mpp*plotH/2,halfE=view.mpp*plotW/2;
  return {n0:view.centerN-halfN,n1:view.centerN+halfN,e0:view.centerE-halfE,
    e1:view.centerE+halfE,pad,w,h,plotW,plotH,mpp:view.mpp,
    centerN:view.centerN,centerE:view.centerE};
}
function drawMaps() { drawMap($('overview-map'));drawMap($('mission-map')); }
function drawMap(canvas) {
  if(!canvas||!canvas.clientWidth)return;
  const ctx=canvas.getContext('2d'),dpr=window.devicePixelRatio||1,w=canvas.clientWidth,h=canvas.clientHeight;
  const d=state.data||{};
  if(canvas.width!==Math.round(w*dpr))canvas.width=Math.round(w*dpr);
  if(canvas.height!==Math.round(h*dpr))canvas.height=Math.round(h*dpr);
  ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
  const guide=guidanceGeometry(d);
  const view=state.mapViews.get(canvas),fit=view?.manual?null:coordBounds(canvas,guide);
  const pad=fit?.pad??Math.max(30,Math.min(44,Math.round(Math.min(w,h)*.07)));
  const b=view?.manual?boundsFromView(view,w,h,pad):fit;
  state.mapBounds.set(canvas,b);
  const x=e=>b.pad+(e-b.e0)/Math.max(b.e1-b.e0,1e-9)*b.plotW;
  const y=n=>h-b.pad-(n-b.n0)/Math.max(b.n1-b.n0,1e-9)*b.plotH;
  const step=niceStep(85*b.mpp);
  ctx.lineWidth=1;ctx.font='9px "DM Mono", monospace';ctx.fillStyle='#64788e';ctx.strokeStyle='#1e2e40';
  const estart=Math.ceil(b.e0/step)*step,nstart=Math.ceil(b.n0/step)*step;
  for(let e=estart;e<=b.e1;e+=step){ctx.beginPath();ctx.moveTo(x(e),b.pad);ctx.lineTo(x(e),h-b.pad);ctx.stroke();ctx.fillText(`${Math.round(e)}`,x(e)+3,h-b.pad+14);}
  for(let n=nstart;n<=b.n1;n+=step){ctx.beginPath();ctx.moveTo(b.pad,y(n));ctx.lineTo(w-b.pad,y(n));ctx.stroke();ctx.fillText(`${Math.round(n)}`,3,y(n)+3);}
  ctx.fillStyle='#7790a5';ctx.fillText('E →',w-43,h-7);ctx.fillText('N ↑',5,12);
  drawLine(ctx,(d.track||[]).map(p=>[p[0],p[1]]),x,y,'#58d4cc',2.2,false);
  drawLine(ctx,(d.truth_track||[]).map(p=>[p[0],p[1]]),x,y,'#b28cff',1.8,false);
  drawLine(ctx,(d.path||[]).map(p=>[p[0],p[1]]),x,y,'#91a4b7',1.6,true);
  drawLine(ctx,state.route.map(p=>[p.north_m,p.east_m]),x,y,'#f3a75b',2,false);
  drawGuidanceOverlay(ctx,guide,x,y,b);
  state.route.forEach((wp,i)=>{const px=x(wp.east_m),py=y(wp.north_m);ctx.beginPath();ctx.fillStyle=wp.required_mode==='FOIL'?'#f3a75b':'#65b6ef';ctx.strokeStyle='#0b111b';ctx.lineWidth=2;ctx.arc(px,py,5,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.fillStyle='#d9e3ee';ctx.font='9px "DM Mono",monospace';ctx.fillText(`W${i+1}`,px+8,py-7);});
  if(d.position){const px=x(d.position.east_m),py=y(d.position.north_m);const a=d.position.heading_rad||0;ctx.save();ctx.translate(px,py);ctx.rotate(a);ctx.beginPath();ctx.moveTo(0,-9);ctx.lineTo(5,6);ctx.lineTo(0,3);ctx.lineTo(-5,6);ctx.closePath();ctx.fillStyle='#f2f5fb';ctx.shadowColor='#ffffff';ctx.shadowBlur=8;ctx.fill();ctx.restore();}
  if(d.truth && Date.now()/1000-d.truth.received_at<=1.){const px=x(d.truth.east_m),py=y(d.truth.north_m),a=d.truth.heading_rad||0;ctx.save();ctx.translate(px,py);ctx.rotate(a);ctx.beginPath();ctx.moveTo(0,-8);ctx.lineTo(5,5);ctx.lineTo(0,2);ctx.lineTo(-5,5);ctx.closePath();ctx.fillStyle='#b28cff';ctx.strokeStyle='#151b27';ctx.lineWidth=1.5;ctx.fill();ctx.stroke();ctx.restore();}
  if(d.camera_aligned_position){const px=x(d.camera_aligned_position.east_m),py=y(d.camera_aligned_position.north_m);ctx.beginPath();ctx.arc(px,py,10,0,Math.PI*2);ctx.strokeStyle='#58d4cc';ctx.lineWidth=1.5;ctx.stroke();}
  if(d.camera_aligned_truth){const px=x(d.camera_aligned_truth.east_m),py=y(d.camera_aligned_truth.north_m);ctx.beginPath();ctx.arc(px,py,7,0,Math.PI*2);ctx.strokeStyle='#ffb86b';ctx.lineWidth=2;ctx.stroke();ctx.beginPath();ctx.arc(px,py,2,0,Math.PI*2);ctx.fillStyle='#ffb86b';ctx.fill();}
  if(!d.track?.length&&!d.truth_track?.length&&!d.path?.length&&!d.position&&!d.truth&&!state.route.length){ctx.fillStyle='#64788e';ctx.font='11px sans-serif';ctx.textAlign='center';ctx.fillText('等待定位与航点数据',w/2,h/2);ctx.textAlign='left';}
  if(canvas.id==='mission-map')updateZoomLabel(b,coordBounds(canvas));
}
function drawLine(ctx,points,x,y,color,width,dash){if(points.length<2)return;ctx.beginPath();ctx.moveTo(x(points[0][1]),y(points[0][0]));for(let i=1;i<points.length;i++)ctx.lineTo(x(points[i][1]),y(points[i][0]));ctx.strokeStyle=color;ctx.lineWidth=width;ctx.setLineDash(dash?[5,5]:[]);ctx.stroke();ctx.setLineDash([]);}
function guidanceGeometry(d,now=Date.now()/1000){
  const p=d.position,g=d.guidance,t=d.controller_telemetry,td=t?.diagnostics;
  if(!p||!g?.valid||!Number.isFinite(g.course_rad)||now-(g.received_at||0)>2||now-(p.received_at||0)>2)return null;
  const length=Math.max(10,Math.min(40,d.planner_params?.lookahead_m||20));
  const origin=[p.north_m,p.east_m],los=[origin,[origin[0]+length*Math.cos(g.course_rad),origin[1]+length*Math.sin(g.course_rad)]];
  const fresh=t?.active&&now-(t.received_at||0)<2,foil=d.mode?.state==='S4',rate=foil?td?.turn_reference_rad_s:td?.turn_rate_reference_rad_s;
  const speed=Number.isFinite(td?.target_speed_mps)?td.target_speed_mps:g.target_speed_mps;
  const arc=[];
  if(fresh&&(foil||(d.mode?.state==='S2'&&td?.turn_reference_enabled))&&Number.isFinite(rate)&&Math.abs(rate)>1e-5&&speed>0){
    const heading=foil&&Number.isFinite(td?.actual_course_rad)?td.actual_course_rad:(p.heading_rad||0),duration=Math.min(40,Math.PI/3/Math.abs(rate));
    for(let i=0;i<=32;i++){const a=rate*duration*i/32;arc.push([origin[0]+speed/rate*(Math.sin(heading+a)-Math.sin(heading)),origin[1]+speed/rate*(Math.cos(heading)-Math.cos(heading+a))]);}
  }
  return {los,arc,status:d.mode?.state==='S2'&&fresh&&td?.turn_status?td.turn_status:g.detail};
}
function drawGuidanceOverlay(ctx,guide,x,y,b){
  if(!guide)return;
  drawLine(ctx,guide.los,x,y,'#ffe08a',2,true);
  drawLine(ctx,guide.arc,x,y,'#7ee5a0',2.1,true);
  const end=guide.los[1],px=x(end[1]),py=y(end[0]),angle=Math.atan2(py-y(guide.los[0][0]),px-x(guide.los[0][1]));
  ctx.save();ctx.translate(px,py);ctx.rotate(angle);ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-8,-4);ctx.lineTo(-8,4);ctx.closePath();ctx.fillStyle='#ffe08a';ctx.fill();ctx.restore();
  ctx.font='10px sans-serif';ctx.fillStyle='#ffe08a';ctx.fillText('LOS 引导',px+6,py-6);
  ctx.fillStyle='#b6cbd9';ctx.fillText(guide.status||'LOS 引导有效',b.pad,16,b.plotW);
}
function niceStep(raw){const p=Math.pow(10,Math.floor(Math.log10(raw||1))),v=raw/p;return (v<1.5?1:v<3.5?2:v<7.5?5:10)*p;}
function updateZoomLabel(bounds,fit){$('zoom-level').textContent=`${(fit.mpp/bounds.mpp).toFixed(1)}×`;}
function fitMissionMap(){const canvas=$('mission-map');if(!canvas.clientWidth)return;const fit=coordBounds(canvas);state.mapViews.set(canvas,{manual:true,centerN:fit.centerN,centerE:fit.centerE,mpp:fit.mpp});drawMap(canvas);}
function currentMissionView(){const canvas=$('mission-map'),b=state.mapBounds.get(canvas);if(!b)return null;const view=state.mapViews.get(canvas);return view?.manual?{...view}:{manual:true,centerN:b.centerN,centerE:b.centerE,mpp:b.mpp};}
function zoomMissionMap(factor,anchorX,anchorY){const canvas=$('mission-map'),view=currentMissionView();if(!view)return;const w=canvas.clientWidth,h=canvas.clientHeight,pad=Math.max(30,Math.min(44,Math.round(Math.min(w,h)*.07))),plotW=Math.max(w-2*pad,1),plotH=Math.max(h-2*pad,1);const px=anchorX??w/2,py=anchorY??h/2;const dx=px-(pad+plotW/2),dy=py-(pad+plotH/2),newMpp=Math.min(1000,Math.max(.02,view.mpp*factor));const anchorE=view.centerE+dx*view.mpp,anchorN=view.centerN-dy*view.mpp;view.centerE=anchorE-dx*newMpp;view.centerN=anchorN+dy*newMpp;view.mpp=newMpp;state.mapViews.set(canvas,view);drawMap(canvas);}
function eventMapPoint(event,canvas){const rect=canvas.getBoundingClientRect();return [event.clientX-rect.left-canvas.clientLeft,event.clientY-rect.top-canvas.clientTop];}
function mapPointerDown(event){if(event.button!==0)return;const canvas=event.currentTarget,view=currentMissionView();if(!view)return;mapDrag={id:event.pointerId,startX:event.clientX,startY:event.clientY,lastX:event.clientX,lastY:event.clientY,view,canvas,moved:false};canvas.setPointerCapture(event.pointerId);}
function mapPointerMove(event){if(!mapDrag||mapDrag.id!==event.pointerId)return;const dx=event.clientX-mapDrag.lastX,dy=event.clientY-mapDrag.lastY;mapDrag.lastX=event.clientX;mapDrag.lastY=event.clientY;if(Math.hypot(event.clientX-mapDrag.startX,event.clientY-mapDrag.startY)>3)mapDrag.moved=true;if(mapDrag.moved){mapDrag.view.centerE-=dx*mapDrag.view.mpp;mapDrag.view.centerN+=dy*mapDrag.view.mpp;state.mapViews.set(mapDrag.canvas,mapDrag.view);mapDrag.canvas.classList.add('dragging');drawMap(mapDrag.canvas);event.preventDefault();}}
function mapPointerUp(event){if(!mapDrag||mapDrag.id!==event.pointerId)return;suppressWaypointClick=mapDrag.moved;mapDrag.canvas.classList.remove('dragging');mapDrag=null;if(suppressWaypointClick)setTimeout(()=>{suppressWaypointClick=false;},0);}
let mapDrag=null,suppressWaypointClick=false;
function zoomAtPointer(event){const [px,py]=eventMapPoint(event,event.currentTarget);zoomMissionMap(event.deltaY<0?.84:1.19,px,py);}
function clickMap(event){if(suppressWaypointClick)return;const canvas=event.currentTarget,b=state.mapBounds.get(canvas);if(!b)return;const [px,py]=eventMapPoint(event,canvas);if(px<b.pad||px>b.w-b.pad||py<b.pad||py>b.h-b.pad)return;const east=b.e0+(px-b.pad)/b.plotW*(b.e1-b.e0);const north=b.n0+(b.h-b.pad-py)/b.plotH*(b.n1-b.n0);$('wp-north').value=north.toFixed(1);$('wp-east').value=east.toFixed(1);addWaypoint(north,east);}
const missionMap=$('mission-map');missionMap.addEventListener('click',clickMap);missionMap.addEventListener('pointerdown',mapPointerDown);missionMap.addEventListener('pointermove',mapPointerMove);missionMap.addEventListener('pointerup',mapPointerUp);missionMap.addEventListener('pointercancel',mapPointerUp);missionMap.addEventListener('wheel',zoomAtPointer,{passive:false});
const overviewMap=$('overview-map');
new ResizeObserver(()=>drawMap(overviewMap)).observe(overviewMap);
$('expand-track').addEventListener('click',event=>{
  const expanded=overviewMap.closest('.map-card').classList.toggle('expanded-track');
  event.currentTarget.setAttribute('aria-expanded',String(expanded));
  event.currentTarget.textContent=expanded?'收起视图':'放大视图';
});

let refreshInFlight=false;
async function refresh(manual=false){
  if(refreshInFlight)return;
  refreshInFlight=true;
  let data;
  try {
    const response=await fetch('/api/state',{cache:'no-store'});
    if(!response.ok)throw new Error(`HTTP ${response.status}`);
    data=await response.json();
  } catch(error) {
    $('conn-dot').classList.remove('online');$('conn-text').textContent='上位机服务未连接';
    $('telemetry-alert').hidden=false;
    $('telemetry-alert').textContent='上位机服务不可用。保留最后状态，正在尝试重新连接。';
    updateGuidanceReadouts();
    $('cross-track').textContent='连接中断';
    updateFlightVisual(null,false);
    if(manual)showToast(error.message,true);
    refreshInFlight=false;
    return;
  }
  $('conn-dot').classList.add('online');$('conn-text').textContent='ROS 2 已连接';
  try {
    update(data);
    if(manual)showToast('状态数据已刷新。');
  } catch(error) {
    console.error('上位机页面更新失败',error);
    $('conn-text').textContent=`数据渲染异常：${error.message}`;
    if(manual)showToast(error.message,true);
  } finally {
    refreshInFlight=false;
  }
}
function tickClock(){$('clock').textContent=new Date().toLocaleTimeString('zh-CN',{hour12:false});}
loadDraft();tickClock();setInterval(tickClock,1000);refresh();setInterval(()=>refresh(),100);
