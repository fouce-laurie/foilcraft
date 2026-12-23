"""ROS device/sensor transport embedded in the original model coordinator."""
import json
import math
import threading
import time
import rclpy
from rclpy.node import Node
from rclpy.clock import Clock,ClockType
from rclpy.executors import ExternalShutdownException, SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data,QoSProfile,DurabilityPolicy
from rosgraph_msgs.msg import Clock as ClockMessage
from geometry_msgs.msg import TwistWithCovarianceStamped,Vector3Stamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu,NavSatFix,NavSatStatus
from std_msgs.msg import Empty,String
from vehicle_interfaces.msg import ActuatorCommand,ActuatorFeedback,BallastCommand,BallastState,SafetyCommand,DepthMeasurement,NavigationStatus
from .contracts import CommandBank


def quaternion(phi,theta,psi):
    p,t,y=phi/2,theta/2,psi/2
    return (math.sin(p)*math.cos(t)*math.cos(y)-math.cos(p)*math.sin(t)*math.sin(y),
        math.cos(p)*math.sin(t)*math.cos(y)+math.sin(p)*math.cos(t)*math.sin(y),
        math.cos(p)*math.cos(t)*math.sin(y)-math.sin(p)*math.sin(t)*math.cos(y),
        math.cos(p)*math.cos(t)*math.cos(y)+math.sin(p)*math.sin(t)*math.sin(y))


class NativeBridge(Node):
    def __init__(self,model):
        super().__init__('v14_native_bridge')
        self.model=model;self.bank=CommandBank();self.revision=-1;self.last_time=-1
        self.fix_ack=False;self.published=0;self.last_publish=0.
        self.clock_pub=self.create_publisher(ClockMessage,'/clock',10)
        self.truth_pub=self.create_publisher(Odometry,'/stonefish/odometry',qos_profile_sensor_data)
        self.imu_pub=self.create_publisher(Imu,'navigation/input/ins',qos_profile_sensor_data)
        self.velocity_pub=self.create_publisher(TwistWithCovarianceStamped,'navigation/input/dvl',qos_profile_sensor_data)
        self.ins_velocity_pub=self.create_publisher(TwistWithCovarianceStamped,'navigation/input/ins_velocity',qos_profile_sensor_data)
        self.current_pub=self.create_publisher(Vector3Stamped,'navigation/input/dvl_current',10)
        self.dvl_wet=False;self.current_samples=0
        self.depth_pub=self.create_publisher(DepthMeasurement,'navigation/input/depth',qos_profile_sensor_data)
        self.gps_pub=self.create_publisher(NavSatFix,'navigation/input/gps',qos_profile_sensor_data)
        self.feedback_pub=self.create_publisher(ActuatorFeedback,'actuators/feedback',10)
        self.ballast_pub=self.create_publisher(BallastState,'ballast/state',10)
        self.status_pub=self.create_publisher(String,'simulation/native_status',QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.legacy=[self.create_publisher(Empty,name,10) for name in ('sensors/mechanism','sensors/propulsion','sensors/safety_io','sensors/power')]
        self.create_subscription(ActuatorCommand,'actuators/mcu_a/command',lambda m:self.bank.receive_actuator(m,self.sim_time()),1)
        self.create_subscription(BallastCommand,'ballast/command',lambda m:self.bank.receive_ballast(m,self.sim_time()),1)
        self.create_subscription(SafetyCommand,'actuators/mcu_b/command',lambda m:self.bank.receive_safety(m,self.sim_time()),10)
        self.create_subscription(NavigationStatus,'navigation/quality',self.on_quality,10)
        self.create_subscription(String,'simulation/power_request',self.on_power,10)
        self.create_timer(.02,self.tick,clock=Clock(clock_type=ClockType.STEADY_TIME))

    def sim_time(self):return 1.+float(self.model.latest.get('time',0.))

    def on_power(self, msg):
        try:
            request = json.loads(msg.data)
            body = request['body']
            i, on, token = body['index'], body['on'], body['token']
            if (type(i) is not int or not 0 <= i < 8 or type(on) is not bool
                    or not isinstance(token, str) or not -.05 <= self.sim_time()-request['stamp_sec'] <= 1):
                return
            with self.bank.lock:
                if self.bank.owner == 'ros':
                    self.bank.power[i] = on
                    self.bank.power_token = token
        except (ValueError, TypeError, KeyError):
            return

    def on_quality(self,msg):
        if msg.valid:self.fix_ack=True

    def command_request(self,packet,parameters):return self.bank.request(packet,parameters)

    def status(self):
        return dict(self.bank.status(),ros_enabled=True,running=bool(self.model.running),model_time=float(self.model.latest.get('time',0.)),published_states=self.published,
            dvl_available=self.dvl_wet,dvl_current_samples=self.current_samples,
            surface_velocity_source='simulated_ins_gnss',
            state_age_s=max(0.,time.monotonic()-self.last_publish) if self.last_publish else None)

    def tick(self):
        with self.model.lock:
            if 'state' not in self.model.latest or self.model.parameters is None:return
            packet=self.model.latest;parameters=self.model.parameters;revision=self.model.revision
        # Repeat paused samples for late DDS discovery and initial /clock ordering.
        if revision==self.revision and time.monotonic()-self.last_publish<.2:return
        self.revision=revision;x=packet['state'];t=float(packet['time'])
        if t<self.last_time:self.fix_ack=False
        self.last_time=t;stamp=ClockMessage().clock
        nanoseconds=int(round((1.+t)*1e9));stamp.sec=nanoseconds//1000000000;stamp.nanosec=nanoseconds%1000000000
        self.clock_pub.publish(ClockMessage(clock=stamp))
        q=quaternion(*x[3:6]);o=Odometry();o.header.stamp=stamp;o.header.frame_id='world_ned';o.child_frame_id='base_link'
        o.pose.pose.position.x,o.pose.pose.position.y,o.pose.pose.position.z=map(float,x[:3])
        o.pose.pose.orientation.x,o.pose.pose.orientation.y,o.pose.pose.orientation.z,o.pose.pose.orientation.w=q
        o.twist.twist.linear.x,o.twist.twist.linear.y,o.twist.twist.linear.z=map(float,x[6:9])
        o.twist.twist.angular.x,o.twist.twist.angular.y,o.twist.twist.angular.z=map(float,x[9:12])
        self.truth_pub.publish(o)
        imu=Imu();imu.header.stamp=stamp;imu.header.frame_id='base_link';imu.orientation=o.pose.pose.orientation;imu.angular_velocity=o.twist.twist.angular
        imu.linear_acceleration_covariance[0]=-1.
        for i in (0,4,8):imu.orientation_covariance[i]=imu.angular_velocity_covariance[i]=.0001
        if self.bank.power[0]: self.imu_pub.publish(imu)
        velocity=TwistWithCovarianceStamped();velocity.header=imu.header;velocity.twist.twist=o.twist.twist
        for i in (0,7,14,21,28,35):velocity.twist.covariance[i]=.0001
        # Ideal sensor emulation, not a field DVL driver. DVL velocity/current
        # disappear on emergence. Surface INS/GNSS supplies ground velocity
        # independently and never contains the plant's water-current vector.
        if self.bank.power[0]: self.ins_velocity_pub.publish(velocity)
        self.dvl_wet=bool(self.bank.power[1] and x[2]>.15)
        if self.dvl_wet:
            self.velocity_pub.publish(velocity)
            current=Vector3Stamped();current.header.stamp=stamp;current.header.frame_id='map_ned'
            current.vector.x,current.vector.y,current.vector.z=map(float,parameters['env']['current_n'])
            self.current_pub.publish(current);self.current_samples+=1
        depth=DepthMeasurement();depth.header.stamp=stamp;depth.header.frame_id='map_ned';depth.depth_m=float(x[2]);depth.variance_m2=.0001;depth.valid=True;self.depth_pub.publish(depth)
        if x[2]<=.2 or not self.fix_ack:
            # Explicit configured simulation spawn prior until navigation ACK;
            # later submerged motion receives DVL/INS/depth, not a perfect fix.
            fix=NavSatFix();fix.header.stamp=stamp;fix.header.frame_id='gps';fix.status.status=NavSatStatus.STATUS_FIX;fix.status.service=NavSatStatus.SERVICE_GPS
            fix.latitude=math.degrees(x[0]/6335439.327);fix.longitude=math.degrees(x[1]/6378137.);fix.altitude=-float(x[2]);fix.position_covariance_type=NavSatFix.COVARIANCE_TYPE_DIAGONAL_KNOWN
            for i in (0,4,8):fix.position_covariance[i]=.01
            self.gps_pub.publish(fix)
        command=packet['command'];diag=packet['diagnostics'];feedback=ActuatorFeedback();feedback.header=imu.header;feedback.valid=not bool(packet.get('error'));feedback.command_fresh=self.bank.status()['command_fresh'] if self.bank.owner=='ros' else True
        feedback.prop_pair_lowered=bool(self.model.prop_pair_mount and self.model.prop_pair_mount['enabled'])
        for field,key in [('propeller_rpm','folding_prop_rpm'),('fixed_propeller_rpm','fixed_prop_rpm'),('front_fold_deg','fold_front_deg'),('rear_fold_deg','fold_rear_deg'),('rudder_deg','rudder_deg'),('glide_rudder_deg','glide_rudder_deg')]:setattr(feedback,field,float(command[key]))
        feedback.foil_deg=[float(a)+float(b) for a,b in zip(command['main_flap_deg'],parameters['geom']['main_wing_installation_deg'])]
        feedback.front_tank_m=min(float(command['piston_front_m']),float(parameters['piston']['stroke_max_m']));feedback.rear_tank_m=min(float(command['piston_rear_m']),float(parameters['piston']['stroke_max_m']))
        motion=diag.get('fold_motion_next')
        if motion is not None and len(motion)==6 and all(math.isfinite(float(v)) for v in motion):
            feedback.fold_motion_valid=True
            feedback.fold_rates_rad_s=list(map(float,motion[2:4]))
            feedback.fold_accelerations_rad_s2=list(map(float,motion[4:6]))
        feedback.glide_deploy=float(packet['visual']['glide_mount']['exposed_fraction']);self.feedback_pub.publish(feedback)
        flood=diag['flood'];ballast=BallastState();ballast.header=imu.header;ballast.valid=feedback.valid
        volume=float(x[12]);capacity=float(parameters['flood']['capacity_m3']);ballast.water_volume_m3=[volume/2]*2;ballast.capacity_m3=[capacity/2]*2
        ballast.drainable_volume_m3=[volume/2 if available else 0. for available in flood['pump_available']]
        ballast.net_flow_m3_s=[float(flood['volume_rate_m3_s'])/2]*2;ballast.pump_flow_m3_s=list(map(float,flood['pump_flows_m3_s']))
        lower_wet=flood.get('lower_inlet_wet_fraction',[False,False])
        ballast.inlet_open=[bool(value>0.) for value in lower_wet]
        ballast.total_water_mass_kg=float(flood['water']['mass_kg']);self.ballast_pub.publish(ballast)
        for publisher in self.legacy:publisher.publish(Empty())
        self.published+=1;self.last_publish=time.monotonic();self.status_pub.publish(String(data=json.dumps(self.status())))

    def close(self):pass


def _spin_bridge(executor):
    try:
        executor.spin()
    except ExternalShutdownException:
        # ROS launch may close the context before the model calls detach().
        return


def attach(model):
    rclpy.init(args=[]);node=NativeBridge(model);executor=SingleThreadedExecutor();executor.add_node(node)
    thread=threading.Thread(target=_spin_bridge,args=(executor,),name='v14-ros',daemon=True);thread.start()
    node.executor=executor;node.bridge_executor=executor;node.thread=thread
    return node


def detach(node):
    executor=getattr(node,'bridge_executor',None) or node.executor
    if executor is not None:executor.shutdown(timeout_sec=2.)
    node.thread.join(timeout=2.);node.destroy_node()
    if rclpy.ok():rclpy.shutdown()
