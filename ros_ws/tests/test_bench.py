"""Regression checks for the unpowered commissioning template."""
import importlib.util
from pathlib import Path

import pytest
import yaml

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_bench', root / 'tools/check_bench.py')
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)


@pytest.fixture
def configs():
    return (yaml.safe_load((root / 'src/onboard_bringup/config/hardware.yaml').read_text()),
            yaml.safe_load((root / 'src/device_io/config/io.yaml').read_text()))


def test_unpowered_defaults(configs):
    assert bench.check(*configs) == []


@pytest.mark.parametrize('key', ['enable_control', 'enable_foil_control', 'drainage_enabled'])
def test_reject_control(configs, key):
    hardware, io = configs
    control = hardware['motion_controller']['ros__parameters']
    for unsafe in (True, 'false', None):
        control[key] = unsafe
        assert bench.check(hardware, io)
    del control[key]
    assert bench.check(hardware, io)


@pytest.mark.parametrize('section,key', [('mcu_a_gateway', 'tx_enabled'),
                                         ('mcu_b_gateway', 'allow_release'),
                                         ('ground_link', 'enabled'),
                                         ('ground_business', 'parameter_write_enabled')])
def test_device_writes(configs, section, key):
    configs[1][section][key] = True
    assert bench.check(*configs)


def test_extra_devices_and_wildcards(configs):
    hardware, io = configs
    io['esc_links'].append({'pwm_enabled': True})
    io['direct_sensors'].append({'tx_enabled': True})
    hardware['/**'] = {'ros__parameters': {'enable_control': True}}
    assert len(bench.check(hardware, io)) == 3
