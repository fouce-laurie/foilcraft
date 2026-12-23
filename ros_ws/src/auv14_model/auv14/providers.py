"""Load a mathematical model revision independently of the device backend."""
from functools import lru_cache
from importlib import import_module
from pathlib import Path


@lru_cache(maxsize=8)
def model_functions(module_name='auv14'):
    parameters = import_module(module_name + '.parameters')
    dynamics = import_module(module_name + '.dynamics')
    geometry = import_module(module_name + '.geometry')
    return parameters, dynamics, geometry


def load_model_parameters(module_name='auv14', overrides_file='', base_profile=''):
    parameters, _, _ = model_functions(module_name)
    result = parameters.default_parameters()
    for file in dict.fromkeys((base_profile,overrides_file)):
        if not file:
            continue
        import yaml
        overrides = yaml.safe_load(Path(file).expanduser().read_text()) or {}
        if not isinstance(overrides, dict):
            raise ValueError('Model calibration file must contain a YAML mapping')
        result = parameters.deep_update(result, overrides)
    return result
