"""Device ABI mapping only. All forces and integration remain in original V14."""
import math
import threading
import time


def finite(values):
    return all(math.isfinite(float(v)) for v in values)


def stamp_seconds(header):
    return header.stamp.sec+header.stamp.nanosec*1e-9


class CommandBank:
    def __init__(self, timeout=.75):
        self.lock=threading.RLock();self.timeout=timeout
        # V1.1 顺序：惯导、DVL、前后驱动舱、前后舵机、推进器1/2。
        self.power = [True]*8
        self.power_token = ''
        self.owner='ros';self.actuator=None;self.ballast=None
        self.actuator_at=self.ballast_at=0.;self.emergency=False
        self.last_applied={};self.applied=0;self.received=0;self.rejected=0
        self.applied_timing={};self.inactive_applications=0;self.last_inactive_model_time=None

    def receive_actuator(self,msg,sim_time):
        values=[msg.propeller_rpm,msg.fixed_propeller_rpm,msg.front_fold_deg,msg.rear_fold_deg,*msg.foil_deg,msg.rudder_deg,msg.front_tank_m,msg.rear_tank_m,msg.glide_deploy,msg.glide_rudder_deg]
        valid=(msg.header.frame_id=='base_link' and finite(values) and
               -.05<=sim_time-stamp_seconds(msg.header)<=self.timeout)
        with self.lock:
            if not valid:self.actuator=None;self.rejected+=1;return
            self.actuator=msg;self.actuator_at=time.monotonic();self.received+=1

    def receive_ballast(self,msg,sim_time):
        valid=(finite(msg.drain_fraction) and all(0<=v<=1 for v in msg.drain_fraction)
               and -.05<=sim_time-stamp_seconds(msg.header)<=self.timeout)
        with self.lock:
            if valid:self.ballast=msg;self.ballast_at=time.monotonic()
            else:self.ballast=None;self.rejected+=1

    def receive_safety(self,msg,sim_time):
        if -.05<=sim_time-stamp_seconds(msg.header)<=self.timeout:
            with self.lock:
                self.emergency=bool(msg.emergency_stop)
                if self.emergency:self.actuator=None;self.ballast=None

    def set_owner(self,owner):
        if owner not in ('ros','manual'):raise ValueError('控制来源必须为 ros 或 manual')
        with self.lock:
            # ROS observations/commands continue while manual ownership is
            # active. Keep a fresh command across takeover; freshness and
            # emergency checks still gate application in request(). Clearing
            # it here applied a spurious zero-flap pulse to a trimmed craft.
            self.owner=owner

    def request(self,packet,parameters):
        with self.lock:
            if self.owner=='manual' and not self.emergency:return None
            now=time.monotonic();msg=self.actuator
            fresh=bool(msg is not None and now-self.actuator_at<=self.timeout and
                       -.05<=1+packet['time']-stamp_seconds(msg.header)<=self.timeout)
            active=bool(fresh and msg.enabled and not self.emergency)
            current=packet['command']
            command={'fold_front_deg':current['fold_front_deg'],'fold_rear_deg':current['fold_rear_deg'],
                'folding_prop_rpm':0.,'fixed_prop_rpm':0.,'rudder_deg':0.,
                'piston_front_m':current['piston_front_m'],'piston_rear_m':current['piston_rear_m'],
                'glide_rudder_deg':0.,'main_flap_deg':[0.]*4,'side_wing_rotation_deg':[0.,0.],
                'pump_front':0.,'pump_rear':0.,'pump_front_enable':0.,'pump_rear_enable':0.}
            if active:
                installation=parameters['geom']['main_wing_installation_deg']
                limit=parameters['main_wings']['flap']['limit_deg']
                stroke=float(parameters['piston']['stroke_max_m'])
                command.update(fold_front_deg=min(50.,max(0.,msg.front_fold_deg)),fold_rear_deg=min(50.,max(0.,msg.rear_fold_deg)),
                    folding_prop_rpm=msg.propeller_rpm,fixed_prop_rpm=msg.fixed_propeller_rpm,rudder_deg=msg.rudder_deg,
                    piston_front_m=min(stroke,max(0.,msg.front_tank_m)),piston_rear_m=min(stroke,max(0.,msg.rear_tank_m)),
                    glide_rudder_deg=msg.glide_rudder_deg,
                    main_flap_deg=[min(float(l),max(-float(l),float(v)-float(i))) for v,i,l in zip(msg.foil_deg,installation,limit)])
            for i, end in enumerate(('front', 'rear')):
                if not self.power[2+i]:
                    command['fold_'+end+'_deg'] = current['fold_'+end+'_deg']
                    command['piston_'+end+'_m'] = current['piston_'+end+'_m']
                if not self.power[4+i]:
                    pair = slice(2*i, 2*i+2)
                    command['main_flap_deg'][pair] = current['main_flap_deg'][pair]
                if not self.power[6+i]:
                    command[('folding_prop_rpm','fixed_prop_rpm')[i]] = 0.
            if not self.power[5]:
                command['rudder_deg'] = current['rudder_deg']
            ballast=self.ballast
            if (active and ballast is not None and ballast.enabled and now-self.ballast_at<=self.timeout
                    and -.05<=1+packet['time']-stamp_seconds(ballast.header)<=self.timeout):
                command.update(pump_front=float(ballast.drain_fraction[0]),pump_rear=float(ballast.drain_fraction[1]),pump_front_enable=1.,pump_rear_enable=1.)
            self.applied_timing={'active':active,'model_time_s':float(packet['time']),
                'source_stamp_s':stamp_seconds(msg.header) if msg is not None else None,
                'source_age_s':1.+float(packet['time'])-stamp_seconds(msg.header) if msg is not None else None}
            if not active:
                self.inactive_applications+=1;self.last_inactive_model_time=float(packet['time'])
            self.last_applied=command;self.applied+=1
            result={'command':command,'servo':True,'dt':.02}
            # Missing/disabled/emergency commands preserve the measured mount;
            # stopping propulsion must not trigger a second geometry change.
            if active:result['prop_pair_lowered']=bool(getattr(msg,'prop_pair_lowered',False))
            return result

    def status(self):
        with self.lock:
            return {'power_state':self.power.copy(),'power_token':self.power_token,'owner':self.owner,'emergency_stop':self.emergency,
                'command_fresh':self.actuator is not None and time.monotonic()-self.actuator_at<=self.timeout,
                'commands_received':self.received,'commands_applied':self.applied,'commands_rejected':self.rejected,
                'last_applied':self.last_applied,'applied_timing':self.applied_timing,
                'inactive_command_applications':self.inactive_applications,'last_inactive_model_time_s':self.last_inactive_model_time,'connected_volume':True,'independent_inlet_valves':False,
                'unsupported_fields':['glide_deploy','ballast.inlet_open'],
                'batch_interval_s':.02,'clock_offset_s':1.}
