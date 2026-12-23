"""第一屏外围标注。动件锚点使用 GLB 命名节点的局部坐标，舱段使用艇体坐标。"""
from dataclasses import dataclass

from PySide6.QtCore import QLineF, QPointF, QRectF


@dataclass(frozen=True)
class Callout:
    key: str
    caption: str
    edge: str
    offset: float
    width: int
    node: str
    point: tuple
    bitmap: tuple
    svg: tuple


# 前九个项目的顺序也是已有整组遥测接口的顺序。翼面端点取自对应网格，避免共用翼根。
CALLOUTS = (
    Callout('forward_wave', '前部波高', 'left', .56, 82, '', (0, -.10, 1.63), (447,419), (65,248)),
    Callout('aft_wave', '后部波高', 'right', .37, 82, '', (0, -.04, -1.60), (1122,409), (772,248)),
    Callout('forward_electric', '前舱电流／功率', 'top', .33, 148, '', (0, .12, .68), (606,405), (236,229)),
    Callout('aft_electric', '后舱电流／功率', 'top', .66, 148, '', (0, .12, -.68), (991,405), (640,226)),
    Callout('forward_level', '前舱液位', 'left', .37, 88, '', (.13, .02, 1.08), (565,394), (268,241)),
    Callout('aft_level', '后舱液位', 'right', .47, 88, '', (.15, .02, -1.02), (971,397), (555,241)),
    Callout('forward_deployment', '前收放机构角度', 'left', .70, 126, 'forward_deployment_arm', (0, -.325, .330), (608,520), (282,347)),
    Callout('aft_deployment', '后收放机构角度', 'right', .66, 126, 'aft_deployment_arm', (0, -.325, -.330), (1014,520), (636,345)),
    Callout('auxiliary', '辅助翼角度', 'bottom', .54, 124, 'port_aux_foil', (.30, -.10, -.06), (735,448), (435,245)),
    Callout('forward_port_foil', '前左水翼', 'bottom', .28, 88, 'forward_port_foil', (.344, -.008, -.117), (551,607), (218,405)),
    Callout('forward_starboard_foil', '前右水翼', 'left', .84, 88, 'forward_starboard_foil', (-.343, -.009, -.118), (570,586), (245,388)),
    Callout('aft_port_foil', '后左水翼', 'bottom', .77, 88, 'aft_port_foil', (.243, -.008, -.113), (1073,607), (685,405)),
    Callout('aft_starboard_foil', '后右水翼', 'right', .77, 88, 'aft_starboard_foil', (-.242, .039, -.110), (1044,586), (652,388)),
    Callout('sim_servo_2', '垂直尾翼', 'right', .19, 88, 'vertical_tail', (0, .14, -.14), (1082,342), (733,181)),
    Callout('sim_servo_1', '垂直转向舵', 'right', .55, 100, 'aft_vertical_rudder', (.003, .122, .085), (1048,565), (660,374)),
)

ANGLE_KEYS = {tag.key for tag in CALLOUTS[6:]}

# Associate selections only with readings for that part or its deployment assembly.
SELECTION_CALLOUT = {tag.node: tag.key for tag in CALLOUTS if tag.node}
SELECTION_CALLOUT.update({
    'starboard_aux_foil': 'auxiliary', 'aft_rudder_candidate': 'sim_servo_1',
    **{f'{end}_deployment_{piece}': f'{end}_deployment'
       for end in ('forward', 'aft') for piece in ('link', 'pod')},
})


def model_anchors(selectable):
    anchors = {tag.key: [tag.node, tag.point] for tag in CALLOUTS}
    if 'aft_rudder_candidate' in selectable and 'aft_vertical_rudder' not in selectable:
        anchors['sim_servo_1'][0] = 'aft_rudder_candidate'
    if 'starboard_aux_foil' in selectable:
        # One paired readout, two independent GLB-local wing tips.
        x, y, z = anchors['auxiliary'][1]
        anchors['starboard_aux_foil'] = ['starboard_aux_foil', (-x, y, z)]
    return anchors

# 窄窗口中，以同侧波高锚点为基准，给首尾轮廓预留上下净空。
NARROW_OFFSETS = {
    'forward_level': -.27, 'forward_wave': -.13, 'forward_deployment': .13, 'forward_starboard_foil': .29,
    'aft_wave': -.17, 'aft_level': .12, 'aft_deployment': .44, 'sim_servo_1': .37, 'aft_starboard_foil': .30,
}


def layout_callouts(viewport, ratio, anchors):
    """框保持在外圈。转至另一舷时交换首尾栏位，四片水翼按投影高低选取邻近框位。"""
    mirror = ('forward_wave' in anchors and 'aft_wave' in anchors
              and anchors['forward_wave'].x() > anchors['aft_wave'].x())
    inset = 6 * ratio
    panels = {}
    for tag in CALLOUTS:
        edge, offset = tag.edge, tag.offset
        # 窄视口中船首/船尾会进入侧栏。在其投影的上下方留出标注通道。
        if viewport.width() / viewport.height() < 1.5:
            end = 'aft' if tag.key == 'sim_servo_1' else tag.key.split('_', 1)[0]
            wave = anchors.get(end + '_wave')
            if wave is not None and edge in ('left', 'right'):
                if tag.key in NARROW_OFFSETS:
                    offset = (wave.y() - viewport.top()) / viewport.height() + NARROW_OFFSETS[tag.key]
            if tag.key == 'sim_servo_2':
                edge, offset = 'top', .87
        if mirror:
            if edge in ('left', 'right'):
                edge = 'right' if edge == 'left' else 'left'
            else:
                offset = 1 - offset
        width, height = tag.width * 1.055 * ratio, 48 * ratio
        if edge in ('left', 'right'):
            x = viewport.left() + inset if edge == 'left' else viewport.right() - inset - width
            y = viewport.top() + offset * viewport.height() - height / 2
        else:
            x = viewport.left() + offset * viewport.width() - width / 2
            y = viewport.top() + .075 * viewport.height() if edge == 'top' else viewport.bottom() - inset - height
        panels[tag.key] = QRectF(x, y, width, height), edge

    # 放大或俯视时同侧多个投影可能挤在一起，按栏位顺序留出统一间隙。
    for side in ('left', 'right'):
        column = sorted((panel for panel, edge in panels.values() if edge == side), key=QRectF.y)
        top = viewport.top() + inset
        for box in column:
            box.moveTop(max(top, box.top()))
            top = box.bottom() + inset
        bottom = viewport.bottom() - inset
        for box in reversed(column):
            box.moveBottom(min(bottom, box.bottom()))
            bottom = box.top() - inset

    # 同一端的两片翼常共用翼根。把两根引线分配给外围框时优先消除交叉。
    for end in ('forward', 'aft'):
        port, starboard = end + '_port_foil', end + '_starboard_foil'
        if port not in anchors or starboard not in anchors:
            continue
        if anchors[port].y() < anchors[starboard].y():
            panels[port], panels[starboard] = panels[starboard], panels[port]
        lines = []
        for key in (port, starboard):
            _, elbow, tip = leader(*panels[key], anchors[key])
            lines.append(QLineF(elbow, tip))
        if lines[0].intersects(lines[1])[0] == QLineF.IntersectionType.BoundedIntersection:
            panels[port], panels[starboard] = panels[starboard], panels[port]
        # 反向观察时，底边的翼面引线可能碰到支架引线。沿底边寻找最近的无交叉位置。
        bottom_key, side_key = (port, starboard) if panels[port][1] == 'bottom' else (starboard, port)
        arm = end + '_deployment'
        if arm not in anchors:
            continue
        neighbours = [QLineF(*leader(*panels[key], anchors[key])[1:]) for key in (arm, side_key)]
        if end == 'aft' and 'sim_servo_1' in anchors:
            neighbours.append(QLineF(*leader(*panels['sim_servo_1'], anchors['sim_servo_1'])[1:]))
        bottom, _ = panels[bottom_key]
        # 密一点的候选位置能利用大字号框之间剩下的窄间隙。
        for index in range(31):
            step = (index + 1) // 2 * (-1 if index % 2 else 1)
            candidate = bottom.translated(step * .01 * viewport.width(), 0)
            guard = candidate.adjusted(-inset, -inset, inset, inset)
            if not viewport.contains(candidate) or any(guard.intersects(other) for key, (other, _) in panels.items() if key != bottom_key):
                continue
            line = QLineF(*leader(candidate, 'bottom', anchors[bottom_key])[1:])
            if all(line.intersects(other)[0] != QLineF.IntersectionType.BoundedIntersection for other in neighbours):
                panels[bottom_key] = candidate, 'bottom'
                break
    for tag in CALLOUTS:
        panel, edge = panels[tag.key]
        yield tag, panel, edge


def leader(panel, edge, anchor):
    """从框的内侧边缘出线，短折线留出边框和读数。"""
    cx, cy = panel.center().x(), panel.center().y()
    start, direction = {
        'left': (QPointF(panel.right(), cy), QPointF(1, 0)),
        'right': (QPointF(panel.left(), cy), QPointF(-1, 0)),
        'top': (QPointF(cx, panel.bottom()), QPointF(0, 1)),
        'bottom': (QPointF(cx, panel.top()), QPointF(0, -1)),
    }[edge]
    return start, start + direction * min(9., (anchor - start).manhattanLength() / 4), anchor
