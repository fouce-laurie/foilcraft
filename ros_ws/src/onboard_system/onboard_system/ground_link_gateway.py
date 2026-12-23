"""地面站业务节点：DDS请求分发、参数事务、遥测汇总与任务注册桥。

设备连接和字节协议由device_io承载；本节点只通过ROS话题和服务交换运行数据。
"""
from collections import OrderedDict
import json
import math
from pathlib import Path
import time

import rclpy
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Empty, String
from vehicle_interfaces.msg import MissionRegistrationAck, WaypointMission
import yaml

def json_message(value):
    def finite(item):
        if isinstance(item, dict):
            return {key: finite(value) for key, value in item.items()}
        if isinstance(item, (list, tuple)):
            return [finite(value) for value in item]
        return None if isinstance(item, float) and not math.isfinite(item) else item

    return String(data=json.dumps(finite(value), allow_nan=False, ensure_ascii=False))


def command_disposition(kind, code):
    """返回接入层处理能力；接收/转交均不等于设备执行完成。"""
    if kind == 'switch':
        if code == 0x69:
            return 'forwarded', '转交 safety/event 请求应急锁存；尚无上浮执行闭环'
        if code in range(0x62, 0x66) or code == 0x7f:
            return 'ambiguous', '表 2 内容为空或推进器2开/停定义冲突'
        if 0x60 <= code <= 0x81:
            return 'unsupported', '缺少对应业务接口/执行反馈；未执行'
    elif kind == 'combination':
        if code in (0x23, 0x26, 0x41, 0x42):
            return 'ambiguous', '表 3 指令码重复或动作未定义；未执行'
        if 0x20 <= code <= 0x40 and code != 0x3f:
            return 'unsupported', '注入量编码或业务执行接口未完成；未执行'
    return 'undefined', '文档未定义该指令码（包括空指令码）；未执行'


class GroundLinkGateway(Node):
    def __init__(self):
        super().__init__('ground_link_gateway')
        from ament_index_python.packages import get_package_share_directory
        default = str(Path(get_package_share_directory('device_io')) / 'config/io.yaml')
        self.declare_parameter('io_config_file', default, ParameterDescriptor(read_only=True))
        content = yaml.safe_load(Path(self.get_parameter('io_config_file').value).read_text(encoding='utf8'))
        self.registration_pub = self.create_publisher(WaypointMission, 'mission/register', 10)
        self.ground_ack_pub = self.create_publisher(MissionRegistrationAck, 'ground/task_registration_ack', 10)
        self.link_status_pub = self.create_publisher(Empty, 'link/status', 10)
        self.link_detail_pub = self.create_publisher(String, 'ground/link_status', 10)
        self.decoded_pub = self.create_publisher(String, 'ground/decoded_control', 10)
        self.report_pub = self.create_publisher(String, 'ground/command_report', 10)
        self.emergency_pub = self.create_publisher(String, 'safety/event', 10)
        self.create_subscription(WaypointMission, 'ground/task_registration', self.on_ground_task, 10)
        self.create_subscription(MissionRegistrationAck, 'mission/registration_ack', self.on_registration_ack, 10)
        self.ground_business = GroundBusiness(self, content['ground_business'])
        cfg = content.get('hmi_v11', {})
        if cfg.get('enabled', False):
            from .hmi_mission import HmiMission
            if content.get('ground_link', {}).get('enabled', False):
                raise ValueError('select exactly one ground protocol')
            path = self.declare_parameter('navigation_config_file', '').value
            params = yaml.safe_load(Path(path).read_text()) if path else {}
            nav = params.get('navigation_fusion', {}).get('ros__parameters', {})
            cfg['attitude_limit'] = params.get('safety_supervisor', {}).get('ros__parameters', {}).get('maximum_attitude_deg')
            self.ground_business.hmi = HmiMission(self.ground_business, cfg, nav)
        self.create_timer(1.0, self.ground_business.publish_link_status)

    def on_ground_task(self, message):
        self.registration_pub.publish(message)

    def on_registration_ack(self, message):
        self.ground_ack_pub.publish(message)
        if self.ground_business.hmi:
            self.ground_business.hmi.ack(message)


# 业务允许范围来自现有 path_planner 的运行时接口；不进入IO编解码层。
PLANNER_LIMITS = {'cruise_speed_mps': (0.2, 5.0), 'foil_cruise_speed_mps': (10.0, 20.0),
                  'lookahead_m': (2.0, 150.0), 'slowdown_distance_m': (1.0, 100.0)}


class ParameterBackend:
    """Humble 原生参数服务；异步调用，不依赖较新发行版的参数客户端。"""
    def __init__(self, node, target):
        from rcl_interfaces.srv import GetParameters, SetParametersAtomically
        self.get_service = GetParameters
        self.set_service = SetParametersAtomically
        self.reader = node.create_client(GetParameters, target.rstrip('/') + '/get_parameters')
        self.writer = node.create_client(SetParametersAtomically, target.rstrip('/') + '/set_parameters_atomically')

    def services_are_ready(self):
        return self.reader.service_is_ready() and self.writer.service_is_ready()

    def get_parameters(self, names):
        return self.reader.call_async(self.get_service.Request(names=list(names)))

    def set_parameters_atomically(self, parameters):
        return self.writer.call_async(self.set_service.Request(parameters=[p.to_parameter_msg() for p in parameters]))


class GroundBusiness:
    """原地面节点内的业务处理：DDS请求→分发/参数事务→DDS响应。

    汇总导航、控制与设备状态，发布待上传遥测；不持有网络连接或发送线报文。
    """
    def __init__(self, node, config):
        from nav_msgs.msg import Odometry
        from sensor_msgs.msg import NavSatFix
        from vehicle_interfaces.msg import ActuatorCommand, LosGuidance, NavigationStatus
        self.hmi = None
        self.node = node
        self.config = config
        self.timeout = float(config.get('service_timeout_sec', 2.0))
        self.data_timeout = float(config.get('data_timeout_sec', 1.0))
        self.duplicate_window = float(config.get('duplicate_window_sec', 2.0))
        self.request_timeout = float(config.get('request_timeout_sec', 1.0))
        if not 0.1 <= self.timeout <= 10 or not 0.05 <= self.data_timeout <= 10:
            raise ValueError('invalid business service/data timeout')
        if not 0.1 <= self.duplicate_window <= 30 or not 0.05 <= self.request_timeout <= 10:
            raise ValueError('invalid business duplicate/request timeout')
        if config.get('no_command_code') != 0 or config.get('active_bearer', 255) not in (0, 1, 2, 3, 255):
            raise ValueError('undefined business no-command or bearer code')
        self.pages = config.get('parameter_pages', [])
        page_ids = set()
        for page in self.pages:
            key = (page['function'], page['page'])
            if any(type(v) is not int or not 0 <= v <= 255 for v in key) or key in page_ids:
                raise ValueError('invalid or duplicate business parameter page')
            page_ids.add(key)
            self.validate_page(page)
        self.clients = {target: ParameterBackend(node, target) for target in sorted({p['node'] for p in self.pages})}
        self.pending = None
        self.write_uncertain = False
        self.cache = {}
        self.samples = {}
        self.field_timeouts = {}
        self.seen = OrderedDict()
        self.counts = dict(received=0, duplicate=0, invalid=0)
        self.subscriptions = []
        self.response_pub = node.create_publisher(String, 'io/ground/response', 100)
        self.telemetry_pub = node.create_publisher(String, 'io/ground/telemetry', 10)
        self.subscriptions.append(node.create_subscription(String, 'io/ground/request', self.on_request, 100))
        self.subscriptions.append(node.create_subscription(String, 'io/ground/status', self.on_io_status, 10))
        self.subscriptions.append(node.create_subscription(Odometry, 'navigation/odometry', self.on_odometry, 10))
        self.subscriptions.append(node.create_subscription(NavigationStatus, 'navigation/quality', lambda m: self.remember('quality', m), 10))
        self.subscriptions.append(node.create_subscription(LosGuidance, 'planning/los_guidance', self.on_guidance, 10))
        self.subscriptions.append(node.create_subscription(ActuatorCommand, 'actuators/mcu_a/command', self.on_actuator, 10))
        for topic in ('navigation/input/gps', 'navigation/input/rtk'):
            self.subscriptions.append(node.create_subscription(NavSatFix, topic, self.on_fix, qos_profile_sensor_data))
        for board in ('a', 'b'):
            self.subscriptions.append(node.create_subscription(String, f'io/mcu_{board}_gateway/status', lambda m, b=board: self.on_status(b, m), 10))
        for binding in config.get('json_telemetry_sources', []):
            ttl = float(binding.get('data_timeout_sec', self.data_timeout))
            if not 0.01 <= ttl <= self.data_timeout:
                raise ValueError('invalid source freshness limit')
            self.field_timeouts.update({field: ttl for field in binding['fields']})
            self.subscriptions.append(node.create_subscription(String, binding['topic'], lambda m, b=binding: self.on_json(m, b), 10))
        self.timer = node.create_timer(0.05, self.poll)

    def parameter_page(self, decoded):
        if decoded['operation'] not in (0, 1):
            raise ValueError('parameter operation must be 0=write or 1=query')
        pages = [p for p in self.pages if (p['function'], p['page']) == (decoded['function'], decoded['page'])]
        if len(pages) != 1:
            raise ValueError('unknown or duplicate parameter page')
        page = pages[0]
        self.validate_page(page)
        values = decoded['values']
        if decoded['operation'] == 0:
            for name, value in zip(page['parameters'], values):
                lo, hi = PLANNER_LIMITS[name]
                if not math.isfinite(value) or not lo <= value <= hi:
                    raise ValueError(name + ' outside runtime limits')
        return page, values, decoded['operation']

    @staticmethod
    def validate_page(page):
        if page['node'].rstrip('/').split('/')[-1] != 'path_planner':
            raise ValueError('runtime backend not verified for this node')
        names = page['parameters']
        if len(names) != 2 or len(set(names)) != 2 or any(n not in PLANNER_LIMITS for n in names):
            raise ValueError('page must contain two supported runtime planner parameters')

    def remember(self, name, value):
        self.cache[name] = (time.monotonic(), value)

    def recent(self, name):
        stamp, value = self.cache.get(name, (0.0, None))
        return value if time.monotonic() - stamp <= self.data_timeout else None

    def stamped(self, message):
        stamp = message.header.stamp.sec + message.header.stamp.nanosec * 1e-9
        age = self.node.get_clock().now().nanoseconds * 1e-9 - stamp
        return stamp > 0 and -0.05 <= age <= self.data_timeout

    def put(self, **values):
        now = time.monotonic()
        for name, value in values.items():
            self.samples[name] = (now, value)

    def on_status(self, board, message):
        try:
            status = json.loads(message.data)
            stamp = status['receipt_stamp_sec']
            age = self.node.get_clock().now().nanoseconds * 1e-9 - stamp
            self.remember('mcu_' + board, bool(status['data_fresh'] is True and status['protocol_confirmed'] is True and -0.05 <= age <= self.data_timeout))
        except (ValueError, KeyError, TypeError):
            self.remember('mcu_' + board, False)

    def on_json(self, message, binding):
        try:
            envelope = json.loads(message.data)
            stamp = envelope['receipt_stamp_sec']
            age = self.node.get_clock().now().nanoseconds * 1e-9 - stamp
            if not envelope.get('protocol_confirmed') or not -0.05 <= age <= self.data_timeout:
                return
            values = {}
            for field, path in binding['fields'].items():
                value = envelope
                for part in path.split('.'):
                    value = value[int(part)] if isinstance(value, list) else value[part]
                values[field] = value
            # valid_path适用于深度/液位等有valid位的值；每个绑定可单独配置。
            if binding.get('valid_path'):
                valid = envelope
                for part in binding['valid_path'].split('.'):
                    valid = valid[part]
                if valid != 1:
                    return
            self.put(**values)
        except (ValueError, KeyError, TypeError, IndexError):
            return

    def on_fix(self, message):
        if not self.hmi and self.stamped(message) and message.status.status >= 0:
            self.put(longitude_deg=message.longitude, latitude_deg=message.latitude)

    def on_guidance(self, message):
        if self.hmi:
            self.remember('los', message if message.valid and self.stamped(message) else None)
        elif message.valid and self.stamped(message):
            self.put(target_speed_mps=message.target_speed_mps, target_depth_m=message.target_down_m)
        # 航迹角不能冒充艏向角；这里不填 target_heading_deg。

    def on_actuator(self, message):
        if message.enabled and self.stamped(message):
            if self.hmi:
                self.put(servo9_target_deg=message.rudder_deg,
                         **{f'servo{i}_target_deg': x for i,x in enumerate(message.foil_deg, 1)})
            self.put(motor1_target_rpm=message.propeller_rpm, motor2_target_rpm=message.fixed_propeller_rpm)

    def on_odometry(self, message):
        quality = self.recent('quality')
        if quality is None or not quality.valid or not self.stamped(message) or not self.stamped(quality):
            return
        if message.header.frame_id != 'map_ned' or message.child_frame_id != 'base_link':
            return
        linear = message.twist.twist.linear
        q = message.pose.pose.orientation
        norm = q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w
        if not math.isfinite(norm) or abs(norm - 1) > 0.01:
            return
        roll = math.atan2(2*(q.w*q.x + q.y*q.z), 1 - 2*(q.x*q.x + q.y*q.y))
        pitch = math.asin(max(-1.0, min(1.0, 2*(q.w*q.y - q.z*q.x))))
        yaw = math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))
        if self.hmi:
            self.hmi.position(message.pose.pose.position)
            rates = message.twist.twist.angular
            self.put(angular_x=rates.x, angular_y=rates.y, angular_z=rates.z)
        self.put(u_mps=linear.x, v_mps=linear.y, w_mps=linear.z,
                 speed_mps=linear.x if self.hmi else math.sqrt(linear.x**2 + linear.y**2 + linear.z**2),
                 depth_m=message.pose.pose.position.z, heading_deg=math.degrees(yaw) % 360,
                 pitch_deg=math.degrees(pitch), roll_deg=math.degrees(roll))

    def values(self):
        now = time.monotonic()
        values = {k: v for k, (t, v) in self.samples.items() if now - t <= self.field_timeouts.get(k, self.data_timeout)}
        quality = self.recent('quality')
        if quality is not None and self.stamped(quality):
            values.update(ins_status=int(quality.ins_fresh), dvl_status=int(quality.velocity_fresh and quality.velocity_source == 'dvl'), gnss_status=int(quality.horizontal_fix_fresh))
        # 未知链路按异常处理；一体化模块在线不代表两种承载都在线。
        bits = 255
        if self.recent('mcu_a'):
            bits &= ~(1 << 3)
        if self.recent('mcu_b'):
            bits &= ~(1 << 4)
        if quality is not None and self.stamped(quality) and quality.valid:
            bits &= ~(1 << 5)
        online = bool((self.recent('ground_io') or {}).get('online', False))
        bearer = self.config.get('active_bearer', 255)
        if online and bearer in (1, 2, 3):
            bits &= ~(1 << (bearer - 1))
        values.update(communication_bits=bits, active_bearer=bearer if online else 0)
        if self.hmi:
            self.hmi.telemetry(values, quality)
        return values

    def on_io_status(self, message):
        try:
            value = json.loads(message.data)
            stamp = value['receipt_stamp_sec']
            if not math.isfinite(stamp) or not -0.05 <= self.node.get_clock().now().nanoseconds * 1e-9 - stamp <= self.data_timeout:
                return
            self.remember('ground_io', value)
        except (ValueError, KeyError, TypeError):
            return

    def on_request(self, message):
        from types import SimpleNamespace
        try:
            if len(message.data) > 4096:
                raise ValueError('oversized ground request')
            value = json.loads(message.data)
            if value.get('wire_profile', 'v09') != ('hmi_v11' if self.hmi else 'v09'):
                raise ValueError('ground profile mismatch')
            request_id = value['request_id']
            if not isinstance(request_id, str) or not 1 <= len(request_id) <= 160:
                raise ValueError('invalid request correlation')
            octets = [value[k] for k in ('mode', 'cycle', 'switch_code', 'combination_code')]
            if not isinstance(value['joystick'], list) or len(value['joystick']) != 4:
                raise ValueError('invalid joystick fields')
            if any(type(v) is not int or not 0 <= v <= 255 for v in octets + value['joystick']):
                raise ValueError('request fields must be uint8')
            injection = bytes.fromhex(value['injection_hex'])
            if len(injection) != 31:
                raise ValueError('invalid injection size')
            stamp = value['receipt_stamp_sec']
            if isinstance(stamp, bool) or not isinstance(stamp, (int, float)) or not math.isfinite(stamp):
                raise ValueError('invalid receipt timestamp')
            frame = SimpleNamespace(request_id=request_id, mode=octets[0], cycle=octets[1],
                switch=octets[2], combination=octets[3], joystick=tuple(value['joystick']),
                injection=injection, parameter_page=value.get('parameter_page'))
            frame.point = value.get('point')
            frame.key = (*octets, frame.joystick, injection)
            if self.hmi:
                frame.key = (request_id.split('/')[0], *frame.key)
            age = self.node.get_clock().now().nanoseconds * 1e-9 - stamp
            if stamp <= 0 or not -0.05 <= age <= self.request_timeout:
                for kind, code in ((0, frame.switch), (1, frame.combination)):
                    if code != self.config['no_command_code']:
                        self.emit(frame, kind, code, 'rejected', injection, detail='request expired before business dispatch')
                return
            self.handle_frame(frame)
        except (ValueError, TypeError, KeyError, OverflowError):
            self.counts['invalid'] += 1

    def handle_frame(self, frame):
        now = time.monotonic()
        self.counts['received'] += 1
        self.node.link_status_pub.publish(Empty())
        while self.seen and now - next(iter(self.seen.values()))['time'] >= self.duplicate_window:
            self.seen.popitem(last=False)
        duplicate = frame.key in self.seen
        self.node.decoded_pub.publish(json_message(dict(cycle=frame.cycle, switch_code=frame.switch,
            combination_code=frame.combination, injection_hex=frame.injection.hex(), duplicate=duplicate)))
        if duplicate:
            self.counts['duplicate'] += 1
            for report in self.seen[frame.key]['reports'].values():
                _, kind, code, status, injection, parameter_values = report
                self.emit(frame, kind, code, status, injection, detail='duplicate frame; cached result, not re-executed',
                          parameter_values=parameter_values, cache=False)
            return
        self.seen[frame.key] = dict(time=now, reports={})
        if len(self.seen) > 256:
            self.seen.popitem(last=False)
        if self.hmi:
            return self.hmi.handle(frame)
        for kind, code in ((0, frame.switch), (1, frame.combination)):
            if code == self.config['no_command_code']:
                continue
            if kind == 0 and code == 0x69:
                self.node.emergency_pub.publish(String(data='ground:emergency_surface_request'))
                self.emit(frame, kind, code, 'received', frame.injection,
                          detail='safety event forwarded; surfacing completion not verified')
            elif kind == 1 and code == 0x22:
                self.start_parameter(frame)
            else:
                ambiguous = (kind == 0 and (0x62 <= code <= 0x65 or code == 0x7f)) or (kind == 1 and code in (0x23, 0x26, 0x41, 0x42))
                self.emit(frame, kind, code, 'ambiguous' if ambiguous else 'unsupported', frame.injection,
                          detail='no verified encoding/runtime interface; no action dispatched')

    def emit(self, frame, kind, code, status, injection, detail='', cache=True, parameter_values=None):
        if cache and frame.key in self.seen:
            self.seen[frame.key]['reports'][kind] = (frame, kind, code, status, injection, parameter_values)
        response = dict(request_id=frame.request_id, stamp_sec=self.node.get_clock().now().nanoseconds * 1e-9,
            cycle=frame.cycle, kind=kind, code=code, status=status, detail=detail, injection_hex=injection.hex())
        if parameter_values is not None:
            response['parameter_values'] = list(parameter_values)
        self.node.report_pub.publish(json_message(response))
        self.response_pub.publish(json_message(response))

    def parameter_client(self, target):
        if target not in self.clients:
            self.clients[target] = ParameterBackend(self.node, target)
        return self.clients[target]

    def start_parameter(self, frame):
        from rclpy.parameter import Parameter
        op = None
        try:
            page, values, operation = self.parameter_page(frame.parameter_page)
            write = operation == 0
            if self.pending is not None:
                raise ValueError('parameter transaction busy; retry after result')
            if write and (not self.config.get('parameter_write_enabled', False) or self.write_uncertain):
                raise ValueError('parameter writes disabled or previous write outcome uncertain')
            client = self.parameter_client(page['node'])
            if not client.services_are_ready():
                raise ValueError('runtime parameter services unavailable')
            op = dict(frame=frame, page=page, write=write, values=values,
                      deadline=time.monotonic() + self.timeout, stage='set' if write else 'get')
            self.pending = op
            if write:
                future = client.set_parameters_atomically([Parameter(n, value=float(v)) for n, v in zip(page['parameters'], values)])
            else:
                future = client.get_parameters(page['parameters'])
            self.emit(frame, 1, 0x22, 'pending', frame.injection, detail='waiting for owning node')
            future.add_done_callback(lambda f: self.parameter_done(op, f))
        except (ValueError, TypeError, KeyError, RuntimeError) as exc:
            uncertain = op is not None and self.pending is op and op['write']
            if op is not None and self.pending is op:
                self.pending = None
            self.write_uncertain |= uncertain
            self.emit(frame, 1, 0x22, 'uncertain' if uncertain else 'rejected', frame.injection, detail=str(exc))

    def parameter_done(self, op, future):
        from rcl_interfaces.msg import ParameterType
        if self.pending is not op:
            return  # 远端可能晚执行；超时后锁止写入，不能声称已回滚。
        frame = op['frame']
        try:
            response = future.result()
            if op['stage'] == 'set':
                if not response.result.successful:
                    self.pending = None
                    self.emit(frame, 1, 0x22, 'rejected', frame.injection, detail=response.result.reason)
                    return
                op['stage'] = 'get'
                op['deadline'] = time.monotonic() + self.timeout
                future = self.parameter_client(op['page']['node']).get_parameters(op['page']['parameters'])
                future.add_done_callback(lambda f: self.parameter_done(op, f))
                return
            if len(response.values) != 2 or any(v.type != ParameterType.PARAMETER_DOUBLE for v in response.values):
                raise ValueError('runtime parameter readback missing or wrong type')
            values = [v.double_value for v in response.values]
            if op['write'] and any(not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9) for a, b in zip(values, op['values'])):
                raise ValueError('runtime readback differs from requested values')
            if not all(math.isfinite(v) for v in values):
                raise ValueError('runtime parameter readback is non-finite')
            self.pending = None
            self.emit(frame, 1, 0x22, 'applied' if op['write'] else 'queried', frame.injection, detail='owning node confirmed; values read back', parameter_values=values)
        except Exception as exc:
            self.pending = None
            self.write_uncertain |= op['write']
            self.emit(frame, 1, 0x22, 'uncertain' if op['write'] else 'rejected', frame.injection, detail=str(exc) + '; write outcome may require reconciliation')

    def poll(self):
        if self.hmi:
            self.hmi.poll()
        if self.pending is not None and time.monotonic() > self.pending['deadline']:
            op, self.pending = self.pending, None
            self.write_uncertain |= op['write']
            self.emit(op['frame'], 1, 0x22, 'timeout', op['frame'].injection,
                      detail='service timeout; remote write may still occur; further writes locked until restart')
        self.telemetry_pub.publish(json_message(dict(
            stamp_sec=self.node.get_clock().now().nanoseconds * 1e-9, values=self.values())))

    def publish_link_status(self):
        link = dict(self.recent('ground_io') or dict(configured=False, online=False, last_valid_age_sec=None))
        link.update(subsystem='integrated_lora_satellite', business_received=self.counts['received'],
            duplicate=self.counts['duplicate'], rejected_business_envelopes=self.counts['invalid'],
            parameter_transaction_pending=self.pending is not None,
            parameter_write_outcome_uncertain=self.write_uncertain)
        self.node.link_detail_pub.publish(json_message(link))



def main():
    import signal
    from rclpy.signals import SignalHandlerOptions

    # Finish the current DDS take/callback before tearing down the ROS context.
    stopping = False

    def request_stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = None
    try:
        node = GroundLinkGateway()
        while not stopping and rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.05)
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
