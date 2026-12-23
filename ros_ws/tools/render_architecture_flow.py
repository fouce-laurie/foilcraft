"""Render slide-sized, deliberately simplified architecture and mission SVGs."""

from pathlib import Path
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parents[2] / 'docs'
BLUE = '#2871b8'
GREEN = '#168a73'
ORANGE = '#bd6a23'
GREY = '#728096'
RED = '#b84d51'
INK = '#203044'


def label(x, y, value, size=20, color=INK, weight=400, anchor='middle'):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">'
            f'{escape(value)}</text>')


def card(x, y, w, h, title, detail, fill, stroke):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" '
             f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>',
             label(x + w / 2, y + 47, title, 23, INK, 650)]
    for i, line in enumerate(detail):
        parts.append(label(x + w / 2, y + 78 + i * 26, line, 16, '#526275'))
    return '\n'.join(parts)


def arrow(points, color=BLUE, dashed=False, width=3, name=''):
    coords = ' '.join(f'{x},{y}' for x, y in points)
    dash = 'stroke-dasharray="9 7"' if dashed else ''
    result = (f'<polyline points="{coords}" fill="none" stroke="{color}" '
              f'stroke-width="{width}" stroke-linejoin="round" '
              f'stroke-linecap="round" {dash} marker-end="url(#{"a" + color[1:]})"/>')
    return result + (f'<!-- {escape(name)} -->' if name else '')


def svg(title, subtitle, body):
    markers = '\n'.join(
        f'<marker id="a{c[1:]}" viewBox="0 0 12 12" refX="10" refY="6" '
        f'markerWidth="9" markerHeight="9" orient="auto">'
        f'<path d="M 1 1 L 11 6 L 1 11 z" fill="{c}"/></marker>'
        for c in (BLUE, GREEN, ORANGE, GREY, RED)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="900" viewBox="0 0 1800 900">
  <defs>{markers}</defs>
  <style>text {{ font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; }}</style>
  <rect width="1800" height="900" fill="#f8fafc"/>
  {label(72, 66, title, 36, INK, 700, 'start')}
  {label(72, 103, subtitle, 18, '#637185', 400, 'start')}
  {body}
</svg>'''


def overview():
    parts = []
    parts += [
        '<rect x="42" y="145" width="1716" height="185" rx="24" fill="#fffaf2"/>',
        '<rect x="42" y="530" width="1716" height="185" rx="24" fill="#f3f8fc"/>',
        label(67, 177, '任务、模态与安全', 18, ORANGE, 650, 'start'),
        label(67, 562, '设备、导航与执行', 18, BLUE, 650, 'start'),
    ]
    # Draw routing before nodes, so every line terminates cleanly at a card edge.
    parts += [
        arrow([(295, 247), (342, 247)], ORANGE, dashed=True, name='无线地面任务待接入'),
        arrow([(602, 247), (649, 247)], ORANGE, name='任务注册'),
        arrow([(909, 247), (956, 247)], ORANGE, name='模态意图'),
        arrow([(1278, 247), (1217, 247)], RED, dashed=True, name='真实故障判据待接入'),
        arrow([(295, 632), (342, 632)], BLUE, dashed=True, name='设备数据待接入；相机已接 USB'),
        arrow([(602, 632), (649, 632)], BLUE, name='NED导航'),
        arrow([(909, 632), (956, 632)], GREEN, dashed=True, name='真实位姿适配待实现'),
        arrow([(1216, 632), (1263, 632)], GREEN, name='当前路径'),
        arrow([(1555, 632), (1602, 632)], RED, dashed=True, name='MCU目标尚未发布'),
        arrow([(779, 530), (779, 330)], BLUE, dashed=True, name='真实世界系位姿待接入'),
        arrow([(828, 330), (828, 418), (1086, 418), (1086, 530)], ORANGE, name='当前航点'),
        arrow([(1135, 330), (1135, 458), (1398, 458), (1398, 530)], ORANGE, name='模态和转换请求'),
        arrow([(779, 145), (779, 130), (472, 130), (472, 145)], GREY, name='注册回执'),
    ]
    top = [
        (50, '地面站', ['LoRa／卫星任务入口'], '#fff3df', '#e4aa65'),
        (357, '地面链路网关', ['任务注册／精选遥测'], '#fff3df', '#e4aa65'),
        (664, '任务管理', ['唯一任务与航点索引'], '#fff3df', '#e4aa65'),
        (971, '主状态机', ['S1–S6 模态授权'], '#fff3df', '#e4aa65'),
        (1278, '安全与诊断（2）', ['故障事件／状态记录'], '#fff3df', '#e4aa65'),
    ]
    bottom = [
        (50, '组合惯导／MCU／相机', ['设备原始输入'], '#eaf3ff', '#9bc2eb'),
        (357, '设备接入（4）', ['UDP 网关／USB 采集'], '#eaf3ff', '#9bc2eb'),
        (664, '导航状态（3）', ['NED 坐标与艇体状态'], '#eaf3ff', '#9bc2eb'),
        (971, '航段参考', ['path_planner · 当前两点'], '#eaf7ef', '#94cfa8'),
        (1278, '运动控制', ['motion_controller · 待实现'], '#eaf7ef', '#94cfa8'),
        (1617, 'MCU', ['本地闭环'], '#fceeee', '#e5aaaa'),
    ]
    for x, title, lines, fill, stroke in top:
        parts.append(card(x, 190, 245 if x < 1278 else 277, 112, title, lines, fill, stroke))
    for x, title, lines, fill, stroke in bottom:
        width = 245 if x < 1278 else 277 if x == 1278 else 133
        parts.append(card(x, 575, width, 112, title, lines, fill, stroke))
    parts += [
        label(55, 778, '读图：橙色＝任务／授权　蓝色＝设备／状态　绿色＝参考路径　虚线＝接口或真实数据尚未接通', 18, '#536274', 400, 'start'),
        label(55, 818, '14 个节点分布：device_io 4 ＋ navigation 3 ＋ mission 2 ＋ control 2 ＋ onboard_system 3。图仅保留主链路。', 18, '#536274', 400, 'start'),
    ]
    return svg('机载 ROS 2 信息流｜汇报总览', '先看任务如何进入，再看状态如何支撑，最后看目标如何交给 MCU。', '\n'.join(parts))


def task_flow():
    parts = [
        '<rect x="45" y="170" width="1710" height="530" rx="26" fill="#fff" stroke="#e2e8f0" stroke-width="2"/>',
        label(74, 216, '一次航点任务的执行顺序', 22, '#536274', 650, 'start'),
    ]
    cards = [
        (78, 255, '① 接收并校验', ['任务 ID／NED 航点', '忙碌时拒绝新任务']),
        (408, 255, '② 等待主状态', ['任务给出模态意图', 'S2 AUV／S4 水翼']),
        (738, 255, '③ 发布当前航点', ['当前两点参考路径', 'PlanLeg.srv 尚未实现']),
        (1068, 255, '④ 计算控制目标', ['控制算法尚未实现', '不能输出有效 MCU 目标']),
        (1398, 255, '⑤ MCU 执行与回报', ['UDP 与设备反馈待接入', '电调闭环留在 MCU']),
    ]
    for x, y, title, detail in cards:
        fill = '#eaf3ff' if x < 1068 else '#fff1e9'
        stroke = '#9bc2eb' if x < 1068 else '#e9b291'
        parts.append(card(x, y, 295, 135, title, detail, fill, stroke))
    for x in (373, 703, 1033, 1363):
        parts.append(arrow([(x, 323), (x + 34, 323)], GREEN if x < 1033 else RED, dashed=x >= 1033))
    parts += [
        arrow([(1538, 390), (1538, 485), (1190, 485)], GREY, dashed=True),
        label(1360, 467, '真实反馈后才确认步骤完成', 17, GREY),
        arrow([(1190, 485), (1190, 640), (555, 640), (555, 390)], ORANGE),
        label(855, 624, '到达航点 → 下一点／下一模态', 17, ORANGE),
        arrow([(225, 390), (225, 506)], ORANGE),
        card(78, 506, 295, 105, '注册回执', ['接受／拒绝原因'], '#fff3df', '#e4aa65'),
        card(1398, 506, 295, 105, '任意阶段：故障处理', ['真实故障 → S6；普通航行暂停'], '#fceeee', '#e5aaaa'),
        label(74, 753, '实线：当前已有的任务逻辑或接口　｜　虚线：真实控制、设备反馈与 UDP 尚未接通', 19, '#536274', 400, 'start'),
        label(74, 795, '目标流程：规划服务返回 AUV 对正 → 转模态 → 水翼航行等步骤；当前代码仅有两点路径。', 19, '#536274', 400, 'start'),
    ]
    return svg('航点任务执行｜从注册到反馈', '任务管理器推进航点；主状态机只负责授权，MCU 负责本地闭环。', '\n'.join(parts))


def main():
    (DOCS / 'ROS2信息流_总览.svg').write_text(overview())
    (DOCS / 'ROS2信息流_任务执行.svg').write_text(task_flow())
    # PNG 便于直接插入幻灯片；只有 SVG 是必需输出。
    try:
        import cairo
        import gi
        gi.require_version('Rsvg', '2.0')
        from gi.repository import Rsvg
    except ImportError:
        print('rendered two SVG diagrams (PNG renderer unavailable)')
        return
    for name in ('ROS2信息流_总览', 'ROS2信息流_任务执行'):
        handle = Rsvg.Handle.new_from_file(str(DOCS / (name + '.svg')))
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1800, 900)
        handle.render_cairo(cairo.Context(surface))
        surface.write_to_png(str(DOCS / (name + '.png')))
    print('rendered two slide-sized SVG and PNG diagrams')


if __name__ == '__main__':
    main()
