"""Fresh, frame-checked underwater current samples; no air-mode holdover."""
import math
import numpy as np


class CurrentFeedback:
    def __init__(self, timeout=.5):
        self.timeout = float(timeout)
        self.sample = None

    def update(self, stamp, frame, vector, now):
        self.sample = None
        a = np.asarray(vector, float)
        if (frame != 'map_ned' or a.shape != (3,) or not np.isfinite(a).all()
                or not math.isfinite(stamp) or stamp <= 0.
                or not -.05 <= now-stamp <= self.timeout or np.linalg.norm(a)>3.):
            return False
        self.sample = (float(stamp), a.copy())
        return True

    def value(self, now, underwater, enabled_mode):
        if not underwater or not enabled_mode:
            return np.zeros(3), False
        if self.sample is None or not -.05 <= now-self.sample[0] <= self.timeout:
            self.sample = None
            return np.zeros(3), False
        return self.sample[1].copy(), True
