from pathlib import Path
from types import SimpleNamespace

import numpy as np
from control.state_processing import foil_height_reference

from auv14.control import takeoff_open_loop_command
from auv14.parameters import default_parameters

def load_parameters(_data, neutral=True, rudder_enabled=True):
    p = default_parameters()
    p["buoy"]["full_submerged_neutral_enable"] = neutral
    p["rudder"]["enable"] = rudder_enabled
    p["ballast"]["mass_front"] = p["ballast"]["mass_rear"] = 0.
    return p
from control.motion_controller import MotionController


DATA = Path(__file__).resolve().parents[1] / 'src' / 'auv14_model' / 'data'


def test_lift_transfer_uses_staged_speed_and_reserves_10mps_for_handoff():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    state = np.zeros(12)
    state[2] = 0.5
    state[6] = 8.0
    memory = {
        'rpm': 5400., 'fixed_rpm': 800., 'fold': 50.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 1., 'lift_transfer_progress': 0.25,
        'stage': 4, 'stage_time': 2.0,
    }
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 20., 0.05, memory, parameters,
        {'staged_takeoff_enable': True, 'speed_target': 10.,
         'takeoff_speed_target': 6.2, 'post_takeoff_speed_target': 10.5,
         'lift_duration': 20., 'rpm_liftoff': 5400.,
         'rpm_post_takeoff': 5700., 'rpm_speed_gain': 150.})

    assert diagnostic['stage'] == 4
    assert diagnostic['speed_reference'] == 6.2
    assert diagnostic['lift_transfer'] > 0.25


def test_stage_two_holds_foil_deployment_below_minimum_speed():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    state = np.zeros(12)
    state[2], state[6] = 1.0, 7.0
    memory = {
        'rpm': 5000., 'fixed_rpm': 800., 'fold': 20.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 0.4, 'lift_transfer_progress': 0.,
        'stage': 2, 'stage_time': 3.0,
    }
    _, next_memory, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 10., 0.05, memory, parameters,
        {'staged_takeoff_enable': True, 'progress_min_speed': 8.0,
         'takeoff_speed_target': 10.0, 'rpm_speed_gain': 600.})

    assert diagnostic['stage'] == 2
    assert not diagnostic['progress_speed_ok']
    assert next_memory['deploy_progress'] == 0.4
    assert next_memory['fold'] == 20.


def test_stage_two_holds_foil_deployment_outside_pitch_envelope():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    memory = {
        'rpm': 5000., 'fixed_rpm': 800., 'fold': 20.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 0.4, 'lift_transfer_progress': 0.,
        'stage': 2, 'stage_time': 3.0,
    }
    for pitch_deg, pitch_rate_deg_s in ((3.0, 0.0), (0.0, 3.0)):
        state = np.zeros(12)
        state[2], state[4], state[6], state[10] = (
            1.0, np.deg2rad(pitch_deg), 9.5, np.deg2rad(pitch_rate_deg_s))
        _, next_memory, diagnostic, _ = takeoff_open_loop_command(
            state, (0., 0.), 10., 0.05, memory, parameters,
            {'staged_takeoff_enable': True, 'progress_min_speed': 8.0})

        assert diagnostic['stage'] == 2
        assert diagnostic['progress_speed_ok']
        assert not diagnostic['progress_pitch_ok']
        assert next_memory['deploy_progress'] == 0.4
        assert next_memory['fold'] == 20.


def test_lift_transfer_pauses_below_minimum_speed():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    state = np.zeros(12)
    state[2], state[6] = 1.0, 7.0
    memory = {
        'rpm': 5000., 'fixed_rpm': 800., 'fold': 50.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 1., 'lift_transfer_progress': 0.25,
        'stage': 4, 'stage_time': 2.0,
    }
    _, next_memory, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 10., 0.05, memory, parameters,
        {'staged_takeoff_enable': True, 'progress_min_speed': 8.0,
         'takeoff_speed_target': 10.0})

    assert diagnostic['stage'] == 4
    assert not diagnostic['progress_speed_ok']
    assert next_memory['lift_transfer_progress'] == 0.25


def test_stage_five_waits_until_both_foils_reach_immersion_target():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    immersion = 0.2
    target_down, target_pitch = foil_height_reference(50., 50., parameters, immersion)
    memory = {
        'rpm': 4500., 'fixed_rpm': 800., 'fold': 50.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 1., 'lift_transfer_progress': 1.,
        'stage': 4, 'stage_time': 22.0,
    }
    options = {
        'staged_takeoff_enable': True, 'takeoff_speed_target': 8.,
        'post_takeoff_speed_target': 10.5, 'lift_duration': 40.,
        'foil_depth_gate_m': 0.12, 'foil_target_immersion_m': immersion,
        'pitch_reference_rad': target_pitch,
    }
    state = np.zeros(12)
    state[2], state[4], state[6] = target_down + 0.5, target_pitch, 8.0
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 40., 0.05, memory, parameters, options)
    assert diagnostic['stage'] == 4

    state[2] = target_down
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 42., 0.05, memory, parameters, options)
    assert diagnostic['stage'] == 5


def test_stage_five_both_propulsors_trim_rpm_against_speed_error():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    memory = {
        'rpm': 4500., 'fixed_rpm': 4000., 'fold': 50.,
        'foil_deg': np.zeros(4), 'rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 1., 'lift_transfer_progress': 1.,
        'stage': 5, 'stage_time': 9.95,
    }
    options = {
        'staged_takeoff_enable': True, 'takeoff_speed_target': 8.,
        'post_takeoff_speed_target': 10.5, 'rpm_liftoff': 4500.,
        'rpm_post_takeoff': 5600., 'rpm_speed_gain': 450.,
        'post_acceleration_duration': 18., 'fixed_tail_auto_enable': True,
        'fixed_tail_stage_rpm': [1000., 1000., 800., 800., 4000.],
        'fixed_tail_speed_gain': 500.,
    }

    diagnostics = []
    for speed in (8., 12.):
        state = np.zeros(12)
        state[2], state[6] = -0.9, speed
        _, _, diagnostic, _ = takeoff_open_loop_command(
            state, (0., 0.), 20., 0.05, memory, parameters, options)
        diagnostics.append(diagnostic)

    assert diagnostics[0]['rpm_target'] > diagnostics[1]['rpm_target']
    assert diagnostics[0]['fixed_rpm_target'] > diagnostics[1]['fixed_rpm_target']
    assert diagnostics[0]['fixed_rpm_target'] == 5250.
    assert diagnostics[1]['fixed_rpm_target'] == 3250.


def test_takeoff_yaw_allocation_uses_main_rudder_when_glide_tail_is_folded():
    parameters = load_parameters(DATA, neutral=False, rudder_enabled=True)
    state = np.zeros(12)
    state[2], state[5], state[6], state[11] = 0.5, 0.2, 10., 0.1
    memory = {
        'rpm': 5000., 'fixed_rpm': 3500., 'fold': 10.,
        'foil_deg': np.full(4, -4.), 'rudder_deg': 0.,
        'main_rudder_deg': 0., 'yaw_reference': 0.,
        'deploy_progress': 10. / 55., 'lift_transfer_progress': 0.,
        'stage': 2, 'stage_time': 5.,
    }

    command, next_memory, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 10., 0.05, memory, parameters,
        {'staged_takeoff_enable': True, 'use_vehicle_model_coefficients': True,
         'allocation_deploy_min': 0.12})

    assert abs(diagnostic['yaw_authority_main']) > 1e-3
    assert abs(diagnostic['yaw_authority_glide']) < abs(diagnostic['yaw_authority_main'])
    assert abs(command[3]) > 0.
    assert command[3] == next_memory['main_rudder_deg']
    assert command[9] == next_memory['rudder_deg']




def test_s3_takeoff_entry_allows_braked_surface_residual_speed():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    controller = object.__new__(MotionController)
    controller.takeoff_options = {'surface_depth': 1.0}
    controller.tank_neutral = [parameters['vbs'][side]['stroke_neutral']
                               for side in ('front', 'rear')]
    feedback = SimpleNamespace(
        front_fold_deg=0., rear_fold_deg=0.,
        front_tank_m=controller.tank_neutral[0],
        rear_tank_m=controller.tank_neutral[1],
    )
    state = np.zeros(12)
    state[2] = 1.0
    state[6] = 1.47
    assert controller.s3_entry_blockers(state, feedback) == []

    state[6] = 2.01
    assert any(reason.startswith('surge_mps=')
               for reason in controller.s3_entry_blockers(state, feedback))

    state[6] = 1.5
    state[2] = .18
    assert any(reason.startswith('staging_depth_error_m=')
               for reason in controller.s3_entry_blockers(state, feedback))
    state[2] = 1.
    assert any(reason.startswith('course_error_deg=')
               for reason in controller.s3_entry_blockers(state, feedback, np.deg2rad(20)))
    state[5] = np.deg2rad(20)
    assert controller.s3_entry_blockers(state, feedback, np.deg2rad(20)) == []
    state[9] = .11
    assert any(reason.startswith('angular_rate_rps=')
               for reason in controller.s3_entry_blockers(state, feedback, state[5]))


def test_s3_stabilization_holds_staging_depth_instead_of_surface_trim():
    controller = object.__new__(MotionController)
    controller.takeoff_options = {'surface_depth': 1.0}
    controller.auv_surface_trim_depth = 0.0110688847

    assert controller.s3_staging_depth() == 1.0
    assert controller.s3_staging_depth() != controller.auv_surface_trim_depth


def test_s3_heading_is_latched_and_new_transition_captures_new_heading():
    controller = object.__new__(MotionController)
    controller.transition_yaw_reference = None
    state = np.zeros(12)
    state[5] = .1
    assert controller.s3_course_reference(state) == .1
    state[5] = .2
    assert controller.s3_course_reference(state) == .1

    controller.completed = set()
    controller.revoked = set()
    controller.foil_enabled = True
    controller.request = SimpleNamespace(transition_id='old')
    controller.on_transition_request(SimpleNamespace(
        transition_id='new', from_state='S3'))
    assert controller.s3_course_reference(state) == .2


def test_takeoff_runup_holds_measured_s3_entry_depth_until_lift_transfer():
    controller = object.__new__(MotionController)
    from types import SimpleNamespace
    controller.controller = SimpleNamespace(parameters={})
    controller.feedback = None
    controller.takeoff_start_depth = 2.4
    state = np.zeros(12)
    state[2] = 1.1

    assert controller.takeoff_surface_depth_reference(state) == 2.4

    controller.takeoff_start_depth = None
    assert controller.takeoff_surface_depth_reference(state) == 1.1


def test_external_surface_control_crosses_allocation_speed_without_crashing():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    state = np.zeros(12)
    state[2], state[6] = .1, 1.
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 2., .02, None, parameters,
        {'external_surface_control': True, 'allocation_deploy_min': 0.})
    assert diagnostic['roll_bias_deg'] == 0.


def test_crabbing_auv_can_finish_takeoff_entry_dwell_with_measured_current():
    from auv14.rigid_body import rotation_321
    controller=object.__new__(MotionController)
    controller.takeoff_options={'surface_depth':1.}
    controller.tank_neutral=[.04,.04]
    controller.controller=SimpleNamespace(parameters={'env':{'current_n':[0.,.2,0.]}})
    controller.transition_yaw_reference=None
    feedback=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,front_tank_m=.04,rear_tank_m=.04)
    x=np.zeros(12);x[2]=1.;x[6]=1.5;x[5]=-np.arctan2(.2,1.5)
    x[7]=(rotation_321(*x[3:6]).T@np.array([0.,.2,0.]))[1]
    course=controller.s3_course_reference(x)
    assert abs(course)<np.deg2rad(1.)
    assert controller.s3_entry_blockers(x,feedback,0.)==[]
    controller.controller.parameters['env']['current_n']=[0.,0.,0.]
    assert any(s.startswith('sway_mps=') for s in controller.s3_entry_blockers(x,feedback,0.))


def test_deployment_speed_is_separate_from_post_deployment_acceleration():
    parameters = load_parameters(DATA, neutral=True, rudder_enabled=True)
    state = np.zeros(12)
    state[2], state[6] = .1, 4.
    memory = {'stage': 2, 'stage_time': 1., 'deploy_progress': .5}
    options = {'external_surface_control': True, 'deployment_speed_target': 4.,
               'takeoff_speed_target': 10., 'progress_min_speed': 2.}
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 2., .02, memory, parameters, options)
    assert diagnostic['speed_reference'] == 4.
    memory.update(stage=3, deploy_progress=1.)
    _, _, diagnostic, _ = takeoff_open_loop_command(
        state, (0., 0.), 2., .02, memory, parameters, options)
    assert diagnostic['speed_reference'] == 10.
