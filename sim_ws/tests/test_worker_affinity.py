import importlib.util
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('worker_affinity',Path(__file__).resolve().parents[1]/'tools/worker_affinity.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_hybrid_preference_stays_within_existing_affinity():
    assert module.performance_cpus([2,3,8,9],{2:5300,3:5300,8:3900,9:3900},'auto')==[2,3]
    assert module.performance_cpus([8,9],{8:3900,9:3900},'auto')==[]
    assert module.performance_cpus([2,3],{2:5300,3:5300},'all')==[]


def test_explicit_override_never_expands_allowed_cpus():
    assert module.performance_cpus([2,3,4],{},'2-3')==[2,3]
    with pytest.raises(ValueError):module.performance_cpus([2,3],{},'0-3')
