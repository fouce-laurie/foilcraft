"""S5 回潜和停止待命。两条路径各自保存状态和完成条件。"""
import math
import numpy as np
from auv14.rigid_body import rotation_321


class NativeReentry:
    """V15 依靠滑行和被动灌水入水，V14 保留按航速和深度调度的回收策略。"""

    def __init__(self, speed_mps=10., water_fraction=.99, pitch_rate_deg_s=1.,
                 fold_rate_deg_s=3., v15_flooding=False):
        if not math.isfinite(speed_mps) or not 0. < speed_mps <= 10.:
            raise ValueError('Reentry speed must be finite and in (0, 10] m/s')
        if not math.isfinite(water_fraction) or not .95 <= water_fraction <= 1.:
            raise ValueError('Reentry water fraction must be in [0.95, 1]')
        self.speed = float(speed_mps)
        self.minimum_water = float(water_fraction)
        if not math.isfinite(pitch_rate_deg_s) or not 0. < pitch_rate_deg_s <= 2.:
            raise ValueError('Reentry pitch reference rate must be in (0, 2] deg/s')
        self.pitch_rate = math.radians(pitch_rate_deg_s)
        if not math.isfinite(fold_rate_deg_s) or not 0.<fold_rate_deg_s<=10.:
            raise ValueError('Reentry fold reference rate must be in (0, 10] deg/s')
        self.fold_rate=float(fold_rate_deg_s)
        self.v15_flooding=bool(v15_flooding)
        self.reset()

    def reset(self):
        self.identity = None
        self.last_time = None
        self.phase = 'attitude'
        self.settled_since = None
        self.hold_fold = 0.
        self.pitch_reference = None
        self.speed_reference = None
        self.authority_speed_floor=1.5
        self.descent_stall_s=0.
        self.fold_reference=None

    def update(self, identity, state, folds_deg, foil_depths_m, now,
               target_down_m, water_fraction, heave_residual_mps2=0., cg_immersed=None):
        x = np.asarray(state, float)
        folds = np.asarray(folds_deg, float)
        depths = np.asarray(foil_depths_m, float)
        if (not identity or x.shape != (12,) or folds.shape != (2,)
                or depths.shape != (2,)
                or not np.isfinite(np.r_[x, folds, depths, now, target_down_m, water_fraction,heave_residual_mps2]).all()
                or not 0. <= water_fraction <= 1. or np.any(folds < 0.)
                or np.any(folds > 50.01)):
            raise ValueError('Reentry requires finite, current measured state and ballast')
        if self.v15_flooding and not isinstance(cg_immersed, (bool, np.bool_)):
            raise ValueError('V15 recovery requires measured CG immersion')
        if identity != self.identity or (self.last_time is not None and now < self.last_time):
            self.reset()
            self.identity = identity
            self.hold_fold = float(max(folds))
            self.fold_reference=self.hold_fold
            # An early aborted takeoff is already an AUV. Do not accelerate it
            # to the flying recovery speed or reopen its folded mechanisms.
            if self.hold_fold <= 1.:
                self.phase = 'folding'
            elif not self.v15_flooding and water_fraction >= self.minimum_water and x[2] >= target_down_m - .15:
                self.phase = 'slow'
            elif x[2] >= 0. or min(folds) <= 45.:
                self.phase = 'flood'
        dt=.02 if self.last_time is None else float(np.clip(now-self.last_time,0.,.2))
        self.last_time = float(now)
        vertical_speed=(-math.sin(x[4])*x[6]+math.cos(x[4])*
                        (math.sin(x[3])*x[7]+math.cos(x[3])*x[8]))
        quiet = (max(abs(x[9:12])) < .1 and max(abs(x[3:5]))<math.radians(5.)
                 and abs(vertical_speed)<.15)
        if self.phase == 'attitude':
            ready = min(depths) > .15 and abs(x[4]) < math.radians(2.) and quiet
            if ready:
                if self.settled_since is None:
                    self.settled_since = now
                if now - self.settled_since >= 1.:
                    self.phase = 'descent'
                    self.settled_since = None
            else:
                self.settled_since = None
        if self.phase == 'descent' and x[2] >= 0.:
            self.phase = 'flood'
        if self.v15_flooding:
            fold_ready = (cg_immersed and water_fraction >= self.minimum_water
                          and np.linalg.norm(x[6:9]) < 2.2)
            if fold_ready and quiet:
                self.phase = 'folding'
        else:
            if (self.phase == 'flood' and x[2] >= target_down_m - .25
                    and water_fraction >= self.minimum_water and quiet):
                self.phase = 'slow'
            fold_ready = abs(x[6]) < 2.2
            if self.phase == 'slow' and fold_ready and x[2] >= target_down_m - .15 and quiet:
                self.phase = 'folding'
        if self.phase=='folding' and quiet and fold_ready:
            # The mechanism may move much faster than the safe recovery
            # reference. Fold gradually and pause on disturbed attitude/speed
            # rather than stepping the entire linkage to zero at once.
            self.fold_reference=max(0.,min(self.fold_reference,float(max(folds)))-self.fold_rate*dt)
        deployed = self.phase != 'folding'
        pitch = -math.radians(float(np.clip(12. * (x[2] + .2), 0., 6.))) * (1. - 2. / 3. * water_fraction)
        if self.v15_flooding:
            pitch = -math.radians(float(np.clip(12. * (x[2] + .06), 0., 2.)))
        # The old schedule kept commanding nose-down pitch at and beyond the
        # final AUV depth throughout a long deceleration. Start arresting the
        # descent ahead of the target, using measured vertical speed; retain
        # the immersion attitude while the hull is still near the surface.
        level_weight=float(np.clip((x[2]-(target_down_m-.5))/.5,0.,1.))
        arrest_pitch=float(np.clip(-.05*(target_down_m-x[2])+.8*vertical_speed,
                                   -math.radians(2.),math.radians(4.)))
        pitch=(1.-level_weight)*pitch+level_weight*arrest_pitch
        if self.pitch_reference is None:
            self.pitch_reference=float(x[4])
        step=float(np.clip(pitch-self.pitch_reference,-self.pitch_rate*dt,self.pitch_rate*dt))
        self.pitch_reference+=step
        if self.v15_flooding:
            # Match measured surge for the inverse without requesting acceleration.
            self.speed_reference = float(x[6])
            self.authority_speed_floor = 0.
        else:
            self._v14_speed(x, target_down_m, water_fraction, vertical_speed, heave_residual_mps2, dt)
        # Holding the measured hull depth can deadlock the immersion gate:
        # a settled foil just above 0.15 m never becomes ready. Approach a
        # small immersion reserve without bypassing the attitude/rate dwell.
        attitude_down = float(x[2]) + float(np.clip(.18 - min(depths), 0., .05))
        descent_down=min(float(target_down_m),float(x[2])+.2)
        if self.v15_flooding and self.phase=='flood':
            # The lower inlets admit water before the hull-top vent is wet.
            # Hold it immersed until retained water reduces the lift demand.
            flood_depth=.30+(target_down_m-.30)*float(np.clip((water_fraction-.15)/.65,0.,1.))
            descent_down=min(descent_down,flood_depth)
        # Limit the moving depth reference to about 0.03 m/s steady descent
        # under the heave PD law. The waterline trim changes faster than the
        # rate-limited surfaces can follow if the hull is driven down at once.
        down = (min(float(target_down_m), attitude_down) if self.phase == 'attitude'
                else descent_down if deployed else float(target_down_m))
        if self.v15_flooding and x[2] < 0.:
            down = float(x[2])
        return dict(phase=self.phase, glide=deployed,
                    authority_speed_floor_mps=self.authority_speed_floor,
                    speed_mps=self.speed_reference,
                    down_m=down,
                    pitch_rad=self.pitch_reference if deployed else 0.,
                    pitch_reference_rate_rad_s=step/dt if deployed and dt>0. else 0.,
                    fold_deg=self.hold_fold if deployed else self.fold_reference,
                    paired_thrust=True, attitude_priority=deployed,
                    depth_via_pitch=not deployed)

    def _v14_speed(self, x, target_down_m, water_fraction, vertical_speed, heave_residual_mps2, dt):
        # The fourth-root curve retains more hydrodynamic reserve than the
        # square-root force balance during changing pitch and buoyancy.
        # Schedule its reserve from measured missing ballast, rather than a
        # fixed low speed that cannot immerse the dry positively buoyant hull.
        # Retain attitude authority until measured low speed allows folding.
        if self.speed_reference is None:
            # Start from measured flight speed even when the configured entry
            # speed is lower. Clipping to that setting here bypassed the slew
            # limit at the first S5 sample and applied a deceleration step.
            self.speed_reference = min(10., max(1.5, float(x[6])))
        target_speed = (self.speed if self.phase in ('attitude', 'descent') else
                        max(1.5,self.speed*(max(0.,1.-water_fraction)/.99)**.25)
                        if self.phase == 'flood' else 1.5)
        needs_descent=(self.phase in ('descent','flood') and x[2]<target_down_m-.15)
        self.descent_stall_s=(self.descent_stall_s+dt if needs_descent and abs(vertical_speed)<.015 else 0.)
        lacks_force=(heave_residual_mps2<-.025 and vertical_speed<.03)
        if needs_descent and (lacks_force or self.descent_stall_s>=3. or vertical_speed<-.03):
            # Reducing speed blindly can strand a positively buoyant hull with
            # its vent above water. Restore only the flow needed to continue
            # immersion, with the same bounded reference acceleration.
            self.authority_speed_floor=min(10.,max(self.authority_speed_floor,float(x[6]))+.3*dt)
        else:
            self.authority_speed_floor=max(1.5,self.authority_speed_floor-.05*dt)
        if needs_descent:target_speed=max(target_speed,self.authority_speed_floor)
        # Preserve flow over the deployed foils until measured ballast and
        # attitude permit slowing. Avoid a speed step at the waterline.
        self.speed_reference += float(np.clip(target_speed-self.speed_reference,
                                              -.25*dt, .25*dt))


def coast_damping(state, feedback, foils, dt, surface_rate, deployed):
    """V15 low-speed coast damping. Retain collective pitch control.

    Damp measured sway/yaw while the small tail is still exposed. At low
    dynamic pressure a yaw inverse can leave a persistent differential flap.
    Slew from feedback, including during the first sample of folding.
    """
    limit = min(90., surface_rate) * dt
    def slew(actual, target):
        return float(actual + np.clip(target - actual, -limit, limit))

    target = np.repeat(np.mean(np.asarray(foils).reshape(2, 2), axis=1), 2)
    surfaces = [slew(a, b) for a, b in zip(feedback.foil_deg, target)]
    rudder = float(np.clip((1200.*state[11] - 600.*state[7]) /
                           max(.1, state[6]), -20., 20.))
    return (surfaces, slew(feedback.rudder_deg, rudder),
            slew(feedback.glide_rudder_deg, rudder if deployed else 0.))


class NativeStandby:
    """减速、保持姿态并收翼停推。待命不授权水下航行。"""

    def __init__(self, deceleration=.1, fold_rate=3.):
        if not math.isfinite(deceleration) or not 0. < deceleration <= .25:
            raise ValueError('Standby deceleration must be in (0, .25] m/s²')
        self.deceleration = deceleration
        self.fold_rate = fold_rate
        self.reset()

    def reset(self):
        self.identity = None
        self.last_time = None
        self.speed_reference = None
        self.fold_reference = None
        self.phase = 'landing'

    def update(self, identity, state, folds, now):
        x = np.asarray(state, float)
        folds = np.asarray(folds, float)
        if (not identity or x.shape != (12,) or folds.shape != (2,)
                or not np.isfinite(np.r_[x, folds, now]).all()):
            raise ValueError('Standby requires finite measured navigation and folds')
        if self.identity != identity or (self.last_time is not None and now < self.last_time):
            self.reset()
            self.identity = identity
            self.speed_reference = max(0., float(x[6]))
            self.fold_reference = float(max(folds))
            if self.fold_reference < 1.:
                self.phase = 'stopping'
        dt = .02 if self.last_time is None else float(np.clip(now-self.last_time, 0., .2))
        self.last_time = now
        vertical = float(rotation_321(*x[3:6])[2] @ x[6:9])
        quiet = (max(abs(x[3:5])) < math.radians(5.)
                 and max(abs(x[9:12])) < .05 and abs(vertical) < .1)
        # Keep flow over all four surfaces until low speed and the measured
        # landing attitude permit folding. AUV entry already has folded wings.
        if (self.phase == 'landing' and self.speed_reference <= 1.6
                and abs(x[6]) < 2. and x[2] > -.15 and quiet):
            self.phase = 'folding'
        if self.phase == 'folding' and quiet and abs(x[6]) < 2.:
            self.fold_reference = max(0., min(self.fold_reference, float(max(folds)))
                                      - self.fold_rate*dt)
            if self.fold_reference < .1 and max(folds) < 1.:
                self.phase = 'stopping'
        target = 0. if self.phase == 'stopping' else 1.5
        # Pause further loss of control authority during a large attitude or
        # vertical-rate disturbance. Never accelerate back to flying speed.
        decelerate = max(abs(x[3:5])) < math.radians(8.) and abs(vertical) < .35
        if decelerate or target > self.speed_reference:
            self.speed_reference += float(np.clip(target-self.speed_reference,
                -self.deceleration*dt, self.deceleration*dt))
        return dict(phase=self.phase, speed_mps=self.speed_reference,
                    down_m=float(x[2]), pitch_rad=0.,
                    fold_deg=self.fold_reference, glide=max(folds) > 1.,
                    force_zero_thrust=self.phase == 'stopping' and self.speed_reference < .05,
                    settled=quiet)
