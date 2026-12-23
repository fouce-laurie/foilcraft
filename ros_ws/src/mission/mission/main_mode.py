"""主状态机核心：只表示模态授权与转换进度，不替代底层控制。"""

from uuid import uuid4
import time


class MainMode:
    """S0 为物理断电；软件从 S1 启动。S3/S5 的完成必须由外部明确回报。"""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.controlled_exit = False
        self.state = 'S1'
        self.desired_mode = ''
        self.mission_id = ''
        self.auv_ready = False
        self.ready_at = 0.0
        self.reset_ready_since = 0.0
        self.reset_requested_at = 0.0
        self.pending_id = ''
        self.pending_to = ''
        self.pending_since = 0.0
        self.detail = '上电待命，等待任务与 AUV 准备状态'
        self.reset_requested = False

    @property
    def navigation_enabled(self):
        return self.state in ('S2', 'S4') and not self.pending_id

    def set_intent(self, mission_id, target_mode):
        if target_mode not in ('', 'AUV', 'FOIL', 'STANDBY'):
            raise ValueError('目标模态必须为 AUV、FOIL、STANDBY 或空（撤销）')
        if self.state == 'S6':
            return None
        if self.controlled_exit:
            return None  # A failed mission cannot restart an in-progress recovery.
        if self.pending_to == 'S1':
            return None  # Finish the authorized stop before accepting a new mission.
        if target_mode == 'STANDBY':
            if self.state == 'S1':
                return None
            if self.state in ('S2', 'S3', 'S4', 'S5'):
                self.mission_id = mission_id
                self.desired_mode = 'STANDBY'
                self.state = 'S2' if self.state == 'S2' else 'S5'
                self.pending_id = str(uuid4())
                self.pending_to = 'S1'
                self.pending_since = self.clock()
                self.detail = '受控减速、低速收翼并确认停转后回待命'
                return self.pending_id, self.state, 'S1', self.mission_id
        if (self.state == 'S3' and target_mode in ('', 'AUV')) or (self.state == 'S4' and target_mode == ''):
            return self.begin_exit('任务撤销，撤销起滑许可并受控退出')
        self.mission_id = mission_id
        self.desired_mode = target_mode
        return self._advance()

    def set_readiness(self, auv_ready):
        self.auv_ready = auv_ready
        self.ready_at = self.clock() if auv_ready else 0.0
        if self.reset_requested:
            if auv_ready and self.reset_ready_since == 0.0:
                self.reset_ready_since = self.ready_at
            elif not auv_ready:
                self.reset_ready_since = 0.0
        return self._advance()

    def request_reset(self):
        if self.state != 'S6':
            return False
        self.reset_requested = True
        self.reset_requested_at = self.clock()
        self.auv_ready = False
        self.ready_at = 0.0
        self.reset_ready_since = 0.0
        self.detail = '收到人工复位请求，等待导航和设备就绪确认'
        self._advance()
        return True

    def _advance(self):
        # 应急复位后，必须收到新的就绪反馈并持续一段时间，才能回到待命。
        if (self.state == 'S6' and self.reset_requested and self.auv_ready and
                self.ready_at >= self.reset_requested_at and self.reset_ready_since > 0.0 and
                self.clock() - self.reset_ready_since >= 0.5 and
                self.clock() - self.ready_at <= 3.0):
            self.state = 'S1'
            self.desired_mode = ''
            self.mission_id = ''
            self.reset_requested = False
            self.reset_requested_at = 0.0
            self.reset_ready_since = 0.0
            self.auv_ready = False
            self.ready_at = 0.0
            self.pending_id = ''
            self.pending_to = ''
            self.pending_since = 0.0
            self.detail = '人工复位完成；等待新任务'
            return None
        if (self.state == 'S1' and self.desired_mode and self.auv_ready and
                self.clock() - self.ready_at <= 3.0):
            self.state = 'S2'
            self.detail = 'AUV 准备已确认'
            return None
        if self.state == 'S2' and self.desired_mode == 'FOIL':
            # 转换先生成唯一 ID；只有控制器回报该 ID 完成后才进入 S4。
            self.state = 'S3'
            self.pending_id = str(uuid4())
            self.pending_to = 'S4'
            self.pending_since = self.clock()
            self.detail = '等待水翼转换完成报告'
            return self.pending_id, 'S3', 'S4', self.mission_id
        if self.state == 'S4' and self.desired_mode == 'AUV':
            self.state = 'S5'
            self.pending_id = str(uuid4())
            self.pending_to = 'S2'
            self.pending_since = self.clock()
            self.detail = '等待退出水翼转换完成报告'
            return self.pending_id, 'S5', 'S2', self.mission_id
        return None

    def finish(self, transition_id, succeeded, detail):
        # 迟到的旧转换结果不能改变当前状态。
        if not self.pending_id or transition_id != self.pending_id:
            return False
        if self.state not in ('S2', 'S3', 'S5'):
            return False
        if not succeeded:
            if self.state == 'S3':
                self.begin_exit('转换失败，受控退出：' + detail)
            else:
                self.emergency('受控退出失败：' + detail)
            return True
        self.state = self.pending_to
        self.pending_id = ''
        self.pending_to = ''
        self.pending_since = 0.0
        self.controlled_exit = False
        self.desired_mode = {'S2':'AUV', 'S4':'FOIL'}.get(self.state, '')
        if self.state == 'S1':
            self.mission_id = ''
            self.auv_ready = False
            self.ready_at = 0.0
        self.detail = '转换完成：' + detail
        return True

    def emergency(self, detail):
        if self.state == 'S6':
            return False
        self.state = 'S6'
        self.pending_id = ''
        self.pending_to = ''
        self.pending_since = 0.0
        self.controlled_exit = False
        self.auv_ready = False
        self.ready_at = 0.0
        self.reset_requested = False
        self.reset_requested_at = 0.0
        self.reset_ready_since = 0.0
        self.detail = '应急锁存：' + detail
        return True

    def expire(self, timeout_sec, exit_timeout_sec=None):
        if (self.state == 'S5' or self.pending_to == 'S1') and exit_timeout_sec is not None:
            timeout_sec=exit_timeout_sec
        if (self.pending_id and timeout_sec > 0 and
                self.clock() - self.pending_since > timeout_sec):
            if self.state == 'S3':
                self.begin_exit('转换超时，撤销起滑许可并受控退出')
            else:
                self.emergency('退出转换超时，安全抢占')
            return True
        return False

    def begin_exit(self, detail):
        """撤销原转换 ID，用新的 S5->S2 请求执行受控退出。"""
        self.state = 'S5'
        self.desired_mode = 'AUV'
        self.controlled_exit = True
        self.pending_id = str(uuid4())
        self.pending_to = 'S2'
        self.pending_since = self.clock()
        self.detail = detail
        return self.pending_id, 'S5', 'S2', self.mission_id
