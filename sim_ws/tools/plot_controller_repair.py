#!/usr/bin/env python3
"""Render measured original-V14 acceptance evidence; never alter telemetry."""
import argparse
import json
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR', '/tmp/foilcraft-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('suite', type=Path)
parser.add_argument('full_route', type=Path)
args = parser.parse_args()
plt.rcParams.update({'font.family': ['Noto Sans CJK JP', 'DejaVu Sans'],
                     'axes.unicode_minus': False, 'font.size': 10})


def read(folder):
    return [json.loads(line) for line in (folder/'telemetry.jsonl').read_text().splitlines()]


def route(ax, folder, title, flying=False):
    rows = read(folder)
    if flying:
        rows = [r for r in rows if r['ros']['mode']['state'] in ('S3', 'S4')]
    points = json.loads((folder/'mission.json').read_text())['waypoints']
    ax.plot([r['state'][0] for r in rows], [r['state'][1] for r in rows],
            color='#168d98', linewidth=2, label='实测航迹')
    ax.plot([0]+[p['north_m'] for p in points], [0]+[p['east_m'] for p in points],
            'o--', color='#bd8c2e', label='任务航段与航点', markersize=5)
    ax.set(xlabel='North / m', ylabel='East / m', title=title)
    ax.legend(fontsize=9)
    ax.grid(alpha=.2)


fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), constrained_layout=True)
route(axes[0, 0], args.suite/'02_baseline_auv_waypoints', 'AUV 非共线航点')
route(axes[0, 1], args.full_route/'01_baseline_takeoff', '自然起滑后的水翼转弯轨迹', True)
axes[0, 1].set_xlim(450, 880)
axes[0, 1].set_ylim(-5, 50)
rows = read(args.suite/'01_baseline_takeoff')
times = np.array([r['time'] for r in rows])
ax = axes[1, 0]
colors = {'S3': '#ddd4ef', 'S4': '#c9e8e9', 'S5': '#f2dfbc', 'S2': '#d4e9cc'}
start = 0
for index in range(1, len(rows)+1):
    if index == len(rows) or rows[index]['ros']['mode']['state'] != rows[start]['ros']['mode']['state']:
        mode = rows[start]['ros']['mode']['state']
        end = min(index, len(rows)-1)
        ax.axvspan(times[start], times[end], color=colors.get(mode, '#eee'), alpha=.7)
        if times[end]-times[start] > 3:
            ax.text((times[start]+times[end])/2, 1.19, mode, ha='center', fontsize=9)
        start = index
ax.plot(times, [r['state'][2] for r in rows], color='#168d98', linewidth=2, label='艇体深度')
ax.set(xlabel='仿真时间 / s', ylabel='NED 深度 / m', title='完整模态转换与真实被动进水', ylim=(-.85, 1.3))
water_ax = ax.twinx()
capacity = json.loads((args.suite/'01_baseline_takeoff/initial_session.json').read_text())['parameters']['flood']['capacity_m3']
water_ax.plot(times, [100*r['state'][12]/capacity for r in rows], color='#8c724f', ls='--', label='实测舱水量')
water_ax.set(ylabel='舱水 / %', ylim=(-5, 110))
ax.legend(loc='lower left', fontsize=9)
water_ax.legend(loc='lower right', fontsize=9)
ax.grid(alpha=.2)
rows = read(args.suite/'06_disturbed_foil_waypoints')
result = json.loads((args.suite/'06_disturbed_foil_waypoints/result.json').read_text())
ax = axes[1, 1]
ax.plot([r['time'] for r in rows], [(r['ros'].get('guidance') or {}).get('cross_track_error_m', float('nan')) for r in rows], color='#168d98', linewidth=2, label='实测横向误差')
ax.axhline(3, ls=':', color='#ac5559', label='±3 m 验收界限')
ax.axhline(-3, ls=':', color='#ac5559')
for event in result['events']:
    ax.axvline(event['time'], ls='--', color='#8d73ad', label='原固定时刻扰动')
ax.set(xlabel='仿真时间 / s', ylabel='横向误差 / m', title='水翼扰动航点跟踪')
ax.legend(fontsize=9)
ax.grid(alpha=.2)
fig.suptitle('FOILCRAFT 原 V14 闭环控制实测 · 2026-11-19', fontsize=16)
fig.savefig(args.suite/'controller_repair_overview.png', dpi=160)
plt.close(fig)
print(args.suite/'controller_repair_overview.png')
