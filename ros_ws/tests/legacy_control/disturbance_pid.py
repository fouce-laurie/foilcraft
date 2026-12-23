"""Cascaded PI with an acceleration residual observer and native allocation.

The model supplies rapid state feedback; a filtered measured-minus-predicted
acceleration estimates unmeasured aggregate loads. No current sample is used.
"""
from copy import deepcopy
import math
import numpy as np
from auv14.rigid_body import rotation_321,euler_rate_matrix
from auv14.dynamics import state_transition
from control.control_allocation import allocate,speed_rpm


class DisturbancePID:
    def __init__(self, parameters):
        self.parameters=parameters
        self.reset()

    def reset(self):
        self.previous_rates=None
        self.integral=np.zeros(3)
        self.speed_integral=0.
        self.course_integral=0.
        self.course_reference=None
        self.bank_reference=None
        self.previous_model=None
        self.load_estimate=np.zeros(4)

    def speed_command(self,x,feedback,speed,dt,angles,paired=False):
        error=float(speed-x[6])
        self.speed_integral=float(np.clip(self.speed_integral+.1*error*dt,-.4,.4))
        target=float(np.clip(.5*error+self.speed_integral,-.6,.6))
        p=deepcopy(self.parameters);p['env']['current_n']=[0.,0.,0.];p['fixed_prop']['rpm']=0.
        p['takeoff']['main_foil_total_incidence_deg']=angles.tolist()
        u=np.array([feedback.front_fold_deg,feedback.rear_fold_deg,feedback.propeller_rpm,0.,0.,0.,0.,0.,1.,0.,feedback.front_tank_m,feedback.rear_tank_m])
        return speed_rpm(x,u,p,dt,target,paired=paired)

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
            self.load_estimate+=dt/(.2+dt)*(np.clip(residual,[-3.,-10.,-3.,-3.],[3.,10.,3.,3.])-self.load_estimate)
        self.previous_rates=rates.copy();self.previous_model=nominal.copy()
        return self.load_estimate.copy()

    def compute(self,state,feedback,speed,down,course,dt,pitch,paired=False):
        x=np.asarray(state,float).copy();dt=float(np.clip(dt,.005,.1));p=deepcopy(self.parameters)
        p['env']['current_n']=[0.,0.,0.]
        p['fixed_prop']['rpm']=float(getattr(feedback,'fixed_propeller_rpm',0.))
        p['takeoff']['main_foil_total_incidence_deg']=list(feedback.foil_deg)
        # Observe the measured surfaces during recentering. Only the target
        # allocation and the speed solve assume both rudders at neutral.
        actual=np.r_[feedback.foil_deg,feedback.rudder_deg,feedback.glide_rudder_deg]
        command=np.array([feedback.front_fold_deg,feedback.rear_fold_deg,feedback.propeller_rpm,0.,0.,0.,0.,0.,1.,0.,feedback.front_tank_m,feedback.rear_tank_m])
        command[3],command[9]=actual[4:]
        derivative=state_transition(x,command,dt,p,None,False)
        self.update_load(x,derivative,dt)
        # Predict the measured state through one sensor/command transport gap.
        for _ in range(3):
            h=.04/3
            def derivative_with_load(y):
                d=state_transition(y,command,dt,p,None,False)
                r=rotation_321(*y[3:6]);e=euler_rate_matrix(*y[3:5])
                d[6:9]+=r.T@np.array([0.,0.,self.load_estimate[0]])
                d[9:12]+=np.linalg.solve(e,self.load_estimate[1:])
                return d
            k=derivative_with_load(x);x+=h*derivative_with_load(x+h*k/2)
        r=rotation_321(*x[3:6]);e=euler_rate_matrix(*x[3:5]);rates=np.r_[r[2]@x[6:9],e@x[9:12]]
        wrap=lambda a:math.atan2(math.sin(a),math.cos(a))
        course_actual=x[5]+math.atan2(x[7],max(abs(x[6]),.1))
        if self.course_reference is None:self.course_reference=course_actual;self.bank_reference=float(x[3])
        step=float(np.clip(wrap(course-self.course_reference),-math.radians(10)*dt,math.radians(10)*dt));self.course_reference+=step
        error_course=wrap(self.course_reference-course_actual)
        self.course_integral=float(np.clip(self.course_integral+.01*error_course*dt,-.02,.02))
        turn=float(np.clip(2*step/dt+.6*error_course+self.course_integral,-math.radians(8),math.radians(8)))
        bank=float(np.clip(math.atan2(max(x[6],0.)*turn,9.81),-math.radians(8),math.radians(8)))
        bank_step=float(np.clip(bank-self.bank_reference,-math.radians(4)*dt,math.radians(4)*dt));self.bank_reference+=bank_step
        reference=np.array([np.clip((.4/2.8)*(down-x[2]),-.3,.3),(10./6)*(self.bank_reference-x[3])+bank_step/dt,(1./2.5)*(pitch-x[4])])
        error=reference-rates[:3];raw=np.array([2.8,6.,2.5])*error+self.integral
        desired=np.r_[np.clip(raw,[-1.5,-2.,-.8],[1.5,2.,.8]),np.clip(1.5*(turn-rates[3]),-.3,.3)]
        angles,diag=allocate(x,command,p,actual,desired-self.load_estimate,dt,weights=(3.,12.,5.,.1),rate=float(p['native_v14'].get('surface_rate_deg_s',90.)),regularization=.01,foil_only=True)
        achieved=diag['achieved_acceleration']+self.load_estimate
        self.integral+=dt*(np.array([.1,.2,.1])*error+2*(achieved[:3]-raw));self.integral=np.clip(self.integral,[-.5,-.5,-.5],[.5,.5,.5])
        rpm=self.speed_command(x,feedback,speed,dt,angles[:4],paired=paired)
        diag.update(controller='disturbance_cascade_pid',main_rudder_deg=float(angles[4]),glide_rudder_deg=float(angles[5]),bank_reference_rad=self.bank_reference,rate_reference=reference,rate_error=error,integral=self.integral.copy(),desired_acceleration=desired,achieved_acceleration=achieved,allocation_residual=achieved-desired,load_estimate=self.load_estimate.copy(),current_input_used=False)
        return rpm,angles[:4].tolist(),float(angles[5]),diag
