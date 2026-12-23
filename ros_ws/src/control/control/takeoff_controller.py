"""S3 的三个控制策略。阶段切换不重置共享反算器的观测、限速和舵效记忆。"""
import math
import numpy as np


class _TakeoffPolicy:
    """各阶段共用的默认控制律。保留原恢复速度曲线，便于独立整定。"""

    @staticmethod
    def recovery_speed(speed, current):
        reserve = min(6., max(3.5, 30. * float(np.linalg.norm(current))))
        return max(speed, reserve)

    @staticmethod
    def attitude(desired, state, euler_rate, pitch, yaw_error, relative):
        # 保持原有 V15 展翼后的横滚、俯仰、偏航目标和分配权重。
        desired[1] = float(np.clip(-10.*state[3] - 7.*euler_rate[0], -.8, .8))
        desired[2] = float(np.clip(3.*(float(pitch)-state[4]) - 5.*euler_rate[1], -.8, .8))
        sideslip = math.atan2(relative[1], max(relative[0], .3))
        desired[3] = float(np.clip(-2.*yaw_error - 5.*euler_rate[2] + 4.*sideslip, -.8, .8))
        return (1.2, 24., 10., 6.)

    @classmethod
    def compute(cls, inverse, state, feedback, diag, course, dt, deployed, pitch, draining):
        speed = cls.speed_reference(diag)
        rpm, foils, rudder, allocation = inverse.compute(
            state, feedback, speed, float(diag['depth_reference']), course, dt,
            glide=deployed, pitch_reference_rad=pitch, takeoff_policy=cls)
        if deployed and draining and inverse.parameters['native_v14'].get('model_version') == 15:
            rpm = float(np.clip(rpm + 350.*(speed-state[6]), 0., inverse.parameters['prop']['rpm_max']))
        return rpm, foils, rudder, allocation


class EntryController(_TakeoffPolicy):
    """预排水和低速进场。"""

    @classmethod
    def compute(cls, inverse, state, feedback, speed, depth, course, dt):
        return inverse.compute(state, feedback, speed, depth, course, dt,
                               takeoff_policy=cls)


class DeploymentController(_TakeoffPolicy):
    """阶段 1–3 加速、展翼、配平。阶段 3 允许原生翼面反算提前接管。"""

    @staticmethod
    def speed_reference(diag):
        return float(diag['speed_reference']) + (.5 if int(diag['stage']) == 1 else 0.)


class EmergenceController(_TakeoffPolicy):
    """阶段 4–5 升力转移与交接。排水未完成时限制上升并修正俯仰。"""

    @staticmethod
    def speed_reference(diag):
        return float(diag['speed_reference'])

    @staticmethod
    def drain_targets(down, surface, pitch, ballast):
        # 调度器在阶段切换之前也会请求目标，沿用实测展翼角门限。
        fraction = sum(ballast.water_volume_m3) / sum(ballast.capacity_m3)
        pitch -= math.radians(4.) * float(np.clip(1.-fraction, 0., 1.))
        return max(down, .12), max(surface, .12), pitch


def scheduled_controller(stage):
    return EmergenceController if int(stage) >= 4 else DeploymentController
