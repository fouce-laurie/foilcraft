"""T0--T7 multimodal waypoint mission state machine."""

import copy
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String, Bool
from vehicle_interfaces.msg import (MissionRegistrationAck, MissionStatus, ModeIntent, ModeState,
                                    NavigationStatus, Waypoint, WaypointMission, WaypointTarget)

from .waypoint_task import WaypointTask


class MissionManager(Node):
    """Own the mission index and drive the main mode manager through T0--T7."""

    def __init__(self):
        super().__init__('mission_manager')
        self.declare_parameter('max_pose_age_sec', 2.0)
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.foil_available = False
        self.create_subscription(Bool, 'control/foil_available',
                                 lambda msg: setattr(self, 'foil_available', msg.data), latched)
        self.intent_pub = self.create_publisher(ModeIntent, 'mission/mode_intent', latched)
        self.target_pub = self.create_publisher(WaypointTarget, 'task/waypoint_target', 10)
        self.status_pub = self.create_publisher(MissionStatus, 'mission/status', latched)
        self.registration_ack_pub = self.create_publisher(
            MissionRegistrationAck, 'mission/registration_ack', 10)
        self.create_subscription(WaypointMission, 'mission/register', self.on_register, 10)
        self.create_subscription(String, 'mission/cancel', self.on_cancel, 10)
        self.create_subscription(ModeState, 'mode/current', self.on_mode, latched)
        self.create_subscription(PoseStamped, 'navigation/pose_world', self.on_pose, 10)
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_quality, 10)
        self.task = None
        self.mode = None
        self.last_mode_update = 0.0
        self.quality = None
        self.phase = 'T0'
        self.detail = '等待航点任务'
        self.finish_reason = ''
        self.standby_requested = False
        self.latest_pose = None
        self.hold_pose = None
        self.timer = self.create_timer(1.0, self.tick)
        self.publish_status()

    def on_register(self, message):
        # 旧任务的受控退出未完成时，不接受新任务覆盖其状态。
        if self.phase == 'T6' and self.mode is not None and (
                self.mode.state not in ('S1','S2') or bool(getattr(self.mode,'transition_id',''))):
            self.publish_registration_ack(message.mission_id, False, '受控退出尚未完成，等待目标模态确认')
            return
        if self.phase not in ('T0', 'T6'):
            self.publish_registration_ack(message.mission_id, False, '当前有活动任务或应急锁存')
            return
        try:
            task = WaypointTask(message.mission_id, message.waypoints)
        except ValueError as error:
            self.publish_registration_ack(message.mission_id, False, str(error))
            return
        if any(w.required_mode == 'FOIL' for w in task.waypoints) and not self.foil_available:
            self.publish_registration_ack(message.mission_id, False,
                '当前控制配置未启用 FOIL，或控制器能力尚未确认；请使用 AUV 航点')
            return
        self.task = task
        if self.latest_pose is not None and self.latest_pose.header.frame_id=='map_ned':
            p=self.latest_pose.pose.position
            task.route_start=(p.x,p.y,p.z)
        self.phase = 'T1'
        self.finish_reason = ''
        self.standby_requested = False
        self.hold_pose = None
        self.detail = '任务已装载，先确认 AUV 入口条件'
        self.publish_registration_ack(task.mission_id, True, '任务已注册')
        self.tick()

    def publish_registration_ack(self, mission_id, accepted, reason):
        ack = MissionRegistrationAck()
        ack.mission_id = mission_id
        ack.accepted = accepted
        ack.reason = reason
        self.registration_ack_pub.publish(ack)

    def on_cancel(self, message):
        if self.task is None or message.data != self.task.mission_id or self.phase in ('T0', 'T7'):
            return
        self.standby_requested = True
        self.finish_reason = '任务已取消'
        self.phase = 'T6'
        self.detail = '收到取消请求；先按当前模态完成必要的安全过渡'
        if self.mode is not None and self.mode.state in ('S1', 'S2'):
            self._finish()
            self.tick()
            return
        self.tick()

    def active_mode(self):
        # 状态心跳过期或导航未获授权时，不允许推进航点。
        if (self.mode is None or not self.mode.navigation_enabled or
                self.get_clock().now().nanoseconds*1e-9 - self.last_mode_update > 3.0):
            return ''
        return {'S2': 'AUV', 'S4': 'FOIL'}.get(self.mode.state, '')

    def on_mode(self, message):
        self.mode = message
        self.last_mode_update = self.get_clock().now().nanoseconds*1e-9
        if self.task is not None:
            if self.phase == 'T7' and message.state == 'S1':
                # MainMode only leaves S6 after an explicit reset and fresh readiness.
                self.task = None
                self.phase = 'T0'
                self.finish_reason = ''
                self.detail = '应急已人工复位，等待新任务'
            elif self.phase != 'T7' and message.state == 'S6':
                self.phase = 'T7'
                self.detail = '应急状态抢占任务；旧任务不会自动恢复'
                self.clear_intent()
            elif self.phase != 'T7' and message.state in ('S3', 'S5') and (
                    message.controlled_exit or
                    '转换失败' in message.detail or '转换超时' in message.detail):
                self.phase = 'T7'
                self.detail = '模态转换未能确认，任务转入应急保持：' + message.detail
                self.clear_intent()
            elif self.phase == 'T1' and message.state == 'S2':
                self._select_tracking_or_transition()
            elif self.phase == 'T3' and message.state == 'S4' and message.navigation_enabled:
                self.phase = 'T4'
                self.detail = '水翼转换完成，开始跟踪当前航点'
            elif self.phase == 'T5' and message.state == 'S2' and message.navigation_enabled:
                self.phase = 'T2'
                self.detail = 'AUV 条件恢复，继续跟踪当前航点'
            elif self.phase == 'T6' and message.state in ('S1', 'S2'):
                self._finish()
            if self.phase=='T7' and message.state=='S2' and self.hold_pose is None:
                self.hold_pose=copy.deepcopy(self.latest_pose)
        self.tick()

    def _select_tracking_or_transition(self):
        target_mode = self.task.current.required_mode
        if target_mode == 'AUV':
            self.phase = 'T2'
            self.detail = 'AUV 航点跟踪'
        else:
            self.phase = 'T3'
            self.detail = '按状态机执行转水翼流程'

    def on_quality(self, message):
        self.quality = message

    def on_pose(self, message):
        self.latest_pose = message
        # 记录任务实际起点，作为第一段航线的起点，包括转换期间经过航点的情况。
        if (self.task is not None and self.task.route_start is None and
                message.header.frame_id=='map_ned' and self.quality is not None and self.quality.valid):
            p=message.pose.position
            self.task.route_start=(p.x,p.y,p.z)
        if self.task is None or self.phase not in ('T2', 'T4'):
            return
        if message.header.frame_id != 'map_ned' or self.quality is None or not self.quality.valid:
            return
        stamp = message.header.stamp.sec + message.header.stamp.nanosec * 1e-9
        quality_stamp = self.quality.header.stamp.sec + self.quality.header.stamp.nanosec * 1e-9
        now = self.get_clock().now().nanoseconds * 1e-9
        max_age = float(self.get_parameter('max_pose_age_sec').value)
        # 位置和导航质量都必须新鲜有效，才用来判断是否到达航点。
        if (stamp <= 0 or quality_stamp <= 0 or not 0 <= now-stamp <= max_age or
                not 0 <= now-quality_stamp <= max_age):
            return
        p = message.pose.position
        if not self.task.reached((p.x, p.y, p.z), self.active_mode()):
            return
        if self.task.complete:
            self.standby_requested = self.phase == 'T4'
            self.finish_reason = '全部航点到达'
            self.phase = 'T6'
            self.hold_pose = copy.deepcopy(message)
            self.detail = '航点完成，收翼停转后待命' if self.standby_requested else '航点完成，保持水下航行'
            self.tick()
            return
        next_mode = self.task.current.required_mode
        if self.phase == 'T2' and next_mode == 'FOIL':
            self.phase = 'T3'
            self.detail = '下一航点要求水翼，开始转换并保留当前航点'
        elif self.phase == 'T4' and next_mode == 'AUV':
            self.phase = 'T5'
            self.detail = '下一航点要求 AUV，开始减速入水并保留当前航点'
        else:
            self.detail = f'到达航点，继续同模态跟踪 {self.task.index + 1}/{len(self.task.waypoints)}'
        self.tick()

    def desired_mode(self):
        if self.task is None:
            return ''
        if self.phase == 'T1':
            return 'AUV'
        if self.phase == 'T2':
            return 'AUV'
        if self.phase in ('T3', 'T4'):
            return 'FOIL'
        if self.phase == 'T6' and self.standby_requested:
            return 'STANDBY'
        if self.phase in ('T5', 'T6'):
            return 'AUV'
        return ''

    def clear_intent(self):
        intent = ModeIntent()
        intent.mission_id = self.task.mission_id if self.task else ''
        intent.target_mode = ''
        self.intent_pub.publish(intent)

    def _finish(self):
        self.phase = 'T6'
        if not self.finish_reason:
            self.finish_reason = '任务结束'
        if getattr(self, 'standby_requested', False):
            ready = self.mode is not None and self.mode.state == 'S1'
            self.detail = self.finish_reason + ('；已回到 S1 待命，等待新任务' if ready
                                              else '；等待受控减速、收翼并确认停转')
        else:
            self.detail = self.finish_reason + '；已完成必要的 AUV 安全收尾，等待新任务'
        if self.hold_pose is None and self.latest_pose is not None:
            self.hold_pose = copy.deepcopy(self.latest_pose)

    def tick(self):
        if self.task is None:
            self.publish_status()
            return
        recovered_failure=(self.phase=='T7' and self.mode is not None and self.mode.state=='S2')
        if self.phase == 'T6' or recovered_failure:
            standby = getattr(self, 'standby_requested', False) and not recovered_failure
            if recovered_failure:
                self.detail='旧任务保持失败锁存；受控退出已确认AUV，维持安全定深盘旋，等待人工处置'
            elif self.mode is not None and (self.mode.state == 'S1' or
                                            (self.mode.state == 'S2' and not standby)):
                self._finish()
            else:
                self.detail = self.finish_reason + ('；等待减速收翼并确认 S1 待命' if standby
                                                    else '；等待受控退出水翼并确认 AUV 模态')
            intent = ModeIntent()
            intent.mission_id = self.task.mission_id
            intent.target_mode = 'STANDBY' if standby else 'AUV'
            self.intent_pub.publish(intent)
            if (not standby and self.mode is not None and self.mode.state == 'S2' and
                    self.mode.navigation_enabled and self.hold_pose is not None):
                # 任务结束后继续保持最终位置和深度，直到收到新任务。
                hold = Waypoint()
                hold.north_m = self.hold_pose.pose.position.x
                hold.east_m = self.hold_pose.pose.position.y
                hold.down_m = self.hold_pose.pose.position.z
                hold.acceptance_radius_m = 2.5
                hold.required_mode = 'AUV'
                hold.hold_position = True
                target = WaypointTarget()
                target.mission_id = self.task.mission_id
                target.index = max(len(self.task.waypoints) - 1, 0)
                target.waypoint = hold
                self.target_pub.publish(target)
            self.publish_status()
            return
        target_mode = self.desired_mode()
        intent = ModeIntent()
        intent.mission_id = self.task.mission_id
        intent.target_mode = target_mode
        self.intent_pub.publish(intent)
        active = self.active_mode()
        tracking_authorized = (
            (self.phase == 'T2' and active == 'AUV') or
            (self.phase == 'T4' and active == 'FOIL') or
            # During T3, publish the next FOIL waypoint as a course cue.  The
            # controller uses it to align the takeoff heading; it does not
            # authorize waypoint completion or ordinary navigation in S3.
            (self.phase == 'T3' and self.mode is not None and
             self.mode.state == 'S3' and target_mode == 'FOIL'))
        if tracking_authorized:
            target = WaypointTarget()
            target.mission_id = self.task.mission_id
            target.index = self.task.index
            target.waypoint = self.task.current
            if self.task.index + 1 < len(self.task.waypoints):
                following = self.task.waypoints[self.task.index + 1]
                if following.required_mode == self.task.current.required_mode:
                    target.has_next_waypoint = True
                    target.next_waypoint = following
            self.target_pub.publish(target)
        self.publish_status()

    def publish_status(self):
        message = MissionStatus()
        message.mission_id = self.task.mission_id if self.task else ''
        message.phase = self.phase
        message.current_index = self.task.index if self.task else 0
        message.total_waypoints = len(self.task.waypoints) if self.task else 0
        message.detail = self.detail
        self.status_pub.publish(message)


def main():
    rclpy.init()
    node = MissionManager()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
