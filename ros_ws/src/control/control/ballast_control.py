"""ROS-independent water-volume allocation; physical limits remain explicit."""
from copy import deepcopy
import math
import numpy as np
from auv14.rigid_body import rotation_321



class TakeoffDrainGate:
    """Latch drain permission for one authorized transition after flow develops."""
    def __init__(self, minimum_fold_deg=0., minimum_speed_mps=0.):
        if not np.isfinite([minimum_fold_deg,minimum_speed_mps]).all() or min(minimum_fold_deg,minimum_speed_mps)<0:
            raise ValueError('Takeoff drain thresholds must be finite and nonnegative')
        self.minimum_fold_deg=float(minimum_fold_deg)
        self.minimum_speed_mps=float(minimum_speed_mps)
        self.reset()

    def reset(self):
        self.transition_id=None
        self.permitted=False

    def allow(self,transition_id,folds_deg,surge_mps):
        if transition_id!=self.transition_id:
            self.reset()
            self.transition_id=transition_id
        if not transition_id or not np.isfinite([*folds_deg,surge_mps]).all():
            return False
        if min(folds_deg)>=self.minimum_fold_deg and surge_mps>=self.minimum_speed_mps:
            self.permitted=True
        return self.permitted


def drain_complete(feedback,tolerance_fraction=.01):
    capacity=np.asarray(feedback.capacity_m3,float)
    remaining=np.asarray(feedback.drainable_volume_m3,float)
    return bool(feedback.valid and np.isfinite(capacity).all() and np.isfinite(remaining).all()
                and np.min(capacity)>0 and np.min(remaining)>=0
                and np.all(remaining<=capacity*tolerance_fraction))


def allocate(state,feedback,p,inputs,dt,dynamics,mode,target_depth,kp,kd,tolerance_fraction=.001,
             max_depth_rate=.15,volume_deadband_fraction=None,volume_response_time_s=4.,
             valve_phase_s=0.,valve_period_s=5.):
    volumes=np.asarray(feedback.water_volume_m3,float);capacity=np.asarray(feedback.capacity_m3,float)
    if volume_deadband_fraction is None:volume_deadband_fraction=tolerance_fraction
    cfg=p['drainage'];tol=capacity*volume_deadband_fraction
    if (not math.isfinite(volume_response_time_s) or volume_response_time_s<=0.
            or not math.isfinite(volume_deadband_fraction) or not 0.<=volume_deadband_fraction<.25):
        raise ValueError('Ballast volume response/deadband configuration is invalid')
    if (not math.isfinite(valve_period_s) or valve_period_s<=0.
            or not math.isfinite(valve_phase_s) or not 0.<=valve_phase_s<valve_period_s):
        raise ValueError('Ballast inlet pulse phase/period is invalid')
    if mode in ('S3','S4'):
        pumps=(np.asarray(feedback.drainable_volume_m3)>tol).astype(float)
        # Same 5-degree pitch entry envelope already used by the takeoff controller.
        # Pause the pump whose upward jet would increase the existing pitch error.
        from auv14.geometry import geometry_state,mass_properties
        geom=geometry_state(math.radians(inputs[0]),math.radians(inputs[1]),p)
        cg=mass_properties(geom,p)['cg_b']
        pitch=float(state[4])
        moments=np.empty(2)
        for i in range(2):
            outlet=(np.asarray(cfg['outlet_positions_b_m'][i]) if 'outlet_positions_b_m' in cfg else
                    np.asarray(cfg['centers_b_m'][i])+[0,0,cfg['dimensions_m'][i][2]/2])
            moment=np.cross(outlet-cg,-np.asarray(cfg['outlet_directions_b'][i]))[1]
            moments[i]=moment
            if abs(pitch)>math.radians(5) and moment*pitch>0:pumps[i]=0.
        if (mode=='S3' and p.get('native_v14',{}).get('model_version')==15
                and min(pumps)>0. and moments[0]*moments[1]<0.):
            # Jet reaction scales approximately with squared water flow.
            # Reduce the pump with the longer moment arm while both are wet.
            strongest=int(np.argmax(abs(moments)))
            pumps[strongest]*=math.sqrt(abs(moments[1-strongest]/moments[strongest]))
        return pumps,[False,False],True,'draining for FOIL; remaining L='+str((1000*np.asarray(feedback.drainable_volume_m3)).round(2).tolist())
    R=rotation_321(*state[3:6]);nu=np.asarray(state[6:]);down_speed=float(R[2]@nu[:3])
    # Ballast is a slow trim actuator. Preserve the existing PD gains while
    # bounding its requested depth rate, rather than demanding an instant step.
    reference_rate=float(np.clip(kp/max(kd,1e-9)*(target_depth-state[2]),-max_depth_rate,max_depth_rate))
    desired=float(np.clip(kd*(reference_rate-down_speed),-2.,2.))
    def acceleration(params):
        derivative,diag=dynamics(state,inputs,max(dt,.001),params)
        az=float(R[2]@(derivative[6:9]+np.cross(nu[3:],nu[:3])))
        return az
    settled=deepcopy(p)
    # Predict retained-water trim after the pump pulse; the actual jet still
    # acts in the plant and the fast attitude allocator. It is not static buoyancy.
    settled['drainage']['pump_wrench_b']=[0.]*6
    base=acceleration(settled)
    # Bounded finite difference of water volume in the same vehicle model.
    room=capacity-volumes;direction=1.
    if room.sum()<capacity.sum()*.001:room=volumes.copy();direction=-1.
    if room.sum()<=1e-10:return np.zeros(2),[False,False],False,'no water-volume authority'
    epsilon=min(float(room.sum()/2),float(capacity.sum()*.001))
    weights=room/room.sum();delta=direction*epsilon*weights
    perturbed=deepcopy(settled);perturbed['drainage']['volumes_m3']=(volumes+delta).tolist()
    slope=(acceleration(perturbed)-base)/(direction*epsilon)
    if not math.isfinite(slope) or abs(slope)<1e-7:
        return np.zeros(2),[False,False],False,'water-volume model has insufficient depth authority'
    requested=float(volumes.sum()+(desired-base)/slope)
    target_total=float(np.clip(requested,0,capacity.sum()))
    change=target_total-volumes.sum()
    available=capacity-volumes if change>=0 else np.asarray(feedback.drainable_volume_m3)
    if available.sum()>0:targets=volumes+change*available/available.sum()
    else:targets=volumes.copy()
    targets=np.clip(targets,0,capacity)
    error=targets-volumes;pumps=np.zeros(2);valves=[False,False]
    for i in range(2):
        if error[i]<-tol[i]:
            # Do not make the pump chase each new target in one control tick.
            # The depth controller sees the water mass only after it has moved;
            # the previous full-flow command crossed its target before the next
            # 20 Hz feedback sample and repeatedly reversed the desired mass.
            pumps[i]=float(np.clip(-error[i]/(cfg['pump_flow_m3_s'][i]*volume_response_time_s),0,1))
        elif error[i]>tol[i]:
            # Inlet valves are binary. Use a slow pulse window to limit their
            # average flow without changing the provisional rated flow in the
            # plant model. This is a control smoothing assumption, not pump or
            # valve calibration.
            duty=float(np.clip(error[i]/(cfg['fill_flow_m3_s'][i]*volume_response_time_s),0,1))
            valves[i]=valve_phase_s<duty*valve_period_s
    target_clipped=abs(requested-target_total)>=float(sum(tol))
    movement_limited=change<0 and -change>float(sum(available))+float(sum(tol))
    valve_no_flow=any(valves[i] and feedback.net_flow_m3_s[i]<=0 for i in range(2))
    pump_no_flow=any(pumps[i]>0 and feedback.pump_flow_m3_s[i]<=0 for i in range(2))
    authority=not (target_clipped or movement_limited or valve_no_flow or pump_no_flow)
    status='转换配平；目标水量='+str((1000*targets).round(2).tolist())+' L'
    if target_clipped:
        status+='；请求超出模型舱容范围，目标已限幅'
    if movement_limited:
        status+='；当前可调水量不足或吸口不可用'
    if valve_no_flow or pump_no_flow:
        status+='；执行器反馈未显示所需流量'
    if not authority:
        status+='；垂向调节由水翼分配器继续输出，实际效能随航速变化'
    return pumps,valves,authority,status
