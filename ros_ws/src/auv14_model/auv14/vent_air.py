"""Vent-air estimate from measured pose/water and the selected vent law.

Air content is an estimate, never a measured plant state. An implicit scalar
step handles the fast gas outlet without an explicit-step pressure collapse.
"""
import math
import numpy as np
from scipy.optimize import brentq
from .rigid_body import rotation_321
from .v14_native import runtime
from .dynamics import state_transition


class VentAirEstimate:
    def __init__(self):
        self.last_time=None
        self.air=None
        self.void=None

    def update(self,parameters,state,feedback,now):
        p=parameters;cfg=p['native_v14']
        if cfg.get('model_version')==15:
            from .v15_native import runtime as runtime_v15
            _,packed,layout=runtime_v15()
        else:
            _,packed,layout=runtime()
        def value(key):
            offset,count=layout[key]
            return np.asarray(cfg.get('parameter_overrides',{}).get(key,packed[offset:offset+count]),float).reshape(-1)
        x=np.asarray(state,float)
        capacity=float(value('flood.capacity_m3')[0])
        void=max(0.,capacity-sum(p['drainage']['volumes_m3']))
        normal=rotation_321(*x[3:6])[2]
        depth=float(x[2]+normal@value('flood.vent.position_b'))
        projection=float(value('flood.vent.diameter_m')[0])*math.sqrt(max(0.,1.-float(normal@value('flood.vent.outward_normal_b'))**2))
        width=max(projection,float(value('flood.vent.boundary_width_m')[0]))
        wet=float(np.clip(.5+depth/width,0.,1.))
        if self.last_time is None or now<self.last_time:
            # Cold submerged startup: infer hydrostatic pressure, not a
            # permanently atmospheric air pocket. No plant pressure is read.
            pressure_ratio=1.+float(value('env.rho')[0]*value('env.g')[0])*max(depth,0.)/float(value('flood.atmosphere_pressure_Pa')[0])
            self.air=void*(pressure_ratio if wet==1. else 1.)
        elif now>self.last_time:
            dt=min(float(now-self.last_time),.2)
            if wet<1.:
                relaxation=float(value('flood.air_relaxation_s')[0])
                self.air=max(0.,void+(self.air-self.void)*math.exp(-(1.-wet)*dt/relaxation))
            elif self.air>0.:
                u=np.array([feedback.front_fold_deg,feedback.rear_fold_deg,
                    feedback.propeller_rpm,feedback.rudder_deg,0.,0.,0.,0.,
                    feedback.glide_deploy,feedback.glide_rudder_deg,
                    feedback.front_tank_m,feedback.rear_tank_m])
                held=dict(p,takeoff=dict(p['takeoff']),fixed_prop=dict(p['fixed_prop']),native_v14=dict(cfg))
                held['takeoff']['main_foil_total_incidence_deg']=list(feedback.foil_deg)
                held['fixed_prop']['rpm']=feedback.fixed_propeller_rpm
                cache={};previous=self.air
                def residual(air):
                    held['native_v14']['air_content_m3']=float(air)
                    _,diag=state_transition(x,u,dt,held,None,True,evaluation_cache=cache)
                    return air-previous-dt*float(diag['water_air_derivative'][1])
                self.air=float(brentq(residual,0.,previous,xtol=1e-10,maxiter=40))
        self.last_time=float(now);self.void=void
        cfg['air_content_m3']=float(self.air)
        return float(self.air)
