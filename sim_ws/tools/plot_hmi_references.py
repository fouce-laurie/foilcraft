"""从三屏验证的原始接收帧和 ROS 快照复核目标航速。只读日志，不连接艇端。"""
import argparse
from collections import Counter
import json
from pathlib import Path


def read(path):
    points, refs = [], []
    nav = None
    for line in (path/'timeline.jsonl').read_text().splitlines():
        row = json.loads(line)
        t = row['mono_ns'] / 1e9
        if row['event'] == 'sample' and 'references' in row:
            refs.append((t, row['mode']['state'], (row['references'] or {}).get('target_speed_mps')))
        elif row['event'] == 'rx':
            b = bytes.fromhex(row['raw'])
            if b[1] == 0x90:
                nav = b
            elif b[1] == 0x91 and nav is not None:
                if b[2] != (nav[2] + 1) % 256:
                    raise ValueError('EB90/91 循环码不连续')
                if 1 <= b[56] <= 6:
                    points.append((t, 'S'+str(b[56]), *[None if x == 255 else x/10 for x in nav[23:27]]))
                nav = None
    return points, refs


def render(path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'Noto Sans CJK JP', 'axes.unicode_minus': False})
    points, refs = read(path)
    if not points or not refs:
        raise ValueError('缺少遥测或 ROS 参考快照')
    for mode in sorted({p[1] for p in points}):
        counts = Counter(p[2] for p in points if p[1] == mode)
        targets = {round(v, 1) for _, m, v in refs if m == mode and v is not None}
        print(mode, 'B24', dict(counts), 'ROS', sorted(targets))
    origin = points[0][0]
    fig, ax = plt.subplots(figsize=(11, 4.4), dpi=150)
    fig.subplots_adjust(left=.073, right=.975, top=.76, bottom=.22)
    prev = None
    for t, mode, *_ in points:
        if mode != prev and mode in ('S2', 'S3', 'S4', 'S5'):
            ax.axvline(t-origin, color='#b7c6d3', lw=.85)
            ax.text(t-origin+1, 6.05, {'S2':'S2','S3':'S3 起滑','S4':'S4 水翼','S5':'S5 回收'}[mode],
                    fontsize=10, color='#324964')
        prev = mode
    ax.plot([p[0]-origin for p in points], [p[3] for p in points], color='#167c88',
            lw=2.2, label='B25 实际纵向速度')
    ax.step([p[0]-origin for p in points], [p[2] for p in points], where='post',
            color='#e26a34', lw=1.9, label='B24 回传目标')
    ax.scatter([t-origin for t, _, _ in refs[::6]], [v for _, _, v in refs[::6]], s=16,
               facecolor='white', edgecolor='#283d65', zorder=4, label='ROS 控制器参考采样')
    ax.set(xlim=(0,points[-1][0]-origin), ylim=(-.2,6.6), ylabel='航速 (m/s)', xlabel='接收时间 (s)')
    ax.set_axisbelow(True)
    ax.grid(axis='y', color='#e2e9ed')
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0, colors='#41546a')
    fig.text(.07,.88,'V15 仿真航速与 V1.1 回传值',fontsize=16,weight='bold',color='#1b334e')
    ax.legend(loc='lower right', bbox_to_anchor=(1,1.08), frameon=False, ncol=3)
    fig.text(.07,.036,'时间从首组有效模态帧起算。目标缺失时断线。S5 为零推力滑行，没有独立速度目标。',color='#52657b',fontsize=10)
    fig.savefig(path/'speed.png')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    render(parser.parse_args().folder)
