#!/usr/bin/env python3
"""Offline check for first, unpowered commissioning. Never starts ROS or opens devices."""
import argparse
from pathlib import Path
import sys

import yaml

SRC = Path(__file__).resolve().parents[1] / 'src'


def check(hardware, io):
    """Require explicit off switches. Read polling can still transmit queries."""
    errors = []

    def off(section, prefix, *keys):
        for key in keys:
            if section.get(key) is not False:
                errors.append(f'{prefix}.{key} 必须显式为 false')

    # ROS wildcard or fully qualified overrides could supersede the checked block.
    allowed = {'motion_controller', 'navigation_fusion', 'path_planner', 'safety_supervisor'}
    for name in hardware:
        if name not in allowed:
            errors.append(f'未检查的节点或通配配置 {name}')
    control = hardware['motion_controller']['ros__parameters']
    off(control, 'motion_controller', 'enable_control', 'enable_foil_control', 'drainage_enabled')
    off(io['mcu_a_gateway'], 'mcu_a_gateway', 'tx_enabled')
    off(io['mcu_b_gateway'], 'mcu_b_gateway', 'tx_enabled', 'allow_clear_stop',
        'allow_release', 'allow_jetson_power')
    off(io['ground_link'], 'ground_link', 'enabled')
    off(io['ground_business'], 'ground_business', 'parameter_write_enabled')
    for i, esc in enumerate(io['esc_links']):
        off(esc, f'esc_links[{i}]', 'pwm_enabled')
    for i, sensor in enumerate(io['direct_sensors']):
        if sensor.get('tx_enabled', False) is not False:
            errors.append(f'direct_sensors[{i}].tx_enabled 必须关闭')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hardware', type=Path, default=SRC / 'onboard_bringup/config/hardware.yaml')
    parser.add_argument('--io', type=Path, default=SRC / 'device_io/config/io.yaml')
    args = parser.parse_args()
    print(f'参数 {args.hardware.resolve()}\n设备 {args.io.resolve()}')
    try:
        errors = check(*(yaml.safe_load(p.read_text(encoding='utf8')) for p in
                         (args.hardware, args.io)))
    except (OSError, yaml.YAMLError, KeyError, AttributeError, TypeError, ValueError) as exc:
        print(f'配置无法核查 {exc}', file=sys.stderr)
        return 2
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('首次无动力台架配置开关检查通过。设备可能发送查询帧。未验证运行参数、硬件或下水条件。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
