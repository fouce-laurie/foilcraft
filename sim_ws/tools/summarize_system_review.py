#!/usr/bin/env python3
"""Report actual whole-mission evidence, failed candidates and compute budget."""
import csv,hashlib,json,os
from pathlib import Path
import numpy as np
os.environ.setdefault('MPLCONFIGDIR','/tmp/foilcraft-review-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'sim_ws/verification/20261124_system_review';OUT.mkdir(parents=True,exist_ok=True)
FULL=ROOT/'sim_ws/verification/20261124_recovery/quarter_reserve_full_route/01_baseline_takeoff'
AUV=ROOT/'sim_ws/verification/20261124_auv_budgeted/02_baseline_auv_waypoints'
BASE=ROOT/'sim_ws/verification/20261120_web_full_route/run/01_baseline_takeoff'
def read(p):return [json.loads(l) for l in (p/'telemetry.jsonl').open()]
a=read(FULL);b=read(BASE);uv=read(AUV)
result=json.loads((FULL/'result.json').read_text());ar=json.loads((AUV/'result.json').read_text())
def mode(r):return (r['ros'].get('mode') or {}).get('state')
def array(rows,index):return np.array([r['state'][index] for r in rows])
def event(rows,name):return next((r['time'] for r in rows if mode(r)==name),None)
exitrows=[r for r in a if mode(r)=='S5'];end=a[-1];f=end['ros']['feedback'];folds=[f['front_fold_deg'],f['rear_fold_deg']]
cap=json.loads((FULL/'initial_session.json').read_text())['parameters']['flood']['capacity_m3']
manifest=json.loads((FULL.parent/'source_manifest.json').read_text());changed=[p for p,h in manifest.items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
ts={r['ros']['controller_telemetry']['stamp']:r['ros']['controller_telemetry'] for r in uv if r['ros'].get('controller_telemetry')}
tele=list(ts.values());active=[d for d in tele if d['active']];last=tele[-1]
summary=dict(scope='Original V14 + ROS; zero current; web-default initial state; two noncollinear FOIL waypoints and actual recovery. Not hardware acceptance.',
    outcome=result['outcome'],auv_outcome=ar['outcome'],s4_entry_s=event(a,'S4'),s5_entry_s=event(a,'S5'),s2_return_s=event(a,'S2'),last_time_s=end['time'],final_measured_folds_deg=folds,
    s4_max_cross_track_m=max(abs(r['ros']['guidance']['cross_track_error_m']) for r in a if mode(r)=='S4' and (r['ros'].get('guidance') or {}).get('valid')),
    s5_max_depth_m=max(r['state'][2] for r in exitrows),s5_max_attitude_deg=max(max(abs(v) for v in r['state'][3:5])*180/np.pi for r in exitrows),
    terminal_water_fraction=end['state'][12]/cap,terminal_speed_mps=end['state'][6],
    auv_cycles=last['cycles'],auv_overruns=last['overruns'],auv_budget_ms=last['budget_ms'],auv_sampled_cycle_median_ms=float(np.median([d['cycle_ms'] for d in active])),auv_sampled_cycle_p95_ms=float(np.percentile([d['cycle_ms'] for d in active],95)),
    auv_max_cross_track_m=max(abs(r['ros']['guidance']['cross_track_error_m']) for r in uv if (r['ros'].get('guidance') or {}).get('valid')),
    source_fingerprint_matches=not changed,changed_sources=changed)
summary['passed']=bool(result['outcome']=='mission_finished' and ar['outcome']=='mission_finished' and mode(end)=='S2' and max(folds)<1. and summary['terminal_water_fraction']>=.99 and summary['s5_max_depth_m']<2 and summary['s5_max_attitude_deg']<20 and summary['s4_max_cross_track_m']<3 and not changed)
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
with (OUT/'trajectory.csv').open('w',newline='') as file:
    writer=csv.writer(file);writer.writerow(['model_time_s','mode','north_m','east_m','depth_m','u_mps','roll_deg','pitch_deg','water_fraction','fold_front_deg','fold_rear_deg','target_speed_mps'])
    for r in a:
        diag=(r['ros'].get('controller_telemetry') or {}).get('diagnostics') or {};fb=r['ros'].get('feedback') or {}
        writer.writerow([r['time'],mode(r),*r['state'][:3],r['state'][6],*np.rad2deg(r['state'][3:5]),r['state'][12]/cap,fb.get('front_fold_deg'),fb.get('rear_fold_deg'),diag.get('target_speed_mps')])
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').get_name();plt.rcParams.update({'font.family':font,'axes.unicode_minus':False,'font.size':10})
fig,axes=plt.subplots(3,2,figsize=(13,11),constrained_layout=True)
ax=axes[0,0]
for name,rows,color in [('旧回收基线',b,'#8c939a'),('本轮完整任务',a,'#137d98')]:ax.plot(array(rows,1),array(rows,0),label=name,color=color,lw=1.5)
ax.scatter([0,40],[650,850],marker='*',s=90,color='#e39d24',label='水翼航点');ax.set(xlabel='东 E / m',ylabel='北 N / m',title='实际航迹（包括回收继续航行）');ax.legend(fontsize=8)
for name,rows,color in [('旧回收基线',b,'#8c939a'),('本轮减速回收',a,'#137d98')]:
    start=event(rows,'S5');rows=[r for r in rows if r['time']>=start];t=np.array([r['time']-start for r in rows])
    axes[0,1].plot(t,array(rows,2),label=name,color=color)
    axes[1,0].plot(t,array(rows,6),label=name,color=color)
    axes[1,1].plot(t,array(rows,12)/cap*100,label=name,color=color)
    axes[2,0].plot(t,[r['ros']['feedback']['front_fold_deg'] for r in rows],label=name,color=color)
for ax,title,ylabel in [(axes[0,1],'回收深度','NED 深度 / m'),(axes[1,0],'回收实测速度','u / m/s'),(axes[1,1],'实测进水','容量百分比 / %'),(axes[2,0],'实测收翼','前折翼角 / °')]:
    ax.set(xlabel='进入 S5 后 / s',ylabel=ylabel,title=title);ax.legend(fontsize=8)
axes[0,1].axhline(0,color='#b0bac0',ls=':',lw=1)
ax=axes[2,1];t=np.array([d['stamp']-1 for d in active]);ax.plot(t,[d['cycle_ms'] for d in active],color='#137d98',lw=.8,label='AUV 计算耗时');ax.axhline(last['budget_ms'],color='#b45240',ls='--',label='25 Hz 预算 40 ms');ax.set(xlabel='AUV 模型时间 / s',ylabel='计算耗时 / ms',title=f"AUV 两航点：{last['overruns']} / {last['cycles']} 周期超预算");ax.legend(fontsize=8)
for ax in axes.flat:ax.grid(alpha=.2)
fig.suptitle('零流完整任务与回收对比：原 V14 ＋ ROS 2 仿真记录',fontsize=16)
fig.savefig(OUT/'system_review.png',dpi=160);plt.close(fig)
(OUT/'web_sources.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'ros_ws/src/ground_station_web/web').glob('*') if p.is_file()},indent=2))
print(json.dumps(summary,ensure_ascii=False,indent=2))
