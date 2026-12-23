"""Jetson USB 相机：读取标定参数、去畸、发布图像，并可选保存图片。"""

from datetime import datetime, timezone
from pathlib import Path

import cv2
from cv_bridge import CvBridge
import rclpy
from rcl_interfaces.msg import SetParametersResult
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image
import yaml


def load_calibration(path):
    """读取 ROS camera_calibration 导出的 YAML；拒绝缺失或虚假的内参。"""
    with Path(path).expanduser().open(encoding='utf-8') as stream:
        data = yaml.safe_load(stream)
    if not isinstance(data, dict):
        raise ValueError('标定文件不是 YAML 字典')
    width, height = int(data['image_width']), int(data['image_height'])
    matrix = data['camera_matrix']['data']
    distortion = data['distortion_coefficients']['data']
    model = data.get('distortion_model', 'plumb_bob')
    if width <= 0 or height <= 0 or len(matrix) != 9 or len(distortion) not in (4, 5, 8):
        raise ValueError('相机内参尺寸或矩阵无效')
    if model not in ('plumb_bob', 'rational_polynomial'):
        raise ValueError(f'暂不支持畸变模型 {model}')
    import numpy as np
    k = np.asarray(matrix, dtype='float64').reshape(3, 3)
    d = np.asarray(distortion, dtype='float64')
    if not np.isfinite(k).all() or not np.isfinite(d).all() or k[0, 0] <= 0 or k[1, 1] <= 0:
        raise ValueError('相机内参包含非有限值或无效焦距')
    return width, height, k, d


class CameraGateway(Node):
    """始终发布原图；有真实标定参数时另发布去畸图像。"""

    def __init__(self):
        super().__init__('camera_gateway')
        self.declare_parameter('device_index', 0)
        self.declare_parameter('calibration_file', '')
        self.declare_parameter('frame_id', 'camera_optical_frame')
        self.declare_parameter('capture_fps', 15.0)
        self.declare_parameter('record_enabled', False)
        self.declare_parameter('record_dir', 'camera_recordings')
        self.bridge = CvBridge()
        self.raw_pub = self.create_publisher(Image, 'sensors/camera/image_raw', qos_profile_sensor_data)
        self.image_pub = self.create_publisher(Image, 'sensors/camera/image_rect', qos_profile_sensor_data)
        self.info_pub = self.create_publisher(CameraInfo, 'sensors/camera/camera_info', qos_profile_sensor_data)
        self.rect_info_pub = self.create_publisher(CameraInfo, 'sensors/camera/camera_info_rect', qos_profile_sensor_data)
        self.record_enabled = self.get_parameter('record_enabled').value
        self.record_dir = Path(self.get_parameter('record_dir').value).expanduser()
        self.add_on_set_parameters_callback(self.on_parameters)
        self.camera = None
        self.calibration = None
        self.maps = None
        calibration_file = self.get_parameter('calibration_file').value
        if calibration_file:
            try:
                self.calibration = load_calibration(calibration_file)
            except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as error:
                self.get_logger().error(f'相机标定加载失败：{error}')
        else:
            self.get_logger().info('标定参数为空：仅发布原始图像，暂不发布去畸图像')
        self.camera = cv2.VideoCapture(int(self.get_parameter('device_index').value))
        if self.calibration is not None and self.camera.isOpened():
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.calibration[0])
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.calibration[1])
        if not self.camera.isOpened():
            self.get_logger().warn('USB 摄像头尚未打开；请检查 device_index 和设备连接')
        fps = float(self.get_parameter('capture_fps').value)
        if fps <= 0:
            raise ValueError('capture_fps 必须大于 0')
        self.timer = self.create_timer(1.0 / fps, self.capture)

    def on_parameters(self, parameters):
        # 运行时允许开启/关闭保存，不用重启采集节点。
        for parameter in parameters:
            if parameter.name == 'record_enabled':
                if not isinstance(parameter.value, bool):
                    return SetParametersResult(successful=False, reason='record_enabled 必须为布尔值')
            elif parameter.name == 'record_dir':
                if not isinstance(parameter.value, str) or not parameter.value:
                    return SetParametersResult(successful=False, reason='record_dir 必须为非空路径')
        for parameter in parameters:
            if parameter.name == 'record_enabled':
                self.record_enabled = parameter.value
            elif parameter.name == 'record_dir':
                self.record_dir = Path(parameter.value).expanduser()
        return SetParametersResult(successful=True)

    def capture(self):
        if not self.camera.isOpened():
            self.camera.open(int(self.get_parameter('device_index').value))
            if not self.camera.isOpened():
                return
            if self.calibration is not None:
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.calibration[0])
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.calibration[1])
        ok, frame = self.camera.read()
        if not ok:
            self.get_logger().warn('读取相机帧失败', throttle_duration_sec=5.0)
            return
        height, width = frame.shape[:2]
        stamp = self.get_clock().now().to_msg()
        frame_id = self.get_parameter('frame_id').value
        image = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        image.header.stamp = stamp
        image.header.frame_id = frame_id
        self.raw_pub.publish(image)
        info = CameraInfo()
        info.header = image.header
        info.width, info.height = width, height
        if self.calibration is None:
            # ROS CameraInfo 约定 K[0]=0 表示相机未标定。
            self.info_pub.publish(info)
            self.record(frame)
            return
        cal_width, cal_height, k, d = self.calibration
        if (width, height) != (cal_width, cal_height):
            self.get_logger().error('采集分辨率与标定分辨率不符，仅发布原图', throttle_duration_sec=5.0)
            self.info_pub.publish(info)
            self.record(frame)
            return
        if self.maps is None:
            # 保留整幅图像，不裁切边缘；去畸后内参仍为 K。
            self.maps = cv2.initUndistortRectifyMap(k, d, None, k, (width, height), cv2.CV_32FC1)
        rectified = cv2.remap(frame, self.maps[0], self.maps[1], cv2.INTER_LINEAR)
        rect_image = self.bridge.cv2_to_imgmsg(rectified, encoding='bgr8')
        rect_image.header = image.header
        info.distortion_model = 'rational_polynomial' if len(d) == 8 else 'plumb_bob'
        info.d = d.tolist()
        info.k = k.reshape(-1).tolist()
        info.r = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
        info.p = [k[0, 0], k[0, 1], k[0, 2], 0.0,
                  k[1, 0], k[1, 1], k[1, 2], 0.0,
                  k[2, 0], k[2, 1], k[2, 2], 0.0]
        self.info_pub.publish(info)
        rect_info = CameraInfo()
        rect_info.header = image.header
        rect_info.width, rect_info.height = width, height
        rect_info.distortion_model = 'plumb_bob'
        rect_info.d = [0.0] * 5
        rect_info.k = info.k
        rect_info.r = info.r
        rect_info.p = info.p
        self.image_pub.publish(rect_image)
        self.rect_info_pub.publish(rect_info)
        self.record(rectified)

    def record(self, frame):
        """按参数保存当前可用画面：有标定时为去畸图，否则为原图。"""
        if self.record_enabled:
            try:
                self.record_dir.mkdir(parents=True, exist_ok=True)
                filename = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ') + '.png'
                if not cv2.imwrite(str(self.record_dir / filename), frame):
                    raise OSError('cv2.imwrite 返回失败')
            except OSError as error:
                self.get_logger().error(f'图像保存失败：{error}', throttle_duration_sec=5.0)

    def destroy_node(self):
        if self.camera is not None:
            self.camera.release()
        return super().destroy_node()


def main():
    rclpy.init()
    node = CameraGateway()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
