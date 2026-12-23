"""S4 水翼巡航。CascadePD 实现串级 PD、扰动观测和推进器联合分配。"""
import math
import numpy as np
from copy import deepcopy
from auv14.rigid_body import rotation_321, euler_rate_matrix
from auv14.dynamics import state_transition
from .control_allocation import allocate


def lateral_bank_reference(sway, yaw_rate, turn_rate, horizontal_speed):
    """Lateral damping for the original V14 deployed foils near 10 m/s.

    After the inner roll loop balances foil torque, the original RHS linearization
    for [sway m/s, yaw rad/s] is A=[[-.2884,-9.5242],[.01523,-.5474]],
    B=[1.0919,1.6422] per bank radian. Place this pair near [-.8,-1.0]
    instead of assuming an aircraft's speed/g bank-to-turn relationship. The
    independent yaw authority of the flying surfaces is very small; attempting to
    invert it drives diagonal flaps to their limits. This reference retains the
    bounded roll/depth/pitch allocation and uses measured navigation only."""
    scale = max(float(horizontal_speed), 1.) / 10.
    bank = scale * (1.632 * turn_rate - .596 * yaw_rate) + .0136 * sway
    return float(np.clip(bank, -math.radians(6.), math.radians(6.)))


class CascadePD:
    """位置和姿态外环给出速率参考，内环给出加速度目标。

    可选残差观测器补偿未知载荷。联合分配器同时求解六个舵面和推进器转速。
    """

    def __init__(self, parameters):
        self.parameters = parameters
        self.reset()

    def reset(self):
        self.previous_rates = None
        self.previous_model = None
        self.load_estimate = np.zeros(4)
        self.course_reference = None
        self.bank_reference = None
        self.previous_course = None
        self.course_rate = 0.
        self.reference_rate = 0.
        self.previous_command = None

    @staticmethod
    def outputs(x,d):
        r=rotation_321(*x[3:6]);e=euler_rate_matrix(*x[3:5]);rates=e@x[9:12];eps=1e-6
        edot=(euler_rate_matrix(x[3]+eps*rates[0],x[4]+eps*rates[1])-euler_rate_matrix(x[3]-eps*rates[0],x[4]-eps*rates[1]))/(2*eps)
        return np.r_[r[2]@(d[6:9]+np.cross(x[9:12],x[6:9])),e@d[9:12]+edot@x[9:12]]

    def update_load(self,x,derivative,dt):
        rates=np.r_[rotation_321(*x[3:6])[2]@x[6:9],euler_rate_matrix(*x[3:5])@x[9:12]]
        nominal=self.outputs(x,derivative)
        if self.previous_rates is not None:
            residual=(rates-self.previous_rates)/dt-(nominal+self.previous_model)/2
            self.load_estimate+=dt/(.7+dt)*(np.clip(residual,[-1.,-2.,-.5,-.3],[1.,2.,.5,.3])-self.load_estimate)
        self.previous_rates=rates.copy();self.previous_model=nominal.copy()
        return self.load_estimate.copy()

    def compute(self, state, feedback, speed, down, course, dt, pitch, paired=False):
        x = np.asarray(state, float).copy()
        dt = float(np.clip(dt, .005, .1))
        p = deepcopy(self.parameters)
        # Keep every flap on the original model's attached-flow branch.
        # A stalled flap has no local control derivative; an unconstrained
        # inverse then winds it to its mechanical stop during reverse turns.
        p['native_v14'] = dict(p['native_v14'],attached_flow_limits_enable=True)
        # The flying controller has no current measurement. Never retain a
        # formerly valid DVL value in its nominal model.
        p['env']['current_n'] = [0., 0., 0.]
        p['fixed_prop']['rpm'] = float(feedback.fixed_propeller_rpm)
        p['takeoff']['main_foil_total_incidence_deg'] = list(feedback.foil_deg)
        actual = np.r_[feedback.foil_deg, feedback.rudder_deg, feedback.glide_rudder_deg]
        command = np.array([feedback.front_fold_deg, feedback.rear_fold_deg,
            feedback.propeller_rpm, feedback.rudder_deg, 0., 0., 0., 0.,
            feedback.glide_deploy, feedback.glide_rudder_deg,
            feedback.front_tank_m, feedback.rear_tank_m])
        observer_enabled = bool(p['native_v14'].get('pd_disturbance_observer', False))
        if observer_enabled:
            nominal = state_transition(x, command, dt, p, None, False)
            self.update_load(x, nominal, dt)
        lead=float(p['native_v14'].get('pd_prediction_lead_s',.04))
        pending=(self.previous_command if p['native_v14'].get('synchronize_foil_feedback',False)
                 and lead>0. else None)
        if pending is not None:
            # The native worker pipelines one complete sample while ROS
            # computes the next command. Predict with the command already
            # in flight, starting from the measured servo position.
            reach=float(p['native_v14'].get('surface_rate_deg_s',90.))*lead
            actual=actual+np.clip(pending['angles']-actual,-reach,reach)
            p['takeoff']['main_foil_total_incidence_deg']=actual[:4].tolist()
            command[3],command[9]=actual[4:]
            command[2]=pending['rpm']
            if paired:p['fixed_prop']['rpm']=pending['rpm']
        def derivative_with_load(y):
            derivative = state_transition(y, command, dt, p, None, False)
            derivative[6:9] += rotation_321(*y[3:6])[2] * self.load_estimate[0]
            derivative[9:12] += np.linalg.solve(euler_rate_matrix(*y[3:5]), self.load_estimate[1:])
            return derivative
        for _ in range(3 if lead>0. else 0):
            h = lead / 3
            first = derivative_with_load(x)
            x += h * derivative_with_load(x + h * first / 2)
        r = rotation_321(*x[3:6])
        e = euler_rate_matrix(*x[3:5])
        rates = np.r_[r[2] @ x[6:9], e @ x[9:12]]
        wrap = lambda a: math.atan2(math.sin(a), math.cos(a))
        velocity = r @ x[6:9]
        actual_course = math.atan2(velocity[1], velocity[0])
        horizontal_speed = max(math.hypot(*velocity[:2]), 1.)
        # Navigation reports body velocities: form the ground track with the
        # full attitude rotation before differentiating it. Course feedback
        # damps the delayed lateral motion of the flying hull.
        if self.previous_course is not None:
            measured_rate = wrap(actual_course - self.previous_course) / dt
            self.course_rate += dt / (.35 + dt) * (measured_rate - self.course_rate)
        self.previous_course = actual_course
        if self.course_reference is None:
            self.course_reference = actual_course
            self.bank_reference = float(x[3])
        # A slow hull must not accumulate a reference far ahead of its
        # actual track. Reacquire a newly tangent recovery arc immediately.
        if (abs(wrap(self.course_reference - actual_course)) > math.radians(20.)
                and abs(wrap(course - actual_course)) < math.radians(15.)):
            self.course_reference = actual_course
            self.reference_rate = self.course_rate
        step = float(np.clip(wrap(course - self.course_reference),
                             -math.radians(4) * dt, math.radians(4) * dt))
        self.course_reference += step
        self.course_reference = actual_course + float(np.clip(
            wrap(self.course_reference - actual_course), -math.radians(25.), math.radians(25.)))
        # LOS is updated more slowly than attitude control. Its finite
        # difference must be filtered, not doubled into alternating bank
        # demands every time a guidance packet arrives.
        self.reference_rate += dt / (.7 + dt) * (step / dt - self.reference_rate)
        turn = float(np.clip(self.reference_rate + .18 * wrap(self.course_reference - actual_course),
                             -math.radians(4), math.radians(4)))
        pitch_margin = float(np.clip((math.radians(3.)-abs(pitch-x[4]))/math.radians(2.),0.,1.))
        heave_margin = float(np.clip((.25-abs(rates[0]))/.15,0.,1.))
        turn_margin = min(pitch_margin,heave_margin)
        turn *= turn_margin
        # The V14 flying lateral mode couples sway and yaw through the
        # splayed foils; g*tan(bank)/speed alone overdrives its yaw response.
        # State feedback damps that mode before commanding the inner roll PD.
        bank = lateral_bank_reference(x[7], rates[3], turn, horizontal_speed)
        bank_step = float(np.clip(bank - self.bank_reference,
                                 -math.radians(4) * dt, math.radians(4) * dt))
        self.bank_reference += bank_step
        reference = np.array([np.clip((.4 / 2.8) * (down - x[2]), -.3, .3),
            (10. / 6) * (self.bank_reference - x[3]) + bank_step / dt,
            (1. / 2.5) * (pitch - x[4])])
        desired = np.r_[np.clip(np.array([2.8, 6., 2.5]) * (reference - rates[:3]),
                               [-1.5, -2., -.8], [1.5, 2., .8]),
                         np.clip(1.5 * (turn - rates[3]), -.3, .3)]
        acceleration = float(np.clip(.5 * (speed - x[6]), -.6, .6))
        angles, diag = allocate(x, command, p, actual, desired - self.load_estimate, dt,
            weights=(3., 12., 5.+25.*(1.-turn_margin), .1),
            rate=float(p['native_v14'].get('surface_rate_deg_s', 90.)), regularization=.01,
            surge_acceleration=acceleration,paired_thrust=paired)
        rpm = diag['propeller_rpm']
        self.previous_command=dict(angles=angles.copy(),rpm=float(rpm))
        diag['achieved_acceleration'] += self.load_estimate
        diag['desired_acceleration'] = desired
        diag['allocation_residual'] = diag['achieved_acceleration'] - desired
        diag.update(controller='cascade_pd_observer' if observer_enabled else 'cascade_pd', main_rudder_deg=float(angles[4]),
            glide_rudder_deg=float(angles[5]), bank_reference_rad=self.bank_reference,
            rate_reference=reference, actual_course_rad=actual_course,
            course_reference_rad=self.course_reference, course_rate_rad_s=self.course_rate,
            turn_reference_rad_s=turn, drift_angle_rad=wrap(actual_course - x[5]),
            turn_attitude_margin=turn_margin,
            current_input_used=False,
            integral_enabled=False, disturbance_observer_enabled=observer_enabled,
            load_observer_time_constant_s=.7, prediction_lead_s=lead,
            pending_command_prediction=pending is not None,
            load_estimate=self.load_estimate.copy())
        return rpm, angles[:4].tolist(), float(angles[5]), diag
