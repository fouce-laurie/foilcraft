/* Run with Node.js: node ros_ws/tests/test_ground_station_ui.cjs [optional app.js path].
 * Uses the full refresh/update code with simulated API and minimal DOM, no ROS or browser. */
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const path = require('node:path');
const app = process.argv[2] ?? path.join(__dirname, '../src/ground_station_web/web/app.js');
const src = fs.readFileSync(app, 'utf8'), get = new Map();
function elem(){return {textContent:'',style:{setProperty(){}},classList:{add(){},remove(){},toggle(){}},dataset:{},children:[],clientWidth:0,clientHeight:0,
 get lastElementChild(){return this.children.at(-1);},get firstElementChild(){return elem();},get previousElementSibling(){return elem();},addEventListener(){},setAttribute(){},querySelector(s){return s==='progress'?this.children.find(e=>e.tag==='progress'):elem();},
 append(...e){this.children.push(...e);},getContext(){return {};} };}
const now=Date.now()/1000;
const base={foil_available:true,mode:{state:'S4'},mission:{mission_id:'sim',phase:'T4',current_index:1,total_waypoints:2},
 position:{north_m:0,east_m:null,down_m:0,received_at:now},guidance:{valid:true,received_at:now,distance_to_waypoint_m:10,cross_track_error_m:0,course_rad:null,target_down_m:0,target_speed_mps:5.5},foil_depth:{received_at:now,target_m:0}};
let frame=base;
const errors=[];
const ctx=vm.createContext({document:{getElementById(id){if(!get.has(id))get.set(id,elem());return get.get(id);},querySelectorAll(){return[];},createElement(tag){return {...elem(),tag,get lastElementChild(){return this.children.at(-1);}};}},window:{addEventListener(){}},ResizeObserver:class{observe(){}},requestAnimationFrame:()=>1,setInterval(){},localStorage:{getItem(){return null;}},console:{error(...e){errors.push(e);}},fetch:async()=>{if(frame===null)throw Error('mock disconnect');return {ok:true,json:async()=>frame};}});
const run=(cmd)=>vm.runInContext(cmd,ctx);
const val=id=>get.get(id).textContent;
(async()=>{run(src);await new Promise(resolve=>setImmediate(resolve));
 assert.deepEqual(errors,[]);
 assert.equal(val('cross-track'),'0.00 m');assert.equal(val('course-ref'),'—');assert.equal(val('east'),'—');
 assert.equal(val('wp-progress'),'目标航点 2 / 2');
 frame={...base,guidance:{...base.guidance,received_at:now-3},foil_depth:{...base.foil_depth,received_at:now-2}};
 await run('refresh()');assert.equal(val('cross-track'),'数据过期');assert.equal(val('target-speed'),'—');assert.equal(val('foil-setpoint'),'—');assert.equal(val('conn-text'),'ROS 导航在线');
 frame={...base,guidance:{...base.guidance,valid:false},mission:{...base.mission,current_index:2,phase:'T6'}};
 await run('refresh()');assert.equal(val('cross-track'),'引导无效');assert.equal(val('wp-progress'),'航点已到达 2 / 2');
 frame={...base,guidance:{...base.guidance,cross_track_error_m:-82.6,distance_to_waypoint_m:102.6},mission:{...base.mission,current_index:2,phase:'T6'}};
 await run('refresh()');assert.equal(val('cross-track'),'非航点跟踪');assert.equal(val('distance'),'—');assert.equal(val('target-speed'),'5.5');
 frame=null;
 await run('refresh()');assert.equal(val('cross-track'),'连接中断');assert.match(val('telemetry-alert'),/重新连接/);
 frame=base;
 await run('refresh()');assert.equal(val('cross-track'),'0.00 m');assert.equal(val('telemetry-alert').includes('重新连接'),true);
 assert.equal(get.get('telemetry-alert').hidden,true);assert.deepEqual(errors,[]);
 console.log('Ground-station replay passed: missing/zero, stale, invalid, waypoint/loiter, disconnect/reconnect');
 })().catch(e=>{console.error(e);process.exitCode=1;});
