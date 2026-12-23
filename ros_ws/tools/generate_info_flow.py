"""Build a complete, readable topic endpoint inventory from launched node source."""

import ast
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'ros_ws' / 'src'
OUTPUT = ROOT / 'docs' / 'ROS2端点清单.md'
PACKAGES = ('device_io', 'navigation', 'mission', 'control', 'onboard_system')
SECTIONS = (
    '地面与任务', '模态、规划与控制', '设备与导航', '相机', '安全与诊断',
)


def topics_for(module):
    tree = ast.parse(module.read_text())
    publishers, subscribers = set(), set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if len(node.args) < 2 or not isinstance(node.args[1], ast.Constant):
            continue
        topic = node.args[1].value
        if not isinstance(topic, str):
            continue
        if node.func.attr == 'create_publisher':
            publishers.add(topic)
        elif node.func.attr == 'create_subscription':
            subscribers.add(topic)
    return publishers, subscribers


def section(topic):
    if topic.startswith(('ground/', 'mission/', 'task/')):
        return '地面与任务'
    if topic.startswith(('mode/', 'planning/', 'actuators/')):
        return '模态、规划与控制'
    if topic.startswith('sensors/camera/'):
        return '相机'
    if topic.startswith(('sensors/', 'navigation/', 'state/', 'tf')):
        return '设备与导航'
    return '安全与诊断'


def main():
    launch = SOURCE / 'onboard_bringup' / 'launch' / 'onboard.launch.py'
    tree = ast.parse(launch.read_text())
    configured = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == 'executables'
                for target in node.targets):
            configured = {
                name for names in ast.literal_eval(node.value).values()
                for name in names
            }
            break
    if not configured:
        raise RuntimeError('未找到启动文件中的 executables 节点列表')

    producers, consumers = defaultdict(set), defaultdict(set)
    found = set()
    for package in PACKAGES:
        directory = SOURCE / package / package
        for module in directory.glob('*.py'):
            name = module.stem
            if name not in configured:
                continue
            found.add(name)
            pubs, subs = topics_for(module)
            for topic in pubs:
                producers[topic].add(name)
            for topic in subs:
                consumers[topic].add(name)
    if found != configured:
        raise RuntimeError('启动节点与源码不一致：' + repr(sorted(configured - found)))

    # Components are instantiated by io_gateway, not separate ROS nodes.
    for name, package, modules in (
        ('io_gateway', 'device_io', ('mcu_gateway', 'esc', 'direct_sensor', 'ground_link')),
        ('ground_station_web', 'ground_station_web', ('server',)),
    ):
        found.add(name)
        for module in modules:
            pubs, subs = topics_for(SOURCE / package / package / (module + '.py'))
            for topic in pubs:
                producers[topic].add(name)
            for topic in subs:
                consumers[topic].add(name)

    topics = sorted(producers.keys() | consumers.keys())
    lines = [
        '# 机载 ROS 2 Topic 端点清单',
        '',
        '本表由 [generate_info_flow.py](../ros_ws/tools/generate_info_flow.py) 扫描统一启动文件和节点源码生成。'
        f'共 **{len(found)} 个候选节点、{len(topics)} 个静态命名 Topic**。',
        '',
        '**“发布者”只说明源码声明了端点，不代表该节点已产生有效业务消息。**'
        '“外部输入／待接入”表示扫描范围内未发现发布者；“开放输出”表示当前无内部订阅者。'
        '包含可选网页、惯导、相机及 io_gateway 内部组件。动态拼接的 MCU、ESC 等端点、仿真桥和服务未计入。'
        '实际 DDS 连接、QoS 和消息内容仍需在运行环境检查。',
        '',
        'LOS 控制参考通过服务 `/control/set_los_guidance` 从 path_planner 发往 motion_controller。'
        '话题 `/planning/los_guidance` 用于观测。',
        '',
    ]
    for group in SECTIONS:
        lines += [f'## {group}', '', '| Topic | 发布者 | 订阅者 |', '|---|---|---|']
        for topic in topics:
            if section(topic) != group:
                continue
            source = ', '.join(f'`{name}`' for name in sorted(producers[topic])) or '外部输入／待接入'
            targets = ', '.join(f'`{name}`' for name in sorted(consumers[topic])) or '开放输出'
            lines.append(f'| `/{topic}` | {source} | {targets} |')
        lines.append('')
    OUTPUT.write_text('\n'.join(lines))
    print(f'{len(found)} nodes, {len(topics)} topics -> {OUTPUT}')


if __name__ == '__main__':
    main()
