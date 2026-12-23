"""Parameter access and override handling; no MATLAB runtime is used."""
from copy import deepcopy
import json
from pathlib import Path

_DEFAULTS = Path(__file__).with_name("default_parameters.json")
_MODEL_ROOT = _DEFAULTS.parents[2]

def _data_directory():
    """Locate the model data in a source checkout or an installed ROS package."""
    source_data = _DEFAULTS.parent.parent / "data"
    if source_data.is_dir():
        return source_data
    try:
        from ament_index_python.packages import get_package_share_directory
        installed_data = Path(get_package_share_directory("auv14_model")) / "data"
        if installed_data.is_dir():
            return installed_data
    except (ImportError, LookupError):
        pass
    raise FileNotFoundError("V14 model data was not found in the source tree or auv14_model share directory")

def default_parameters():
    """Return a fresh, mutable copy of the model defaults."""
    result = json.loads(_DEFAULTS.read_text(encoding="utf-8"))
    # The source defaults derive these paths from mfilename. Resolve them from
    # the Python package location so a copied checkout remains relocatable.
    data = _data_directory()
    result["buoy"]["mesh_path"] = str(data / "vehicle_displacement.stl")
    result["buoy"]["csv_path"] = str(data / "buoyancy_slices_source.csv")
    result["buoy"]["lookup_path"] = str(data / "buoyancy_lookup.mat")
    return result

def deep_update(base, overrides):
    """MATLAB fill_defaults semantics: recursively replace provided leaves."""
    out = deepcopy(base)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_update(out[key], value)
        else:
            out[key] = deepcopy(value)
    return out

def parameters_from_file(filename=""):
    """Load deployment calibration overrides without a simulator dependency."""
    result = default_parameters()
    if not filename:
        return result
    import yaml
    path = Path(filename).expanduser().resolve()
    overrides = yaml.safe_load(path.read_text(encoding="utf-8"))
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, dict):
        raise ValueError("Model calibration file must contain a YAML mapping")
    return deep_update(result, overrides)

def get_path(mapping, dotted_path):
    for part in dotted_path.split("."):
        mapping = mapping[part]
    return mapping
