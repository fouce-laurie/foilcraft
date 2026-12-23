"""固定航段 LOS 引导：输出路径显示和航迹角/深度/速度参考。

mission_manager 决定当前航点；mode_manager 授权航行；本节点只负责引导。
通过 control/set_los_guidance 服务更新控制参考，同时发布话题供上位机观测。
"""

import math
import json
import time
import rclpy
from geometry_msgs.msg import PoseStamped, TwistStamped
from nav_msgs.msg import Path
from rcl_interfaces.msg import ParameterDescriptor, SetParametersResult
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String
from vehicle_interfaces.srv import SetLosGuidance
from vehicle_interfaces.msg import LosGuidance, ModeIntent, ModeState, NavigationStatus, WaypointTarget
from .auv_guidance import bounded_turn_path, track_bounded_path, passed_approach
from .foil_guidance import foil_approach_path,track_foil_path
from .los_guidance import calculate_los, terminal_loiter_course, foil_tracking_speed


class PathPlanner(Node):
    TUNABLE_LIMITS = {'cruise_speed_mps': (.2, 5.0),
                      'foil_cruise_speed_mps': (10.0, 20.0),
                      'lookahead_m': (2.0, 150.0),
                      'slowdown_distance_m': (1.0, 100.0)}

    def __init__(self):
        super().__init__('path_planner')
        defaults = {'max_pose_age_sec': 1.0, 'max_command_age_sec': 3.0,
                    'lookahead_m': 5.0, 'foil_lookahead_m': 60.0, 'cruise_speed_mps': 1.0,
                    'slowdown_distance_m': 5.0, 'publish_rate_hz': 10.0,
                    'foil_cruise_speed_mps': 10.0, 'foil_min_speed_mps': 10.0,
                    'terminal_hold_speed_mps': 1.5,
                    'auv_turn_radius_m': 60.0, 'auv_path_lookahead_m': 10.0,
                    'terminal_loiter_radius_m': 15.0,
                    'foil_terminal_loiter_radius_m': 150.0,
                    'foil_turn_radius_m': 200.0}
        self.config = {}
        for name in defaults:
            self.declare_parameter(name, defaults[name], ParameterDescriptor(
                read_only=name not in self.TUNABLE_LIMITS))
            value = self.get_parameter(name).value
            if not math.isfinite(value) or value <= 0.0:
                raise ValueError(name + ' 必须是有限正数')
            self.config[name] = value
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.parameters_pub = self.create_publisher(String, 'control/parameters', latched)
        self.add_on_set_parameters_callback(self.on_parameters)
        self.path_pub = self.create_publisher(Path, 'planning/path', 10)
        self.guidance_pub = self.create_publisher(LosGuidance, 'planning/los_guidance', 10)
        self.guidance_client = self.create_client(SetLosGuidance, 'control/set_los_guidance')
        self.pending_guidance = None
        self.target = None
        self.target_key = None
        self.segment_start = None
        self.terminal_course = None
        self.auv_path = None
        self.auv_cursor = 0
        self.foil_path = None
        self.foil_cursor = 0
        self.last_target_update = 0.0
        self.mode = None
        self.last_mode_update = 0.0
        self.pose = None
        self.velocity = None
        self.quality = None
        self.create_subscription(WaypointTarget, 'task/waypoint_target', self.on_target, 10)
        self.create_subscription(ModeIntent, 'mission/mode_intent', self.on_intent, 10)
        self.create_subscription(ModeState, 'mode/current', self.on_mode, 10)
        self.create_subscription(PoseStamped, 'navigation/pose_world', self.on_pose, 10)
        self.create_subscription(TwistStamped, 'navigation/velocity_world',
                                 lambda message:setattr(self,'velocity',message),1)
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_quality, 10)
        self.create_timer(1.0 / self.config['publish_rate_hz'], self.plan)
        self.publish_parameters()

    def on_parameters(self, parameters):
        candidate = dict(self.config)
        for parameter in parameters:
            limits = self.TUNABLE_LIMITS.get(parameter.name)
            if limits is None:
                return SetParametersResult(successful=False,
                                           reason=f'{parameter.name} 不支持运行时修改')
            try:
                value = float(parameter.value)
            except (TypeError, ValueError):
                return SetParametersResult(successful=False, reason=parameter.name + ' 必须是数值')
            if not math.isfinite(value) or not limits[0] <= value <= limits[1]:
                return SetParametersResult(successful=False,
                    reason=f'{parameter.name} 必须在 {limits[0]} 至 {limits[1]} 范围内')
            candidate[parameter.name] = value
        self.config = candidate
        self.publish_parameters()
        return SetParametersResult(successful=True)

    def publish_parameters(self):
        message = String()
        message.data = json.dumps({name: self.config[name] for name in self.TUNABLE_LIMITS},
                                  allow_nan=False)
        self.parameters_pub.publish(message)

    def on_target(self, message):
        waypoint = message.waypoint
        key = [message.mission_id, message.index, waypoint.north_m, waypoint.east_m,
               waypoint.down_m, waypoint.acceptance_radius_m, waypoint.required_mode,
               waypoint.hold_position]
        changed=key != self.target_key
        if changed:
            # 任务管理器会重发当前航点。相同航点不能每次都用艇当前位置重设航段起点。
            previous = self.target
            self.terminal_course = None
            self.auv_path = None
            self.auv_cursor = 0
            self.foil_path = None
            self.foil_cursor = 0
            self.segment_start = None
            if previous is not None:
                if message.mission_id == previous.mission_id and message.index == previous.index + 1:
                    self.segment_start = [previous.waypoint.north_m, previous.waypoint.east_m,
                                          previous.waypoint.down_m]
            self.target_key = key
        self.target = message
        self.last_target_update = self.get_clock().now().nanoseconds*1e-9
        if changed:self.plan()

    def on_intent(self, message):
        if self.target is not None:
            if message.mission_id != self.target.mission_id or message.target_mode != self.target.waypoint.required_mode:
                self.target = None
                self.target_key = None
                self.segment_start = None
                self.plan()

    def on_mode(self, message):
        changed=(self.mode is None or message.state!=self.mode.state or
                 message.navigation_enabled!=self.mode.navigation_enabled)
        self.mode = message
        self.last_mode_update = self.get_clock().now().nanoseconds*1e-9
        if changed:self.plan()

    def on_pose(self, message):
        self.pose = message
        # The configured timer owns normal planning cadence. Publishing the
        # complete sampled approach on every pose AND quality callback can
        # flood DDS with hundreds of identical Path messages per second.
        if not self.recent_header(message.header):self.plan()

    def on_quality(self, message):
        changed=self.quality is None or message.valid!=self.quality.valid
        self.quality = message
        if changed or not self.recent_header(message.header):self.plan()

    def recent_header(self, header):
        stamp = header.stamp.sec + header.stamp.nanosec * 1e-9
        now = self.get_clock().now().nanoseconds * 1e-9
        return header.frame_id == 'map_ned' and stamp > 0.0 and -.1 <= now - stamp <= self.config['max_pose_age_sec']

    def invalid_reason(self):
        if self.target is None or self.mode is None or self.pose is None:
            return '等待航点、模态和世界系位置'
        if self.quality is None or not self.quality.valid or not self.recent_header(self.quality.header):
            return '导航状态无效或过期'
        if not self.recent_header(self.pose.header):
            return '世界系位置坐标系不符或已过期'
        now = self.get_clock().now().nanoseconds*1e-9
        if now - self.last_mode_update > self.config['max_command_age_sec']:
            return '模态授权已过期'
        if now - self.last_target_update > self.config['max_command_age_sec']:
            return '航点指令已过期'
        active_mode = {'S2': 'AUV', 'S4': 'FOIL'}.get(self.mode.state, '')
        takeoff_course_cue = (self.mode.state == 'S3' and
                              self.target.waypoint.required_mode == 'FOIL')
        if (not self.mode.navigation_enabled and not takeoff_course_cue) or (
                self.mode.navigation_enabled and not active_mode):
            return '当前模态不允许航行'
        if not takeoff_course_cue and self.target.waypoint.required_mode != active_mode:
            return '航点所需模态尚未获授权'
        if not self.target.mission_id:
            return '任务ID为空'
        return ''

    def send_guidance(self, guidance):
        self.guidance_pub.publish(guidance)
        # Each plan supersedes the last. Never wait for a controller reply or
        # retain unanswered futures when the controller disconnects.
        if self.pending_guidance is not None:
            self.guidance_client.remove_pending_request(self.pending_guidance)
            self.pending_guidance = None
        if self.guidance_client.service_is_ready():
            request = SetLosGuidance.Request(guidance=guidance)
            self.pending_guidance = self.guidance_client.call_async(request)

    def plan(self):
        path = Path()
        path.header.frame_id = 'map_ned'
        path.header.stamp = self.get_clock().now().to_msg()
        guidance = LosGuidance()
        guidance.header = path.header
        if self.target is not None:
            guidance.mission_id = self.target.mission_id
            guidance.waypoint_index = self.target.index
        reason = self.invalid_reason()
        if reason:
            guidance.detail = reason
            self.path_pub.publish(path)
            self.send_guidance(guidance)
            return
        takeoff_course_cue = (self.mode.state == 'S3' and
                              self.target.waypoint.required_mode == 'FOIL')
        position = self.pose.pose.position
        current = [position.x, position.y, position.z]
        waypoint = self.target.waypoint
        end = [waypoint.north_m, waypoint.east_m, waypoint.down_m]
        q = self.pose.pose.orientation
        length = math.sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w)
        if not math.isfinite(length) or length < 1e-9:
            guidance.detail = '姿态四元数无效'
            self.path_pub.publish(path)
            self.send_guidance(guidance)
            return
        x = q.x / length
        y = q.y / length
        z = q.z / length
        w = q.w / length
        current_course = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
        velocity=None
        measured=getattr(self,'velocity',None)
        if self.mode.state=='S4' and measured is not None and measured.header.frame_id=='map_ned':
            stamp=measured.header.stamp.sec+measured.header.stamp.nanosec*1e-9
            now=self.get_clock().now().nanoseconds*1e-9
            pose_stamp=self.pose.header.stamp.sec+self.pose.header.stamp.nanosec*1e-9
            values=[measured.twist.linear.x,measured.twist.linear.y]
            if (-.1<=now-stamp<=.25 and abs(pose_stamp-stamp)<=.1
                    and all(math.isfinite(v) for v in values)):
                velocity=values
                if math.hypot(*velocity)>.5:
                    # A flying hull can yaw several degrees away from its
                    # ground track. Start its planned arc tangent to motion.
                    current_course=math.atan2(velocity[1],velocity[0])
        start = self.segment_start
        if start is None:
            start = current
        try:
            # Flying turns need several seconds of anticipation at cruise.
            # Keep the underwater path's shorter LOS distance independent.
            lookahead = (self.config['foil_lookahead_m'] if self.mode.state == 'S4'
                         else self.config['lookahead_m'])
            direct_lookahead=lookahead
            if self.mode.state=='S4':
                distance=math.hypot(end[0]-current[0],end[1]-current[1])
                direct_lookahead=min(lookahead,max(8.,.4*distance))
            result = calculate_los(start, end, current, direct_lookahead,
                                   self.config['cruise_speed_mps'], self.config['slowdown_distance_m'],
                                   waypoint.acceptance_radius_m, current_course,
                                   fly_through=self.mode.state=='S4' and not waypoint.hold_position,
                                   next_end=([self.target.next_waypoint.north_m,
                                              self.target.next_waypoint.east_m,
                                              self.target.next_waypoint.down_m]
                                             if self.mode.state=='S2' and not waypoint.hold_position
                                             and self.target.has_next_waypoint else None))
        except ValueError as error:
            guidance.detail = str(error)
            self.path_pub.publish(path)
            self.send_guidance(guidance)
            return
        if self.mode.state == 'S2' and not waypoint.hold_position:
            if self.auv_path is not None and passed_approach(self.auv_path,
                    self.auv_cursor,current,end,waypoint.acceptance_radius_m,start):
                self.auv_path=None
            if self.auv_path is None:
                bearing=math.atan2(end[1]-current[1],end[0]-current[0])
                angle=abs(math.remainder(bearing-current_course,2.*math.pi))
                # Retain LOS preview for forward route legs. A nearby sideways
                # or astern target requires a separate approach manoeuvre.
                # A surface/shallow forward waypoint can still require yaw.
                # Direct LOS at that depth never wets the tail sufficiently;
                # use the immersed curved approach and final straight ascent.
                shallow_turn=end[2]<.8 and angle>math.radians(1.)
                direct=(not shallow_turn and angle<=math.radians(30.) and
                        math.hypot(end[0]-current[0],end[1]-current[1])>1.)
                approach_start=list(current)
                approach_start[2]=max(current[2],.8)
                radius=max(self.config['auv_turn_radius_m'],
                           self.config['cruise_speed_mps']/math.radians(1.5))
                self.auv_path = ([] if direct else bounded_turn_path(approach_start,
                    current_course,end,radius))
                self.auv_cursor = 0
            if self.auv_path:
                self.auv_cursor, reference = track_bounded_path(self.auv_path,
                    self.auv_cursor, current, self.config['auv_path_lookahead_m'])
                result.update(reference)
            # A rudder-driven AUV needs flow until mission_manager confirms
            # arrival. Do not stall at a horizontal waypoint while still diving.
            result['speed'] = self.config['cruise_speed_mps']
        if self.mode.state == 'S4' and not waypoint.hold_position:
            # A physically missed flying waypoint needs a forward approach,
            # not an unbounded extension of the incoming LOS segment. Keep
            # its ordered arc visible and return through the actual waypoint.
            if passed_approach(self.foil_path, self.foil_cursor,
                    current, end, waypoint.acceptance_radius_m, start):
                self.foil_path = None
                self.foil_cursor = 0
                recovery = True
            else:
                recovery = False
            if recovery:
                # Use a horizontal path: foil immersion is owned by the S4
                # height controller, not the submerged AUV depth schedule.
                self.foil_path = foil_approach_path(current, current_course,
                    end, self.config['foil_turn_radius_m'])
            elif self.foil_path is None:
                bearing=math.atan2(end[1]-current[1],end[0]-current[0])
                # A straight first leg can continue the takeoff corridor.
                # Select the arrival tangent by the combined length of this
                # and the next approach. A mandatory angular bisector can
                # add an avoidable complete turn on a short S bend.
                direct_first=(self.target.index==0 and
                    abs(math.remainder(bearing-current_course,2.*math.pi))<math.radians(15.))
                if not direct_first:
                    next_end=None
                    if self.target.has_next_waypoint:
                        next_point=self.target.next_waypoint
                        next_end=[next_point.north_m,next_point.east_m,next_point.down_m]
                    self.foil_path=foil_approach_path(current,current_course,end,
                        self.config['foil_turn_radius_m'],straight=100.,next_end=next_end)
            if self.foil_path:
                self.foil_cursor, reference = track_foil_path(self.foil_path,
                    self.foil_cursor, current, lookahead,velocity=velocity)
                result['course'] = reference['course']
                result['cross_track'] = reference['cross_track']
        # 只有首次有效计算才锁定起点，之后艇偏离航线时仍保留真实横向误差。
        self.segment_start = list(start)
        start_pose = PoseStamped()
        start_pose.header = path.header
        start_pose.pose.position.x = start[0]
        start_pose.pose.position.y = start[1]
        start_pose.pose.position.z = start[2]
        start_pose.pose.orientation.w = 1.0
        end_pose = PoseStamped()
        end_pose.header = path.header
        end_pose.pose.position.x = end[0]
        end_pose.pose.position.y = end[1]
        end_pose.pose.position.z = end[2]
        end_pose.pose.orientation.w = 1.0
        path.poses = [start_pose, end_pose]
        if self.mode.state == 'S2' and not waypoint.hold_position and self.auv_path:
            path.poses = []
            for point in self.auv_path[::max(1, len(self.auv_path)//300)]:
                pose = PoseStamped()
                pose.header = path.header
                pose.pose.position.x, pose.pose.position.y, pose.pose.position.z = point[:3]
                pose.pose.orientation.w = 1.
                path.poses.append(pose)
        if self.mode.state == 'S4' and not waypoint.hold_position and self.foil_path:
            path.poses = []
            for point in self.foil_path[::max(1,len(self.foil_path)//300)]:
                pose = PoseStamped()
                pose.header = path.header
                pose.pose.position.x, pose.pose.position.y = point[:2]
                pose.pose.position.z = current[2]
                pose.pose.orientation.w = 1.
                path.poses.append(pose)
        guidance.valid = True
        guidance.course_rad = result['course']
        guidance.target_down_m = result['down']
        terminal_loiter = bool(waypoint.hold_position and self.mode.state in ('S2','S4'))
        if terminal_loiter:
            foil_loiter=self.mode.state=='S4'
            hold_speed=(self.config['foil_cruise_speed_mps'] if foil_loiter
                        else self.config['terminal_hold_speed_mps'])
            guidance.target_down_m = end[2]
            guidance.target_speed_mps = hold_speed
            if foil_loiter:
                # A planing craft needs forward flow over its lifting foils;
                # keep the established terminal orbit while awaiting recovery.
                radius=self.config['foil_terminal_loiter_radius_m']
                try:
                    guidance.course_rad = terminal_loiter_course(
                        current[:2], end[:2], radius, hold_speed, current_course)
                except ValueError as error:
                    guidance.valid = False
                    guidance.detail = str(error)
                    self.path_pub.publish(path)
                    self.send_guidance(guidance)
                    return
                path.poses = []
                for index in range(49):
                    angle = 2.0 * math.pi * index / 48.0
                    point = PoseStamped()
                    point.header = path.header
                    point.pose.position.x = end[0] + radius * math.cos(angle)
                    point.pose.position.y = end[1] + radius * math.sin(angle)
                    point.pose.position.z = end[2]
                    point.pose.orientation.w = 1.0
                    path.poses.append(point)
                guidance.detail = (f'T6 FOIL 定深盘旋保持；半径 {radius:.1f} m，目标速度 '
                                   f'{guidance.target_speed_mps:.1f} m/s')
            else:
                # An underactuated AUV needs flow while waiting. Enter a
                # tangent orbit through the completion point rather than
                # travelling indefinitely along the final heading.
                if self.terminal_course is None:
                    self.terminal_course = current_course
                guidance.target_down_m=max(.8,end[2])
                radius=max(self.config['auv_turn_radius_m'],
                           hold_speed/math.radians(1.5))
                center=[end[0]-radius*math.sin(self.terminal_course),
                        end[1]+radius*math.cos(self.terminal_course)]
                guidance.course_rad=terminal_loiter_course(
                    current[:2],center,radius,hold_speed,current_course)
                path.poses = []
                for index in range(49):
                    angle=2.*math.pi*index/48.
                    point = PoseStamped()
                    point.header = path.header
                    point.pose.position.x = center[0]+radius*math.cos(angle)
                    point.pose.position.y = center[1]+radius*math.sin(angle)
                    point.pose.position.z = guidance.target_down_m
                    point.pose.orientation.w = 1.0
                    path.poses.append(point)
                guidance.detail = (f'T6 AUV 定深盘旋保持；深度 {guidance.target_down_m:.2f} m，半径 {radius:.1f} m，目标速度 '
                                   f'{guidance.target_speed_mps:.1f} m/s')
        # Planing needs enough forward speed to support the craft. The
        # underwater cruise/arrival slowdown cannot be reused in FOIL mode.
        elif takeoff_course_cue:
            # S3 is an acceleration/deployment corridor, not point pursuit.
            # A nearby first waypoint may be passed before takeoff finishes;
            # reversing its bearing would command a U-turn during deployment.
            dn,de=end[0]-start[0],end[1]-start[1]
            if math.hypot(dn,de)>1e-6:
                guidance.course_rad=math.atan2(de,dn)
            guidance.target_speed_mps = 0.0
        else:
            guidance.target_speed_mps = (foil_tracking_speed(result['speed'],
                self.config['cruise_speed_mps'], self.config['foil_cruise_speed_mps'],
                self.config['foil_min_speed_mps'])
                if self.mode.state == 'S4' else result['speed'])
            if waypoint.hold_position and self.mode.state == 'S2':
                guidance.target_speed_mps = self.config['terminal_hold_speed_mps']
        guidance.cross_track_error_m = result['cross_track']
        guidance.distance_to_waypoint_m = result['distance']
        if terminal_loiter:
            pass  # T6 straight-course/orbit guidance was assigned above.
        elif takeoff_course_cue:
            guidance.detail = 'T3 起滑航向预置；下一个水翼航点仅提供航向参考'
        elif result['arrived']:
            guidance.detail = ('已进入到达半径，水翼保持承载速度；等待任务管理器切换航点'
                if self.mode.state == 'S4' else
                '已进入到达半径，水平速度参考为零；等待任务管理器切换航点')
        else:
            guidance.detail = 'LOS参考有效；由任务管理器判定是否切换航点'
        if self.mode.state=='S4' and not waypoint.hold_position and self.foil_path:
            guidance.detail='水翼有界曲率航迹；航点前直线稳定段；由任务管理器判定到达'
        self.path_pub.publish(path)
        self.send_guidance(guidance)


def main():
    rclpy.init()
    node = None
    try:
        node = PathPlanner()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
