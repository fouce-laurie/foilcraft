"""Lateral damping for the original V14 deployed foils near 10 m/s.

After the inner roll loop balances foil torque, the original RHS linearization
for [sway m/s, yaw rad/s] is A=[[-.2884,-9.5242],[.01523,-.5474]],
B=[1.0919,1.6422] per bank radian. Place this pair near [-.8,-1.0]
instead of assuming an aircraft's speed/g bank-to-turn relationship. The
independent yaw authority of the flying surfaces is very small; attempting to
invert it drives diagonal flaps to their limits. This reference retains the
bounded roll/depth/pitch allocation and uses measured navigation only.
"""
import math
import numpy as np


def lateral_bank_reference(sway, yaw_rate, turn_rate, horizontal_speed):
    scale = max(float(horizontal_speed), 1.) / 10.
    bank = scale * (1.632 * turn_rate - .596 * yaw_rate) + .0136 * sway
    return float(np.clip(bank, -math.radians(6.), math.radians(6.)))
