#!/usr/bin/env python3
"""Plot archived and new ORIGINAL-V14 ROS foil tests without merging verdicts."""
import os,json,math,argparse
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/foilcraft-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--new',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=Path(__file__).resolve().parents[2]
old=root/'sim_ws/verification/20261119_current_robustness/cross_e020_valid/06_disturbed_foil_waypoints';new=a.new/'06_disturbed_foil_waypoints'
sets=[]
for path,label,color in [(old,'Previous inverse control','#b54a53'),(new,'Cascade PI + load observer','#187a9b')]:
 rows=[json.loads(l) for l in (path/'telemetry.jsonl').open()];event=json.load(open(path/'result.json'))['events'][0]['time'];sets.append((rows,label,color,event))
fig,axes=plt.subplots(3,2,figsize=(12,10),layout='constrained')
for rows,label,c,event in sets:
 t=[r['time'] for r in rows];axes[0,0].plot([r['state'][0] for r in rows],[r['state'][1] for r in rows],label=label,color=c)
 axes[0,1].plot(t,[r['ros'].get('guidance',{}).get('cross_track_error_m',float('nan')) for r in rows],color=c,label=label)
 axes[1,0].plot(t,[math.degrees(r['state'][3]) for r in rows],color=c,label=label)
 axes[1,1].plot(t,[math.degrees(r['state'][4]) for r in rows],color=c,label=label)
 axes[2,0].plot(t,[(r['ros'].get('foil_depth') or {}).get('front_m',float('nan')) for r in rows],color=c,label=label+' front')
 axes[2,0].plot(t,[(r['ros'].get('foil_depth') or {}).get('rear_m',float('nan')) for r in rows],color=c,ls='--',label=label+' rear')
 axes[2,1].plot(t,[r['state'][6] for r in rows],color=c,label=label)
 for ax in axes.flat:
  if ax is not axes[0,0]:ax.axvline(event,color=c,ls=':',lw=.7)
axes[0,0].plot([0,150,300],[0,0,40],'k--',lw=1,label='Task route');axes[0,0].set(xlabel='North / m',ylabel='East / m',title='Independent ROS tests: east current 0.2 m/s')
axes[0,1].axhline(3,c='gray',ls='--');axes[0,1].axhline(-3,c='gray',ls='--');axes[0,1].set(ylabel='Cross-track / m',title='Tracking (3 m criterion)')
axes[1,0].set(ylabel='Roll / deg',title='Roll');axes[1,1].set(ylabel='Pitch / deg',title='Pitch')
axes[2,0].axhspan(.1,.3,alpha=.1,color='green');axes[2,0].set(ylabel='Foil centre depth / m',title='Measured immersion')
axes[2,1].axhspan(9,11,alpha=.1,color='green');axes[2,1].set(ylabel='Forward speed / m/s',title='Speed')
for ax in axes.flat:ax.grid(alpha=.2);ax.legend(fontsize=7)
for ax in axes.flat:
 if ax is not axes[0,0]:ax.set_xlabel('Simulation time / s')
a.output.parent.mkdir(exist_ok=True,parents=True);fig.savefig(a.output,dpi=160);print(a.output)
