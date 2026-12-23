#!/usr/bin/env python3
"""Check the hardware dependency boundary without loading ROS or Stonefish."""
from pathlib import Path
import ast
import xml.etree.ElementTree as ET


def main():
    workspace = Path(__file__).resolve().parents[1]
    forbidden = {'stonefish_ros2', 'stonefish_bridge', 'stonefish_v8_backend',
                 'auv8_reference_model', 'auv8_reference', 'PyQt5', 'OpenGL'}
    packages = []
    for filename in sorted((workspace / 'src').glob('*/package.xml')):
        root = ET.parse(filename).getroot()
        name = root.findtext('name')
        assert name not in forbidden, f'Simulation package in hardware source: {name}'
        dependencies = {x.text for x in root if x.tag.endswith('depend')}
        assert not dependencies & forbidden, (name, dependencies & forbidden)
        packages.append(name)
    for filename in (workspace / 'src').rglob('*.py'):
        for node in ast.walk(ast.parse(filename.read_text(encoding='utf-8'))):
            names = []
            if isinstance(node, ast.Import):
                names = [item.name.split('.')[0] for item in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [(node.module or '').split('.')[0]]
            assert not set(names) & forbidden, f'{filename}: {names}'
    model = workspace / 'src' / 'auv14_model'
    assert '../../../auv_model_v8' not in (model / 'CMakeLists.txt').read_text()
    for name in ('buoyancy_lookup.mat', 'vehicle_displacement.stl',
                 'buoyancy_slices_source.csv'):
        assert (model / 'data' / name).is_file(), name
    message = workspace / 'src/vehicle_interfaces/msg/ActuatorCommand.msg'
    assert 'model_propeller_thrust_limit' not in message.read_text()
    print(f'PASS: {len(packages)} hardware packages; no retired simulator imports or dependencies detected')
    print(', '.join(packages))


if __name__ == '__main__':
    main()
