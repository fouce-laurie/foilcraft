"""Flying turn reference behaviour; native closed-loop runs live in verification."""
import math
from types import SimpleNamespace
import numpy as np
import pytest
from auv14.rigid_body import rotation_321
from control.foil_control import CascadePD


@pytest.fixture
def turn_controller(monkeypatch):
    import control.foil_control as module
    # Isolate guidance/rate feedback from allocation, transport and loads.
    monkeypatch.setattr(module, 'state_transition', lambda *a, **kw: np.zeros(12))
    def allocate(x, u, p, actual, desired, dt, **kw):
        return actual.copy(), {'achieved_acceleration': desired.copy(), 'propeller_rpm':4000.}
    monkeypatch.setattr(module, 'allocate', allocate)
    p = {'native_v14': {}, 'env': {'current_n': [0., 0., 0.]},
         'fixed_prop': {}, 'takeoff': {}}
    f = SimpleNamespace(foil_deg=[0.] * 4, rudder_deg=0., glide_rudder_deg=0.,
        propeller_rpm=4000., fixed_propeller_rpm=4000., glide_deploy=1.,
        front_fold_deg=50., rear_fold_deg=50., front_tank_m=.04, rear_tank_m=.04)
    c = CascadePD(p)
    def compute(x, course):
        return c.compute(x, f, 10., x[2], course, .02, x[4])[3]
    return c, compute


def test_ground_track_uses_full_attitude_and_body_velocity(turn_controller):
    c, compute = turn_controller
    x = np.zeros(12)
    x[3:6] = np.deg2rad([12., 5., 40.])
    velocity_n = [8., 6., .1]
    x[6:9] = rotation_321(*x[3:6]).T @ velocity_n
    course = math.atan2(6., 8.)
    diag = compute(x, course)
    assert diag['actual_course_rad'] == pytest.approx(course)
    assert diag['turn_reference_rad_s'] == pytest.approx(0.)


def test_slow_los_packets_do_not_pulse_the_turn_feedforward(turn_controller):
    c, compute = turn_controller
    x = np.zeros(12); x[6] = 10.
    rate = math.radians(1.)
    turns = []
    for i in range(500):
        x[5] = i * .02 * rate
        # A 10 Hz planner feeding a 50 Hz controller.
        diag = compute(x, (i // 5) * .1 * rate)
        if i > 250:
            turns.append(diag['turn_reference_rad_s'])
    assert np.mean(turns) == pytest.approx(rate, abs=math.radians(.12))
    assert np.ptp(turns) < math.radians(.4)


def test_actual_track_rotation_is_damped_even_without_yaw_rate(turn_controller):
    c, compute = turn_controller
    x = np.zeros(12); x[6] = 10.
    compute(x, 0.)
    x[7] = .2  # Lateral motion starts with the heading still on reference.
    diag = compute(x, 0.)
    assert diag['course_rate_rad_s'] > 0.
    assert diag['bank_reference_rad'] < 0.
    c.reset()
    assert c.previous_course is None
    assert c.course_rate == 0.
    assert c.reference_rate == 0.


def test_track_rate_unwraps_across_pi(turn_controller):
    c, compute = turn_controller
    x = np.zeros(12); x[6] = 10.; x[5] = math.radians(179.99)
    compute(x, x[5])
    x[5] = math.radians(-179.99)
    diag = compute(x, x[5])
    assert 0. < diag['course_rate_rad_s'] < math.radians(1.)


def test_lateral_feedback_damps_original_deployed_model_pair():
    from control.foil_control import lateral_bank_reference
    # Original V14 at force-balanced S4, dual lowered propellers, 10 m/s.
    # Eliminate the fast roll torque balance from the independently sampled
    # sway/yaw dynamics. These coefficients are model evidence, not a plant
    # substituted into the native closed-loop checks.
    a = np.array([[-.28836781, -9.52416041], [.01523022, -.54737039]])
    b = np.array([1.09192325, 1.64218599])
    eps = 1e-4
    gain = np.array([lateral_bank_reference(eps, 0., 0., 10.),
                     lateral_bank_reference(0., eps, 0., 10.)]) / eps
    closed = np.linalg.eigvals(a + b[:, None] * gain)
    assert max(closed.real) < -.7
    assert lateral_bank_reference(0., .1, 0., 10.) < 0.
    assert abs(lateral_bank_reference(0., 0., 1., 10.)) <= math.radians(8.)


def test_new_tangent_approach_does_not_keep_old_course_windup(turn_controller):
    c, compute = turn_controller
    x = np.zeros(12); x[6] = 10.
    compute(x, math.radians(90.))
    c.course_reference = math.radians(60.)
    diag = compute(x, math.radians(2.))
    assert abs(diag['course_reference_rad']) < math.radians(1.)
    for _ in range(1000):
        diag = compute(x, math.radians(120.))
    assert abs(diag['course_reference_rad']) <= math.radians(25.) + 1e-9


def test_native_predictor_uses_the_known_pending_command_and_servo_reach(turn_controller,monkeypatch):
    import control.foil_control as module
    c,compute=turn_controller
    c.parameters['native_v14'].update(synchronize_foil_feedback=True,pd_prediction_lead_s=.02)
    c.previous_command=dict(angles=np.array([3.,-3.,3.,-3.,0.,0.]),rpm=4100.)
    held=[]
    def model(x,u,dt,p,*a,**kw):
        held.append((u[2],p['takeoff']['main_foil_total_incidence_deg']))
        return np.zeros(12)
    monkeypatch.setattr(module,'state_transition',model)
    x=np.zeros(12);x[6]=10.
    diag=compute(x,0.)
    assert diag['pending_command_prediction']
    assert held and all(rpm==4100. for rpm,_ in held)
    for _,surfaces in held:
        np.testing.assert_allclose(surfaces,[1.8,-1.8,1.8,-1.8])
