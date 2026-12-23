"""惊鲨航线暂存与任务事务。执行权始终在 mission_manager。"""
import json
from rclpy.qos import QoSProfile, DurabilityPolicy
import math
import time
import uuid

from navigation.fusion_core import geodetic_to_ned
from std_msgs.msg import String
from vehicle_interfaces.msg import ActuatorFeedback, ModeState, MissionStatus, Waypoint, WaypointMission


def to_wgs(north, east, origin):
    """局部 NED 投影的迭代逆变换，与导航正算使用同一椭球和高度。"""
    lat, lon, _ = origin
    if abs(lat) > 89 or not math.hypot(north, east) < 100000:
        raise ValueError('超出局部投影范围')
    for _ in range(7):
        n, e = geodetic_to_ned(lat, lon, *origin)
        if math.hypot(n-north, e-east) < .001:
            return lon, lat
        lat += math.degrees((north-n)/6378137)
        lon = (lon+math.degrees((east-e)/(6378137*math.cos(math.radians(lat))))+180)%360-180
    raise ValueError('无法反算导航位置')


class HmiMission:
    def __init__(self, business, cfg, nav):
        self.b = business
        node = business.node
        self.origin = None
        if nav.get('origin_configured') is True:
            self.origin = tuple(float(nav['origin_'+key]) for key in
                                ('latitude_deg', 'longitude_deg', 'altitude_m'))
        self.radius = float(cfg['acceptance_radius_m'])
        self.limit = float(cfg['max_distance_m'])
        if not 0 < self.radius < self.limit <= 100000:
            raise ValueError('invalid mission bounds')
        self.routes = {}
        self.plans = {}
        self.limit_deg = cfg.get('attitude_limit')
        self.last_mode = self.last_status = None
        self.reference = None
        node.create_subscription(String, 'control/telemetry', self.on_reference, 1)
        self.selected = self.session = self.pending = self.owned = None
        self.cancel = node.create_publisher(String, 'mission/cancel', 10)
        self.hardware = node.declare_parameter('hardware_io_enabled', True).value
        self.power_pending = None
        self.power_enabled = not self.hardware or cfg.get('confirmed_mcu_power') is True
        self.power_pub = node.create_publisher(String, 'io/mcu_b/command' if self.hardware
                                               else 'simulation/power_request', 10)
        node.create_subscription(String, 'io/mcu_b/power' if self.hardware
                                 else 'simulation/native_status', self.power_feedback, 10)
        node.create_subscription(ModeState, 'mode/current', self.mode,
                                 QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        node.create_subscription(ActuatorFeedback, 'actuators/feedback', self.feedback, 10)
        node.create_subscription(MissionStatus, 'mission/status', self.status, 10)

    def status(self, msg):
        self.last_status = (time.monotonic(), msg)
        if msg.mission_id.startswith('hmi-v11-'):
            self.owned = msg.mission_id
        elif msg.mission_id or msg.phase == 'T0':
            self.owned = None

    def on_reference(self, msg):
        self.reference = None
        try:
            report = json.loads(msg.data)
            stamp, mode, refs = report['stamp'], report['mode'], report['references']
            if (type(stamp) not in (int, float) or not math.isfinite(stamp) or stamp <= 0
                    or mode not in ('S2', 'S3', 'S4', 'S5') or not isinstance(refs, dict)):
                return
            fields = {}
            for source, target in (('target_speed_mps','target_speed_mps'),
                                   ('target_down_m','target_depth_m'),
                                   ('target_heading_rad','target_heading_deg')):
                value = refs.get(source)
                if type(value) in (int, float) and math.isfinite(value):
                    if source == 'target_heading_rad':
                        fields[target] = math.degrees(value) % 360
                    elif value >= 0:
                        fields[target] = value
            self.reference = (time.monotonic(), stamp, mode, fields)
        except (KeyError, TypeError, ValueError, OverflowError):
            return

    def mode(self, msg):
        if self.last_mode and self.last_mode[1] != msg.state:
            self.reference = None
        self.last_mode = (time.monotonic(), msg.state)

    def power(self, frame):
        index = (frame.switch - 0x6a) // 2
        on = frame.switch % 2 == 0
        if self.power_pending:
            raise ValueError('电源回读中')
        if not self.power_enabled:
            raise ValueError('继电器未标定')
        stamp = self.b.node.get_clock().now().nanoseconds * 1e-9
        if self.hardware:
            # MCU-B 通道 5、6 是 USB 和 Jetson，不能映射到 DVL 或推进器。
            index = {0:4, 2:0, 3:1, 4:2, 5:3}.get(index)
            if index is None:
                raise ValueError('无独立继电器')
            if not self.last_mode or time.monotonic()-self.last_mode[0] > 3 or self.last_mode[1] != 'S1':
                raise ValueError('仅待命可操作')
            channels = [0]*7
            channels[index] = 2 if on else 1
            body = dict(power_request=channels, emergency_stop_request=255,
                        release_request=0, release_request_id=0)
        else:
            body = dict(index=index, on=on, token=frame.request_id)
        self.power_pending = (frame, index, on, stamp, time.monotonic()+self.b.timeout)
        self.power_pub.publish(String(data=json.dumps(dict(stamp_sec=stamp, body=body))))

    def power_feedback(self, msg):
        try:
            data = json.loads(msg.data)
            if not self.hardware and type(data.get('emergency_stop')) is bool:
                self.b.put(stop_feedback=int(data['emergency_stop']))
            if not self.power_pending:
                return
            frame, index, on, sent, deadline = self.power_pending
            if self.hardware:
                if data['protocol_confirmed'] is not True or not sent < data['receipt_stamp_sec'] <= sent+self.b.timeout:
                    return
                states = data['body']['power_state']
            else:
                if data['power_token'] != frame.request_id:
                    return
                states = data['power_state']
            if time.monotonic() <= deadline and states[index] == int(on):
                self.power_pending = None
                self.reply(frame, 'applied', '电源回读一致')
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            return

    def telemetry(self, values, quality):
        for key in ('target_speed_mps', 'target_depth_m', 'target_heading_deg'):
            values.pop(key, None)
        # 任务和模态心跳为 1 Hz。仅上报与本次注册快照一致的航点。
        now = time.monotonic()
        if self.limit_deg and self.limit_deg > 0:
            values['attitude_limit'] = self.limit_deg
        if self.last_mode and now-self.last_mode[0] <= 3:
            state = self.last_mode[1]
            values['main_mode'] = state
            # EB90 表示当前航行模态，过渡只由 EB91 给出，避免 EB90 反复覆盖箭头。
            values['mode'] = {'S2':1, 'S4':2}.get(state, 255)
        if quality and self.b.stamped(quality):
            values['navigation_valid'] = quality.valid
            if quality.valid and self.reference:
                received, stamp, mode, fields = self.reference
                age = self.b.node.get_clock().now().nanoseconds * 1e-9 - stamp
                if (mode == values.get('main_mode') and now-received <= self.b.data_timeout
                        and -.05 <= age <= self.b.data_timeout):
                    values.update(fields)
        if not self.last_status or now-self.last_status[0] > 3:
            return
        status = self.last_status[1]
        values['phase'] = status.phase
        plan = self.plans.get(status.mission_id)
        if not plan:
            return
        route, ids, points, origin = plan
        index = status.current_index
        if status.total_waypoints != len(ids) or index > len(ids):
            return
        values.update(route=route, reached=index, total=len(ids))
        if index == len(ids):
            return
        target = points[index]
        start = points[index-1] if index else origin
        values.update(waypoint=ids[index], start_n=start[0]-origin[0], start_e=start[1]-origin[1],
                      end_n=target[0]-origin[0], end_e=target[1]-origin[1])
        pos = self.b.recent('position')
        if pos and 'depth_m' in values and values.get('navigation_valid'):
            values['distance'] = math.dist((*pos, values['depth_m']), target)
        los = self.b.recent('los')
        if (los and los.mission_id == status.mission_id and los.waypoint_index == index
                and self.b.stamped(los) and status.phase not in ('T6', 'T7')):
            values['cross_track'] = los.cross_track_error_m

    def feedback(self, msg):
        if msg.valid and self.b.stamped(msg):
            self.b.put(front_fold=msg.front_fold_deg, rear_fold=msg.rear_fold_deg,
                       motor1_rpm=msg.propeller_rpm, motor2_rpm=msg.fixed_propeller_rpm,
                       servo9_deg=msg.rudder_deg,
                       **{f'servo{i}_deg': x for i,x in enumerate(msg.foil_deg, 1)})

    def position(self, p):
        if self.origin:
            try:
                lon, lat = to_wgs(p.x, p.y, self.origin)
            except ValueError:
                return
            self.b.remember('position', (p.x, p.y))
            self.b.put(longitude_deg=lon, latitude_deg=lat)

    def route(self):
        pos = self.b.recent('position')
        quality = self.b.recent('quality')
        if not pos or not quality or not quality.valid or not self.b.stamped(quality):
            raise ValueError('需要有效融合导航和已配置的 NED 原点')
        points = self.routes.get(self.selected, {})
        starts = [k for k,p in points.items() if p['kind'] == 0]
        if len(starts) != 1:
            raise ValueError('航线需要唯一的起点')
        key = starts[0]
        seen = set()
        ordered = []
        result = []
        while key:
            if key in seen or key not in points:
                raise ValueError('航线存在环或缺失航点')
            seen.add(key)
            ordered.append(key)
            p = points[key]
            lat, lon = p['lat'], p['lon']
            if abs(lat-self.origin[0]) > 1 or abs((lon-self.origin[1]+180)%360-180) > 90:
                raise ValueError('超出局部坐标范围')
            n, e = geodetic_to_ned(lat, lon, *self.origin)
            if not math.dist(pos, (n, e)) <= self.limit:
                raise ValueError('航点超出任务范围')
            result.append(Waypoint(north_m=n, east_m=e, down_m=p['depth'],
                acceptance_radius_m=self.radius, required_mode={1:'AUV', 2:'FOIL'}[p['mode']]))
            key = p['next']
            if (p['kind'] == 3) != (key == 0):
                raise ValueError('终点必须且只能在末尾')
        if len(seen) != len(points):
            raise ValueError('存在未连接航点，请清除后重新装订')
        self.draft = (self.selected, tuple(ordered),
                      tuple((w.north_m, w.east_m, w.down_m) for w in result), pos)
        return result

    def reply(self, f, status, detail):
        self.b.emit(f, int(bool(f.combination)), f.switch or f.combination,
                    status, f.injection, detail=detail)

    def handle(self, f):
        session = f.request_id.split('/')[0]
        if session != self.session:
            self.routes.clear()
            self.selected = None
            self.session = session
        code = f.switch or f.combination
        if not code:
            return
        try:
            if 0x6a <= f.switch <= 0x79:
                return self.power(f)
            if code == 0x61:
                self.b.node.emergency_pub.publish(String(data='ground:emergency_surface_request'))
                return self.reply(f, 'received', '已转交安全事件，未确认上浮')
            if code == 0x63:
                target = self.pending[0] if self.pending else self.owned
                if not target:
                    raise ValueError('无本地面站任务')
                self.cancel.publish(String(data=target))
                if self.pending:
                    self.pending = (*self.pending[:3], True)
                return self.reply(f, 'received', '已请求受控结束')
            if code == 0x60:
                self.routes.clear()
                self.selected = None
            elif code == 0x2c:
                p = f.point
                if not p or not p['route'] or not p['id'] or p['kind'] not in (0,1,3):
                    raise ValueError('无效航线、编号或航点类型')
                if p['mode'] not in (1, 2):
                    raise ValueError('请选择航点模态')
                if p['extras']:
                    raise ValueError('不支持附加量')
                if p['mode'] == 2 and p['depth']:
                    raise ValueError('水翼深度须为零')
                if not 0 <= p['depth'] <= 25.5:
                    raise ValueError('深度超出量程')
                if not (-90 <= p['lat'] <= 90 and -180 <= p['lon'] <= 180):
                    raise ValueError('无效经纬度')
                self.routes.setdefault(p['route'], {})[p['id']] = p
                self.selected = p['route']
            elif code == 0x38:
                self.selected = None
                if f.injection[0] not in self.routes:
                    raise ValueError('未装订此航线')
                self.selected = f.injection[0]
            elif code == 0x62:
                if self.pending:
                    raise ValueError('任务正在注册')
                mission = WaypointMission(mission_id='hmi-v11-'+uuid.uuid4().hex, waypoints=self.route())
                self.plans[mission.mission_id] = self.draft
                self.pending = (mission.mission_id, f, time.monotonic()+self.b.timeout, False)
                self.b.node.registration_pub.publish(mission)
                return
            else:
                raise ValueError('未接入该功能，未执行')
        except (KeyError, TypeError, ValueError) as error:
            return self.reply(f, 'rejected', str(error))
        self.reply(f, 'applied', '已更新装订数据')

    def ack(self, msg):
        if self.pending and self.pending[0] == msg.mission_id:
            mid, frame, _, cancelled = self.pending
            self.pending = None
            if msg.accepted:
                self.owned = mid
                self.plans = {mid: self.plans[mid]}
                if cancelled:
                    self.cancel.publish(String(data=mid))
            else:
                self.plans.pop(mid, None)
            reason = msg.reason
            if not msg.accepted and 'FOIL' in reason:
                reason = '水翼不可用 FOIL'
            self.reply(frame, 'applied' if msg.accepted and not cancelled else 'rejected', reason)

    def poll(self):
        if self.power_pending and time.monotonic() > self.power_pending[-1]:
            frame = self.power_pending[0]
            self.power_pending = None
            self.reply(frame, 'timeout', '电源未确认')
        if self.pending and time.monotonic() > self.pending[2]:
            mid, frame, _, _ = self.pending
            self.pending = None
            self.cancel.publish(String(data=mid))
            self.plans.pop(mid, None)
            self.reply(frame, 'timeout', '注册结果未知，已请求撤销')
