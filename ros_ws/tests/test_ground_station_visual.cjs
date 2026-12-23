const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const path=require('node:path');
const src=fs.readFileSync(process.argv[2]||path.join(__dirname,'../src/ground_station_web/web/app.js'),'utf8');
const block=src.slice(src.indexOf('const visualTelemetryClock='),src.indexOf('function update(stateData)'));
const els=new Map();
const get=(id)=>{if(!els.has(id))els.set(id,{textContent:'', dataset:{}, attributes:{}, style:{setProperty(k,v){this[k]=v;}},setAttribute(k,v){this.attributes[k]=v;},removeAttribute(k){delete this.attributes[k];}});return els.get(id);};
const c=vm.createContext({$:get, modeNames:{S4:'水翼模态'}, num:(v,n)=>Number.isFinite(v)?v.toFixed(n):'—'});
vm.runInContext(block+'\nObject.assign(globalThis,{visualSnapshot,updateFlightVisual});',c);
const near=(stamp=151, now=100)=>({
 mode:{state:'S4'},simulation:{running:true,ros_enabled:true,received_at:now},
 position:{frame_id:'map_ned',stamp,received_at:now,down_m:-.75,roll_rad:.12},
 quality:{valid:true,velocity_fresh:true,stamp},
 velocity:{stamp,north_mps:4.82,speed_mps:5.12},
 controller_telemetry:{active:true,mode:'S4',stamp,received_at:now,diagnostics:{
   target_surfaces_deg:[-.9,.3,0,-2], target_rpm:3287, main_rudder_deg:0, target_speed_mps:5.5, target_down_m:-.8,
   course_reference_rad:4,actual_course_rad:-3.12,bank_reference_rad:.16,desired_acceleration:[0],achieved_acceleration:[.031]
 }},
 feedback:{valid:true,command_fresh:true,stamp,foil_deg:[-1,.18,null,-2.1],rudder_deg:0,propeller_rpm:0,fixed_propeller_rpm:3231}
});
const clock={stamp:null,observedAt:null};
const baseline=near();
const a=c.visualSnapshot(baseline,100,clock,true);
assert.equal(a.source,'仿真遥测');
assert.equal(a.channels.fold[1],0);
assert.equal(a.channels.fixed[0],undefined);
assert.equal(a.channels.rp[1],null);
assert.equal(a.channels.surge[1],4.82); // do not substitute vector norm
assert.ok(a.channels.course.every(k=>k>=-180&&k<=180));
assert.equal(a.channels.heave[0],0);
assert.equal(a.channels.rudder[0],0);
assert.equal(a.feedbackStamp,151);
const stalled=near(151.03,101.1);stalled.feedback.stamp=151;
assert.equal(c.visualSnapshot(stalled,101.1,clock,true).feedbackStamp,undefined);
const stale=near(154,102);stale.feedback.stamp=151;
assert.equal(c.visualSnapshot(stale,102,clock,true).feedbackText,'过期 / 时标未确认');
const good=near(154,102);
assert.equal(c.visualSnapshot(good,102,clock,true).feedbackStamp,154);
const skew=near(154.35,102.35);skew.controller_telemetry.stamp=154;
assert.equal(c.visualSnapshot(skew,102.35,clock,true).channels.depth[1],undefined);
const reset=near(12,102.5);assert.equal(c.visualSnapshot(reset,102.5,clock,true).feedbackStamp,12);
const invalid=near(12.02,102.6);invalid.feedback.valid=false;
assert.equal(c.visualSnapshot(invalid,102.6,clock,true).channels.rudder[1],undefined);
const paused=near(12,102.7);paused.simulation.running=false;
assert.equal(c.visualSnapshot(paused,102.7,clock,true).source,'仿真已暂停');
assert.equal(c.visualSnapshot(paused,102.7,clock,true).channels.fold[0],undefined);
const dead=c.visualSnapshot(near(),100,clock,false);
assert.equal(dead.source,'连接中断');assert.equal(dead.channels.fold[1],undefined);
const other=near();other.mode.state='S2';delete other.simulation;
assert.equal(c.visualSnapshot(other,100,{stamp:null,observedAt:null}).source,'ROS 遥测（来源未确认）');
assert.equal(c.visualSnapshot(other,100,{stamp:null,observedAt:null}).channels.fold[0],undefined);
assert.equal(c.visualSnapshot(other,100,{stamp:null,observedAt:null}).channels.fold[1],0);
c.updateFlightVisual(baseline,true,100);
assert.equal(get('av-fold-real').textContent,'0 rpm');
assert.equal(get('av-rp-real').textContent,'—');
assert.equal(get('av-rp-real-glyph').attributes.hidden,'');
assert.equal(get('av-rudder-real-glyph').attributes.hidden,undefined);
c.updateFlightVisual(null,false,101);
assert.equal(get('av-fold-real').textContent,'—');
assert.equal(get('av-fold-real-glyph').attributes.hidden,'');
console.log('Visual overview passed: source honesty, zero vs missing, stale header, clock reset, mode, pause/disconnect, gauges and DOM.');
