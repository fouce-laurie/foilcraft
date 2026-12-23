"""Land by reducing speed, retain attitude control, then fold and stop.

Standby does not authorize submerged AUV operation and does not require the
passive ballast tank to fill. Completion is confirmed from actuator feedback.
"""
import math
import numpy as np
from auv14.rigid_body import rotation_321


class NativeStandby:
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
