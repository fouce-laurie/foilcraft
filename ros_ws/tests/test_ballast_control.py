from types import SimpleNamespace

import numpy as np

from control.ballast_control import allocate, drain_complete
from auv14.parameters import default_parameters


def setup_case():
    parameters = default_parameters()
    parameters['drainage'].update(
        volumes_m3=[0.075, 0.075], capacity_m3=[0.1, 0.1],
        pump_flow_m3_s=[0.005, 0.005], fill_flow_m3_s=[0.005, 0.005],
        pump_wrench_b=[0.0] * 6)
    feedback = SimpleNamespace(
        water_volume_m3=[0.075, 0.075], capacity_m3=[0.1, 0.1],
        drainable_volume_m3=[0.075, 0.075], pump_flow_m3_s=[0.005, 0.005],
        net_flow_m3_s=[0.0, 0.0])

    def dynamics(state, inputs, dt, model):
        derivative = np.zeros(12)
        derivative[8] = 100.0 * (sum(model['drainage']['volumes_m3']) - 0.15)
        return derivative, {}

    return parameters, feedback, dynamics


def allocate_at(state_depth, target_depth, phase):
    parameters, feedback, dynamics = setup_case()
    state = np.zeros(12)
    state[2] = state_depth
    return allocate(state, feedback, parameters, np.zeros(12), 0.05,
                    dynamics, 'S2', target_depth, 0.7, 1.6,
                    volume_deadband_fraction=0.01,
                    volume_response_time_s=4.0,
                    valve_phase_s=phase, valve_period_s=5.0)


def test_ballast_pump_fraction_tracks_small_volume_error():
    pumps, valves, _, _ = allocate_at(2.0, 1.0, 0.0)

    assert 0.0 < pumps[0] < 0.1
    assert 0.0 < pumps[1] < 0.1
    assert valves == [False, False]


def test_binary_fill_valve_uses_slow_duty_window():
    _, early_valves, _, _ = allocate_at(2.0, 3.0, 0.1)
    _, late_valves, _, _ = allocate_at(2.0, 3.0, 1.0)

    assert early_valves == [True, True]
    assert late_valves == [False, False]


def test_takeoff_drain_completion_uses_same_deadband_as_pump_control():
    feedback = SimpleNamespace(
        valid=True,
        capacity_m3=[0.1091285722, 0.1091285722],
        drainable_volume_m3=[0.001088513, 0.001088805],
    )

    assert drain_complete(feedback, 0.01)
    assert not drain_complete(feedback, 0.001)


def test_v15_takeoff_balances_the_two_wet_pump_moments():
    from auv14.geometry import geometry_state, mass_properties

    parameters, feedback, dynamics = setup_case()
    parameters['native_v14']={'model_version':15}
    fold=np.radians(50.)
    cg=mass_properties(geometry_state(fold,fold,parameters),parameters)['cg_b']
    parameters['drainage']['outlet_positions_b_m']=[cg+[1.,0.,0.],cg+[-.25,0.,0.]]
    parameters['drainage']['outlet_directions_b']=[[0.,0.,1.],[0.,0.,1.]]
    command=np.zeros(12)
    command[:2]=50.
    pumps,*_=allocate(np.zeros(12),feedback,parameters,command,.02,dynamics,'S3',.12,.7,1.6)
    assert np.allclose(pumps,[.5,1.])


def test_takeoff_drain_gate_requires_both_measured_folds_and_forward_flow():
    from control.ballast_control import TakeoffDrainGate
    gate=TakeoffDrainGate(30.,3.5)
    assert not gate.allow('a',[30.,29.],4.)
    assert not gate.allow('a',[30.,30.],3.4)
    assert not gate.allow('a',[30.,30.],-4.)
    assert gate.allow('a',[30.,30.],3.5)


def test_takeoff_drain_permission_latches_but_cannot_leak_to_next_transition():
    from control.ballast_control import TakeoffDrainGate
    gate=TakeoffDrainGate(30.,3.5)
    assert gate.allow('a',[31.,31.],4.)
    assert gate.allow('a',[29.,29.],3.)
    assert not gate.allow('b',[29.,29.],3.)
    assert gate.allow('b',[31.,31.],4.)
    gate.reset()
    assert not gate.allow('b',[29.,29.],3.)


def test_takeoff_drain_gate_rejects_missing_authority_and_invalid_feedback():
    from control.ballast_control import TakeoffDrainGate
    gate=TakeoffDrainGate(30.,3.5)
    assert not gate.allow('',[40.,40.],4.)
    assert gate.allow('a',[40.,40.],4.)
    assert not gate.allow('a',[float('nan'),40.],4.)
    assert not gate.allow('a',[40.,40.],float('nan'))


def test_takeoff_drain_gate_preserves_legacy_zero_thresholds():
    from control.ballast_control import TakeoffDrainGate
    assert TakeoffDrainGate().allow('a',[0.,0.],0.)


def test_drain_status_distinguishes_residual_water_from_wet_pickups():
    from control.motion_controller import MotionController

    feedback = SimpleNamespace(valid=True, water_volume_m3=[.00173, .00173],
                               drainable_volume_m3=[.00173, 0.],
                               pump_flow_m3_s=[0., 0.])
    status = MotionController.ballast_drain_status(SimpleNamespace(ballast=feedback))
    assert 'residual water 3.46 L' in status
    assert 'drainable [1.73, 0.0] L' in status
    assert 'pump flow 0.000 L/s' in status
