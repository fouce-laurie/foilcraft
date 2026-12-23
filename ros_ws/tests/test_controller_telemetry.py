from types import SimpleNamespace
import numpy as np
from control.state_processing import controller_snapshot


def test_inactive_controller_does_not_report_previous_allocation_or_valid_air_current():
    c=SimpleNamespace(last_diagnostics=None,parameters={'env':{'current_n':[.1,0,0]},'native_v14':{'dvl_current_valid':True}})
    report=controller_snapshot(c,10.,'S4',.025,50.)
    assert not report['active'] and not report['current_valid']
    assert report['overrun'] and report['budget_ms']==20


def test_json_finite_and_separate_estimate_units():
    c=SimpleNamespace(parameters={'env':{'current_n':[0,0,0]}},last_diagnostics={
        'target_surfaces_deg':[24,4,4,-16], 'allocation_residual':np.array([np.nan,0,0,0])})
    r=controller_snapshot(c,1.,'S2',.01,50.)
    assert r['surface_limit_count']==2
    assert r['diagnostics']['allocation_residual'][0] is None
    assert r['acceleration_channels'][1]=='roll_radps2'
