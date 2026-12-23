"""Measured-state phases for native V14 controlled reentry; no force law."""
import math
import numpy as np


class ControlledReentry:
    def __init__(self, flying_speed_mps=4., pitch_deg=-5., wet_depth_m=0., wet_fold_enable=False, wet_speed_mps=4., minimum_water_fraction=0.):
        self.flying_speed=float(flying_speed_mps)
        self.pitch=float(math.radians(pitch_deg))
        self.wet_depth=float(wet_depth_m)
        self.wet_fold_enable=bool(wet_fold_enable)
        self.wet_speed=float(wet_speed_mps)
        self.minimum_water_fraction=float(minimum_water_fraction)
        if not np.isfinite([self.flying_speed,self.pitch,self.wet_depth]).all() or self.flying_speed<=0:
            raise ValueError('Invalid controlled reentry configuration')
        self.reset()

    def reset(self):
        self.identity=None;self.phase='flying_attitude';self.settled_since=None
        self.last_time=None;self.wet_settled_since=None

    def update(self,identity,state,folds_deg,foil_depths_m,now,target_down_m,water_fraction=0.):
        if not identity or not np.isfinite([*state,*folds_deg,*foil_depths_m,now,target_down_m]).all():
            raise ValueError('Reentry requires current authority and finite measurements')
        if identity!=self.identity or (self.last_time is not None and now<self.last_time):
            self.reset();self.identity=identity
        self.last_time=now
        maximum=float(max(folds_deg));x=np.asarray(state)
        # Once the hull reaches the water plane, retain AUV attitude/yaw
        # control through heave oscillations. Do not switch propeller sets back.
        if self.phase.startswith('flying') and (x[2]>=self.wet_depth or min(folds_deg)<=45.):
            self.phase='wet'
        if self.phase=='flying_attitude':
            settled=(min(foil_depths_m)>.15 and abs(x[4]-self.pitch)<math.radians(2.)
                     and max(abs(x[9:12]))<.1)
            if settled:
                if self.settled_since is None:self.settled_since=now
                if now-self.settled_since>=1.:self.phase='flying_descent'
            else:self.settled_since=None
        if self.phase=='wet' and self.wet_fold_enable:
            ready=(x[2]>=self.wet_depth and abs(x[6])<=4.3
                   and max(abs(x[3:5]))<math.radians(5.) and max(abs(x[9:12]))<.1)
            if ready:
                if self.wet_settled_since is None:self.wet_settled_since=now
                if now-self.wet_settled_since>=1.:self.phase='wet_folding'
            else:self.wet_settled_since=None
        if self.phase in ('wet','wet_folding') and x[2]>=target_down_m-.15 and water_fraction>=self.minimum_water_fraction:self.phase='slow'
        if self.phase=='slow' and x[6]<2.2 and x[2]>=target_down_m-.15 and max(abs(x[9:12]))<.1:
            self.phase='folding'
        glide=self.phase.startswith('flying') or self.phase in ('wet','slow')
        return {'phase':self.phase,'glide':glide,
                'speed_mps':self.flying_speed if self.phase.startswith('flying') else (self.wet_speed if self.phase in ('wet','wet_folding') and maximum>10. else 1.5),
                'down_m':float(x[2]) if self.phase=='flying_attitude' else float(target_down_m),
                'pitch_rad':self.pitch if glide else 0.,
                'fold_deg':0. if self.phase in ('folding','wet_folding') else maximum}
