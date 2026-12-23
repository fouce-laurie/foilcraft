"""Loopback HTTP UI and ROS 2 gateway for waypoint missions."""

from .simulation import SimulationClient
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import signal
import struct
import threading
import time
from urllib.parse import parse_qs, urlparse
from uuid import uuid4
import zlib
import numpy as np

import rclpy
from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import PoseStamped, Vector3Stamped
from nav_msgs.msg import Odometry, Path as NavPath
from rcl_interfaces.msg import Parameter as RosParameter, ParameterType
from rcl_interfaces.srv import SetParameters
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String, Bool
from vehicle_interfaces.msg import (ActuatorFeedback, LosGuidance, MissionRegistrationAck,
    MissionStatus, ModeReadiness, ModeState, NavigationStatus, Waypoint, WaypointMission, BallastState)


class GroundStation(Node):
    def __init__(self):
        super().__init__('ground_station_web')
        self.declare_parameter('host', '127.0.0.1')
        self.declare_parameter('port', 8765)
        self.declare_parameter('camera_topic', 'sensors/camera/image_raw')
        self.declare_parameter('simulation_url', '')
        self.simulation=SimulationClient(str(self.get_parameter('simulation_url').value))
        self.host = str(self.get_parameter('host').value)
        self.port = int(self.get_parameter('port').value)
        if self.host not in ('127.0.0.1', 'localhost', '::1'):
            raise ValueError('Ground station HTTP server must bind to loopback')
        if not 1024 <= self.port <= 65535:
            raise ValueError('port must be within 1024..65535')
        self.lock = threading.RLock()
        self.operator_ready = False
        self.reset_pending = False
        self.last_mode_state = None
        self.snapshot = {
            'ballast': None, 'ballast_control_status': None, 'foil_available': None, 'mode': None, 'mission': None, 'ack': None, 'position': None, 'quality': None,
            'feedback': None, 'readiness': None, 'guidance': None, 'foil_depth': None,
            'truth': None, 'path': [], 'track': [], 'truth_track': [], 'control_status': None, 'safety_event': None,
            'camera': None, 'planner_params': None, 'updated_at': time.time(),
        }
        self.camera_png = None
        self.camera_frames = deque(maxlen=20)
        self.camera_frame_seq = 0
        self.truth_history = deque(maxlen=1000)
        self.navigation_history = deque(maxlen=1000)
        self.track = deque(maxlen=2500)
        self.last_track_point = None
        self.truth_track = deque(maxlen=2500)
        self.last_truth_track_point = None
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.mission_pub = self.create_publisher(WaypointMission, 'mission/register', 10)
        self.cancel_pub = self.create_publisher(String, 'mission/cancel', 10)
        self.reset_pub = self.create_publisher(String, 'safety/reset', 10)
        self.readiness_pub = self.create_publisher(ModeReadiness, 'mode/readiness', 10)
        self.create_timer(1.0, self.publish_readiness)
        self.planner_parameters_client = self.create_client(SetParameters,
                                                           '/path_planner/set_parameters')
        self.create_subscription(Bool, 'control/foil_available',
                                 lambda msg: self.set_value('foil_available', msg.data), latched)
        self.create_subscription(BallastState,'ballast/state',self.on_ballast,10)
        self.create_subscription(String,'simulation/native_status',self.on_simulation_status,latched)
        self.create_subscription(String,'ballast/control_status',
                                 lambda msg:self.set_value('ballast_control_status',msg.data),10)
        self.create_subscription(ModeState, 'mode/current', self.on_mode, latched)
        self.create_subscription(MissionStatus, 'mission/status', self.on_mission, latched)
        self.create_subscription(MissionRegistrationAck, 'mission/registration_ack', self.on_ack, 10)
        self.create_subscription(PoseStamped, 'navigation/pose_world', self.on_position, 10)
        self.create_subscription(Odometry, 'navigation/odometry', self.on_odometry, 10)
        # Stonefish truth is rendered by the simulator at its physics rate.
        # Keep it beside the navigation estimate so the operator can distinguish
        # display delay from actual estimator error.
        self.create_subscription(Odometry, '/stonefish/odometry', self.on_truth,
                                 qos_profile_sensor_data)
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_quality, 10)
        self.create_subscription(ActuatorFeedback, 'actuators/feedback', self.on_feedback, 10)
        self.create_subscription(ModeReadiness, 'mode/readiness', self.on_readiness, 10)
        self.create_subscription(LosGuidance, 'planning/los_guidance', self.on_guidance, 10)
        self.create_subscription(Vector3Stamped, 'control/foil_depth', self.on_foil_depth, 10)
        self.create_subscription(NavPath, 'planning/path', self.on_path, 10)
        self.create_subscription(String, 'control/status', self.on_control_status, 10)
        self.create_subscription(String, 'control/telemetry', self.on_control_telemetry, 10)
        self.create_subscription(Vector3Stamped,'navigation/input/dvl_current',self.on_current_measurement,10)
        self.create_subscription(String, 'safety/event', self.on_safety_event, 10)
        self.create_subscription(String, 'control/parameters', self.on_planner_parameters, latched)
        self.create_subscription(Image, str(self.get_parameter('camera_topic').value),
                                 self.on_camera_image, qos_profile_sensor_data)

    def on_simulation_status(self,msg):
        try:self.set_value('simulation',dict(json.loads(msg.data),received_at=time.time()))
        except ValueError:pass

    def set_value(self, key, value):
        with self.lock:
            self.snapshot[key] = value
            self.snapshot['updated_at'] = time.time()

    @staticmethod
    def header_time(header):
        return header.stamp.sec + header.stamp.nanosec * 1e-9

    def on_mode(self, msg):
        with self.lock:
            if msg.state != self.last_mode_state:
                if msg.state in ('S1', 'S6'):
                    self.operator_ready = False
                    self.reset_pending = False
                self.last_mode_state = msg.state
        self.set_value('mode', {'state': msg.state, 'desired_mode': msg.desired_mode,
                                'transition_id': msg.transition_id, 'controlled_exit': msg.controlled_exit,
                                'navigation_enabled': msg.navigation_enabled, 'detail': msg.detail,
                                'stamp': self.header_time(msg.header) if hasattr(msg, 'header') else time.time()})

    def on_mission(self, msg):
        self.set_value('mission', {'mission_id': msg.mission_id, 'phase': msg.phase,
            'current_index': msg.current_index, 'total_waypoints': msg.total_waypoints,
            'detail': msg.detail})

    def on_ack(self, msg):
        self.set_value('ack', {'mission_id': msg.mission_id, 'accepted': msg.accepted,
                               'reason': msg.reason})

    def on_position(self, msg):
        p, q = msg.pose.position, msg.pose.orientation
        values = (p.x, p.y, p.z, q.x, q.y, q.z, q.w)
        if msg.header.frame_id != 'map_ned' or not all(math.isfinite(v) for v in values):
            return
        roll = math.atan2(2*(q.w*q.x + q.y*q.z),
                          1 - 2*(q.x*q.x + q.y*q.y))
        sin_pitch = 2*(q.w*q.y - q.z*q.x)
        pitch = math.asin(max(-1.0, min(1.0, sin_pitch)))
        position = {'north_m': p.x, 'east_m': p.y, 'down_m': p.z,
                    'roll_rad': roll, 'pitch_rad': pitch,
                    'heading_rad': math.atan2(2*(q.w*q.z+q.x*q.y),
                                              1-2*(q.y*q.y+q.z*q.z)),
                    'stamp': self.header_time(msg.header), 'frame_id': msg.header.frame_id,
                    'received_at': time.time()}
        with self.lock:
            if self.navigation_history and position['stamp'] <= self.navigation_history[-1]['stamp']:
                if position['stamp'] < self.navigation_history[-1]['stamp'] - 2.:
                    self.navigation_history.clear()
                    self.track.clear()
                    self.last_track_point = None
                else:
                    return
            self.snapshot['position'] = position
            self.snapshot['updated_at'] = position['received_at']
            self.navigation_history.append(position)
            if position['frame_id'] == 'map_ned':
                point = [p.x, p.y]
                if self.last_track_point is None or math.dist(point, self.last_track_point) >= .5:
                    self.track.append(point)
                    self.last_track_point = point

    def on_odometry(self, msg):
        v = msg.twist.twist.linear
        speed = math.sqrt(v.x*v.x + v.y*v.y + v.z*v.z)
        self.set_value('velocity', {'north_mps': v.x, 'east_mps': v.y,
                                    'down_mps': v.z, 'speed_mps': speed,
                                    'stamp': self.header_time(msg.header)})

    def on_truth(self, msg):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        v = msg.twist.twist.linear
        values = (p.x, p.y, p.z, q.x, q.y, q.z, q.w, v.x, v.y, v.z)
        if msg.header.frame_id != 'world_ned' or not all(math.isfinite(v) for v in values):
            return
        point = [p.x, p.y]
        roll = math.atan2(2*(q.w*q.x + q.y*q.z),
                          1 - 2*(q.x*q.x + q.y*q.y))
        sin_pitch = 2*(q.w*q.y - q.z*q.x)
        pitch = math.asin(max(-1.0, min(1.0, sin_pitch)))
        truth = {'north_m': p.x, 'east_m': p.y, 'down_m': p.z,
                 'roll_rad': roll, 'pitch_rad': pitch,
                 'heading_rad': math.atan2(2*(q.w*q.z+q.x*q.y),
                                           1-2*(q.y*q.y+q.z*q.z)),
                 'speed_mps': math.sqrt(v.x*v.x+v.y*v.y+v.z*v.z),
                 'stamp': self.header_time(msg.header), 'frame_id': msg.header.frame_id,
                 'received_at': time.time()}
        with self.lock:
            if self.truth_history and truth['stamp'] <= self.truth_history[-1]['stamp']:
                if truth['stamp'] < self.truth_history[-1]['stamp'] - 2.:
                    self.truth_history.clear()
                    self.truth_track.clear()
                    self.last_truth_track_point = None
                else:
                    return
            self.snapshot['truth'] = truth
            self.snapshot['updated_at'] = time.time()
            self.truth_history.append(truth)
            if self.last_truth_track_point is None or math.dist(point, self.last_truth_track_point) >= .5:
                self.truth_track.append(point)
                self.last_truth_track_point = point

    def on_quality(self, msg):
        self.set_value('quality', {'valid': msg.valid, 'ins_fresh': msg.ins_fresh,
            'velocity_fresh': msg.velocity_fresh, 'depth_fresh': msg.depth_fresh,
            'horizontal_fix_fresh': msg.horizontal_fix_fresh,
            'velocity_source': msg.velocity_source, 'position_source': msg.position_source,
            'detail': msg.detail, 'stamp': self.header_time(msg.header)})

    def on_ballast(self,msg):
        self.set_value('ballast',{'valid':msg.valid,'stamp':self.header_time(msg.header),'received_at':time.time(),
            'water_l':[1000*v for v in msg.water_volume_m3],
            'capacity_l':[1000*v for v in msg.capacity_m3],
            'drainable_l':[1000*v for v in msg.drainable_volume_m3],
            'net_flow_lps':[1000*v for v in msg.net_flow_m3_s],
            'pump_flow_lps':[1000*v for v in msg.pump_flow_m3_s],
            'inlet_open':list(msg.inlet_open),'water_mass_kg':msg.total_water_mass_kg})

    def on_feedback(self, msg):
        self.set_value('feedback', {'valid': msg.valid, 'command_fresh': msg.command_fresh,
            'propeller_rpm': msg.propeller_rpm, 'fixed_propeller_rpm': msg.fixed_propeller_rpm,
            'prop_pair_lowered': msg.prop_pair_lowered,
            'front_fold_deg': msg.front_fold_deg, 'rear_fold_deg': msg.rear_fold_deg,
            'foil_deg': list(msg.foil_deg), 'rudder_deg': msg.rudder_deg,
            'fold_motion_valid': msg.fold_motion_valid,
            'fold_rates_rad_s': list(msg.fold_rates_rad_s),
            'fold_accelerations_rad_s2': list(msg.fold_accelerations_rad_s2),
            'glide_rudder_deg':msg.glide_rudder_deg, 'glide_deploy': msg.glide_deploy, 'front_tank_m': msg.front_tank_m,
            'rear_tank_m': msg.rear_tank_m, 'stamp': self.header_time(msg.header)})

    def on_readiness(self, msg):
        self.set_value('readiness', {'auv_ready': msg.auv_ready, 'detail': msg.detail})

    def on_guidance(self, msg):
        self.set_value('guidance', {'valid': msg.valid, 'course_rad': msg.course_rad,
            'target_down_m': msg.target_down_m, 'target_speed_mps': msg.target_speed_mps,
            'cross_track_error_m': msg.cross_track_error_m,
            'distance_to_waypoint_m': msg.distance_to_waypoint_m, 'detail': msg.detail,
            'stamp': self.header_time(msg.header), 'received_at': time.time()})

    def on_foil_depth(self, msg):
        self.set_value('foil_depth', {'front_m': msg.vector.x, 'rear_m': msg.vector.y,
                                      'target_m': msg.vector.z,
                                      'stamp': self.header_time(msg.header),
                                      'received_at': time.time()})

    def on_path(self, msg):
        points = [[p.pose.position.x, p.pose.position.y] for p in msg.poses]
        self.set_value('path', points)

    def on_current_measurement(self,msg):
        values=[msg.vector.x,msg.vector.y,msg.vector.z]
        if msg.header.frame_id!='map_ned' or not all(math.isfinite(v) for v in values):return
        self.set_value('current_measurement',dict(vector_mps=values,stamp=self.header_time(msg.header),received_at=time.time()))

    def on_control_telemetry(self,msg):
        try:
            value=json.loads(msg.data)
            if not isinstance(value,dict):return
            self.set_value('controller_telemetry',dict(value,received_at=time.time()))
        except (ValueError,TypeError):return

    def on_control_status(self, msg):
        self.set_value('control_status', msg.data)

    def on_safety_event(self, msg):
        if msg.data:
            with self.lock:
                self.operator_ready = False
                self.reset_pending = False
            self.set_value('safety_event', {'detail': msg.data, 'stamp': time.time()})

    def publish_readiness(self):
        with self.lock:
            ready = self.operator_ready
        msg = ModeReadiness()
        msg.auv_ready = ready
        msg.detail = '地面站操作员已确认 AUV 就绪' if ready else '等待地面站操作员确认 AUV 就绪'
        self.readiness_pub.publish(msg)

    def set_operator_readiness(self, ready):
        if not isinstance(ready, bool):
            raise ValueError('就绪状态必须是布尔值')
        with self.lock:
            if self.last_mode_state not in ('S1', 'S6'):
                raise ValueError('只能在 S1 或应急复位期间确认就绪')
            if ready and self.last_mode_state == 'S6' and not self.reset_pending:
                raise ValueError('请先提交应急复位请求，再确认就绪')
            self.operator_ready = ready
        self.publish_readiness()
        return {'ok': True, 'detail': '已确认 AUV 就绪' if ready else '已撤销 AUV 就绪确认'}

    def on_planner_parameters(self, msg):
        try:
            values = json.loads(msg.data)
            names = ('cruise_speed_mps', 'foil_cruise_speed_mps',
                     'lookahead_m', 'slowdown_distance_m')
            if not isinstance(values, dict) or not all(math.isfinite(float(values[name])) for name in names):
                return
            self.set_value('planner_params', {name: float(values[name]) for name in names})
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            return

    @staticmethod
    def png_chunk(kind, payload):
        return (struct.pack('>I', len(payload)) + kind + payload
                + struct.pack('>I', zlib.crc32(kind + payload) & 0xffffffff))

    @classmethod
    def image_to_png(cls, message):
        width, height = int(message.width), int(message.height)
        encodings = {'rgb8': 3, 'bgr8': 3, 'rgba8': 4, 'bgra8': 4, 'mono8': 1}
        channels = encodings.get(message.encoding.lower())
        if (channels is None or not 0 < width <= 1280 or not 0 < height <= 720
                or message.step < width * channels or len(message.data) < message.step * height):
            return None
        encoding = message.encoding.lower()
        try:
            source = np.frombuffer(message.data, dtype=np.uint8,
                                   count=message.step * height).reshape(height, message.step)
            pixels = source[:, :width * channels].reshape(height, width, channels)
        except (BufferError, TypeError, ValueError):
            return None
        if encoding in ('bgr8', 'bgra8'):
            rgb = pixels[:, :, :3][:, :, ::-1]
        elif encoding == 'rgba8':
            rgb = pixels[:, :, :3]
        elif encoding == 'mono8':
            rgb = np.repeat(pixels, 3, axis=2)
        else:
            rgb = pixels
        # Prefix each scanline with PNG's no-filter byte. NumPy handles the
        # channel conversion in bulk so camera callbacks do not block ROS
        # state subscriptions on a Python loop for every pixel.
        filtered = np.zeros((height, 1 + width * 3), dtype=np.uint8)
        filtered[:, 1:] = rgb.reshape(height, width * 3)
        header = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + cls.png_chunk(b'IHDR', header)
                + cls.png_chunk(b'IDAT', zlib.compress(filtered.tobytes(), 1))
                + cls.png_chunk(b'IEND', b''))

    def on_camera_image(self, message):
        image = self.image_to_png(message)
        if image is None:
            return
        received = time.time()
        with self.lock:
            self.camera_frame_seq += 1
            frame_id = f"{self.header_time(message.header):.9f}-{self.camera_frame_seq}"
            self.camera_png = image
            self.camera_frames.append((frame_id, image, received))
            self.snapshot['camera'] = {'width': int(message.width), 'height': int(message.height),
                                       'stamp': self.header_time(message.header),
                                       'frame_id': frame_id,
                                       'received_at': received}
            self.snapshot['updated_at'] = received

    def current_camera_png(self, frame_id=None):
        with self.lock:
            if frame_id is None:
                frame = self.camera_frames[-1] if self.camera_frames else None
            else:
                frame = next((item for item in reversed(self.camera_frames)
                              if item[0] == frame_id), None)
            if frame is None or time.time() - frame[2] > 3.:
                return None
            return frame[1]

    @staticmethod
    def interpolate_pose_history(history, stamp, *, max_edge_age=.25):
        """Interpolate a pose series at one simulation timestamp."""
        if not history:
            return None
        rows = list(history)
        if stamp <= rows[0]['stamp']:
            return dict(rows[0]) if rows[0]['stamp'] - stamp <= max_edge_age else None
        for before, after in zip(rows, rows[1:]):
            if before['stamp'] <= stamp <= after['stamp']:
                span = after['stamp'] - before['stamp']
                if span <= 0.:
                    return dict(after)
                ratio = (stamp - before['stamp']) / span
                result = dict(before)
                for key in ('north_m', 'east_m', 'down_m', 'speed_mps',
                            'roll_rad', 'pitch_rad'):
                    if key in before and key in after:
                        result[key] = before[key] + ratio * (after[key] - before[key])
                angle = math.atan2(math.sin(after['heading_rad'] - before['heading_rad']),
                                   math.cos(after['heading_rad'] - before['heading_rad']))
                result['heading_rad'] = before['heading_rad'] + ratio * angle
                result['stamp'] = stamp
                result['received_at'] = max(before['received_at'], after['received_at'])
                return result
        latest = rows[-1]
        return dict(latest) if stamp - latest['stamp'] <= max_edge_age else None

    def camera_time_truth(self, stamp):
        """Return Stonefish truth interpolated at the camera frame timestamp."""
        return self.interpolate_pose_history(self.truth_history, stamp)

    def camera_time_navigation(self, stamp):
        """Return navigation estimate interpolated at that same frame timestamp."""
        return self.interpolate_pose_history(self.navigation_history, stamp)

    def state(self):
        with self.lock:
            data = dict(self.snapshot)
            data['track'] = list(self.track)
            data['truth_track'] = list(self.truth_track)
            camera = data.get('camera')
            data['camera_aligned_truth'] = (self.camera_time_truth(camera['stamp'])
                                            if camera else None)
            data['camera_aligned_position'] = (self.camera_time_navigation(camera['stamp'])
                                               if camera else None)
            if camera and time.time()-camera['received_at'] <= 1.:
                alignment_stamp = camera['stamp']
                data['alignment_source'] = 'camera'
            elif data.get('truth'):
                alignment_stamp = data['truth']['stamp']
                data['alignment_source'] = 'truth'
            else:
                alignment_stamp = None
                data['alignment_source'] = None
            data['aligned_truth'] = (self.camera_time_truth(alignment_stamp)
                                     if alignment_stamp is not None else None)
            data['aligned_position'] = (self.camera_time_navigation(alignment_stamp)
                                        if alignment_stamp is not None else None)
            return data

    def publish_mission(self, payload):
        if self.mission_pub.get_subscription_count() == 0:
            raise RuntimeError('mission_manager 未连接，请先启动 ROS2 闭环')
        waypoints = payload.get('waypoints')
        if not isinstance(waypoints, list) or not 1 <= len(waypoints) <= 100:
            raise ValueError('任务需要 1 至 100 个航点')
        mission_id = str(payload.get('mission_id') or 'web_' + uuid4().hex[:16])[:64]
        mission = WaypointMission()
        mission.mission_id = mission_id
        for index, item in enumerate(waypoints):
            if not isinstance(item, dict):
                raise ValueError(f'航点 {index + 1} 格式错误')
            values = [float(item.get(k, float('nan'))) for k in
                      ('north_m', 'east_m', 'down_m', 'acceptance_radius_m')]
            if not all(math.isfinite(v) for v in values):
                raise ValueError(f'航点 {index + 1} 包含无效数值')
            north, east, down, radius = values
            mode = str(item.get('required_mode', ''))
            if abs(north) > 20000 or abs(east) > 20000 or not -10 <= down <= 70:
                raise ValueError(f'航点 {index + 1} 超出任务坐标范围')
            if not .2 <= radius <= 1000 or mode not in ('AUV', 'FOIL'):
                raise ValueError(f'航点 {index + 1} 半径或模态无效')
            if mode == 'FOIL' and self.state().get('foil_available') is not True:
                raise ValueError(f'航点 {index + 1} 要求 FOIL，但当前控制配置未启用或尚未确认；请使用 AUV 航点')
            wp = Waypoint()
            wp.north_m, wp.east_m, wp.down_m, wp.acceptance_radius_m = values
            wp.required_mode = mode
            mission.waypoints.append(wp)
        self.mission_pub.publish(mission)
        return {'ok': True, 'mission_id': mission_id, 'published_waypoints': len(waypoints)}

    def cancel_mission(self, mission_id):
        if not mission_id:
            raise ValueError('任务 ID 不能为空')
        current = self.state()['mission']
        if not current or current['mission_id'] != mission_id:
            raise ValueError('任务 ID 与当前任务不符')
        if current['phase'] in ('T0', 'T7'):
            raise ValueError('当前状态不能取消或正在应急保持')
        msg = String()
        msg.data = mission_id
        self.cancel_pub.publish(msg)
        return {'ok': True, 'mission_id': mission_id, 'phase': 'T6'}

    def request_safety_reset(self, operator):
        mode = self.state()['mode']
        if not mode or mode['state'] != 'S6':
            raise ValueError('主状态机不在 S6，应急复位请求已拒绝')
        if self.reset_pub.get_subscription_count() == 0:
            raise RuntimeError('mode_manager 未连接')
        msg = String()
        msg.data = 'operator_acknowledged:' + (operator[:64] or 'local_operator')
        with self.lock:
            self.operator_ready = False
            self.reset_pending = True
        self.reset_pub.publish(msg)
        return {'ok': True, 'detail': '已提交复位请求；排除故障后请重新确认 AUV 就绪'}

    def set_planner_parameters(self, payload):
        bounds = {'cruise_speed_mps': (.2, 5.0),
                  'foil_cruise_speed_mps': (10.0, 20.0),
                  'lookahead_m': (2.0, 150.0),
                  'slowdown_distance_m': (1.0, 100.0)}
        if set(payload) != set(bounds):
            raise ValueError('请提交全部四项航迹参数')
        values = {}
        for name, limits in bounds.items():
            try:
                value = float(payload[name])
            except (TypeError, ValueError):
                raise ValueError(name + ' 必须是数值')
            if not math.isfinite(value) or not limits[0] <= value <= limits[1]:
                raise ValueError(f'{name} 必须在 {limits[0]} 至 {limits[1]} 范围内')
            values[name] = value
        if not self.planner_parameters_client.wait_for_service(timeout_sec=.5):
            raise RuntimeError('path_planner 参数服务未连接')
        request = SetParameters.Request()
        for name, value in values.items():
            parameter = RosParameter()
            parameter.name = name
            parameter.value.type = ParameterType.PARAMETER_DOUBLE
            parameter.value.double_value = value
            request.parameters.append(parameter)
        future = self.planner_parameters_client.call_async(request)
        deadline = time.monotonic() + 2.0
        while not future.done() and time.monotonic() < deadline:
            time.sleep(.01)
        if not future.done():
            raise RuntimeError('path_planner 参数服务响应超时')
        response = future.result()
        failed = [item.reason for item in response.results if not item.successful]
        if failed:
            raise ValueError('; '.join(failed))
        return {'ok': True, 'parameters': values, 'detail': '航迹引导参数已更新'}


class Handler(BaseHTTPRequestHandler):
    node = None
    web_root = None

    def log_message(self, fmt, *args):
        message = fmt % args
        # The browser polls state at 10 Hz and requests each camera frame once.
        # Logging every successful read floods the launch output during long
        # simulations; retain HTTP errors and non-GET requests for diagnosis.
        if message.startswith('"GET '):
            try:
                status = int(message.rsplit('"', 1)[1].strip().split()[0])
            except (IndexError, ValueError):
                status = 500
            if status < 400:
                return
        self.node.get_logger().info(message)

    def local_origin(self):
        host = urlparse('//' + self.headers.get('Host', '')).hostname
        if host not in ('127.0.0.1', 'localhost', '::1'):
            return False
        origin = self.headers.get('Origin')
        if origin is None:
            return True
        origin_host = urlparse(origin).hostname
        return origin_host in ('127.0.0.1', 'localhost', '::1')

    def send_json(self, status, value):
        data = json.dumps(self.json_safe(value), ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    @staticmethod
    def json_safe(value):
        """Keep malformed sensor samples from breaking every dashboard poll."""
        if isinstance(value, float):
            return value if math.isfinite(value) else None
        if isinstance(value, dict):
            return {key: Handler.json_safe(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [Handler.json_safe(item) for item in value]
        return value

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/api/simulation/state':
            try:return self.send_json(200,self.node.simulation.state())
            except (ValueError,RuntimeError) as exc:return self.send_json(503,{'ok':False,'error':str(exc)})
        if path == '/api/simulation/history':
            query=parse_qs(urlparse(self.path).query)
            try:
                start=max(0,int(query.get('from',['0'])[0]));epoch=int(query.get('epoch',['-1'])[0])
                body,mime=self.node.simulation.request(f'/api/ui/history?from={start}&epoch={epoch}')
                return self.send_json(200,json.loads(body))
            except (ValueError,RuntimeError) as exc:return self.send_json(503,{'ok':False,'error':str(exc)})
        if path == '/api/simulation/csv':
            try:body,mime=self.node.simulation.request('/api/csv')
            except (ValueError,RuntimeError) as exc:return self.send_json(503,{'ok':False,'error':str(exc)})
            self.send_response(200);self.send_header('Content-Type','text/csv; charset=utf-8');self.send_header('Content-Disposition','attachment; filename=v14_trajectory.csv');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        if path == '/api/state':
            return self.send_json(200, self.node.state())
        if path == '/api/camera.png':
            requested = parse_qs(urlparse(self.path).query).get('frame', [None])[0]
            body = self.node.current_camera_png(requested)
            if body is None:
                return self.send_json(410, {'ok': False, 'error': '请求的相机仿真帧已过期'})
            self.send_response(200)
            self.send_header('Content-Type', 'image/png')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        asset = {'/': 'index.html', '/app.js': 'app.js', '/style.css': 'style.css', '/simulation.js':'simulation.js'}.get(path)
        if asset is None:
            return self.send_json(404, {'ok': False, 'error': 'not found'})
        body = (self.web_root / asset).read_bytes()
        mime = 'text/html; charset=utf-8' if asset.endswith('.html') else (
            'text/javascript; charset=utf-8' if asset.endswith('.js') else 'text/css; charset=utf-8')
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get('Content-Length', '0'))
        if not 1 <= length <= 64 * 1024:
            raise ValueError('请求体为空或超过 64 KiB')
        return json.loads(self.rfile.read(length))

    def do_POST(self):
        if not self.local_origin():
            return self.send_json(403, {'ok': False, 'error': '仅允许本机网页控制'})
        path = urlparse(self.path).path
        try:
            payload = self.read_json()
            if path == '/api/simulation/action':
                result=self.node.simulation.action(payload)
            elif path == '/api/mission':
                result = self.node.publish_mission(payload)
            elif path == '/api/cancel':
                result = self.node.cancel_mission(str(payload.get('mission_id', '')))
            elif path == '/api/safety/reset':
                result = self.node.request_safety_reset(str(payload.get('operator', '')))
            elif path == '/api/readiness':
                result = self.node.set_operator_readiness(payload.get('ready'))
            elif path == '/api/control-parameters':
                result = self.node.set_planner_parameters(payload)
            else:
                return self.send_json(404, {'ok': False, 'error': 'not found'})
            return self.send_json(202, result)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return self.send_json(400, {'ok': False, 'error': str(exc)})
        except RuntimeError as exc:
            return self.send_json(503, {'ok': False, 'error': str(exc)})

    def do_OPTIONS(self):
        self.send_response(405)
        self.end_headers()


def main():
    rclpy.init()
    node = GroundStation()
    Handler.node = node
    Handler.web_root = Path(get_package_share_directory('ground_station_web')) / 'web'
    server = ThreadingHTTPServer((node.host, node.port), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, name='ground-station-http', daemon=True)
    thread.start()
    node.get_logger().info(f'网页上位机已启动：http://{node.host}:{node.port}')

    stop_requested = threading.Event()

    def request_stop(_signum, _frame):
        # Let the ROS executor return normally, then stop the HTTP polling
        # thread from this main thread. A direct KeyboardInterrupt during
        # server.shutdown() can otherwise leave teardown half complete.
        stop_requested.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    try:
        while not stop_requested.is_set() and rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    finally:
        if rclpy.ok():
            rclpy.shutdown()
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)
        node.destroy_node()


if __name__ == '__main__':
    main()
