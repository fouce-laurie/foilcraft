"""相机标定格式和三维双向坐标变换的离线检查。"""

import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'src'
sys.path[:0] = [str(ROOT / 'device_io'), str(ROOT / 'navigation')]
from builtin_interfaces.msg import Time
from sensor_msgs.msg import Image
from device_io.camera_gateway import CameraGateway, load_calibration
from navigation.coordinate import (
    body_to_world_point, body_to_world_vector,
    world_to_body_point, world_to_body_vector,
)


class CameraCoordinateTest(unittest.TestCase):
    def test_camera_without_calibration_publishes_only_raw(self):
        class Collector:
            def __init__(self):
                self.messages = []

            def publish(self, message):
                self.messages.append(message)

        frame = np.zeros((6, 8, 3), dtype=np.uint8)
        raw, rect, info = Collector(), Collector(), Collector()
        node = SimpleNamespace(
            camera=SimpleNamespace(isOpened=lambda: True, read=lambda: (True, frame)),
            calibration=None,
            bridge=SimpleNamespace(cv2_to_imgmsg=lambda image, encoding: Image()),
            get_clock=lambda: SimpleNamespace(now=lambda: SimpleNamespace(to_msg=lambda: Time())),
            get_parameter=lambda name: SimpleNamespace(value='camera_optical_frame'),
            raw_pub=raw, image_pub=rect, info_pub=info,
            record=lambda image: None,
        )
        CameraGateway.capture(node)
        self.assertEqual((len(raw.messages), len(rect.messages), len(info.messages)), (1, 0, 1))
        self.assertEqual(info.messages[0].k[0], 0.0)

    def test_camera_with_calibration_publishes_rectified_pair(self):
        class Collector:
            def __init__(self):
                self.messages = []

            def publish(self, message):
                self.messages.append(message)

        frame = np.zeros((6, 8, 3), dtype=np.uint8)
        k = np.array([[8.0, 0.0, 4.0], [0.0, 8.0, 3.0], [0.0, 0.0, 1.0]])
        raw, rect, info, rect_info = (Collector() for _ in range(4))
        node = SimpleNamespace(
            camera=SimpleNamespace(isOpened=lambda: True, read=lambda: (True, frame)),
            calibration=(8, 6, k, np.zeros(5)), maps=None,
            bridge=SimpleNamespace(cv2_to_imgmsg=lambda image, encoding: Image()),
            get_clock=lambda: SimpleNamespace(now=lambda: SimpleNamespace(to_msg=lambda: Time())),
            get_parameter=lambda name: SimpleNamespace(value='camera_optical_frame'),
            raw_pub=raw, image_pub=rect, info_pub=info, rect_info_pub=rect_info,
            record=lambda image: None,
        )
        CameraGateway.capture(node)
        self.assertEqual(tuple(len(p.messages) for p in (raw, rect, info, rect_info)),
                         (1, 1, 1, 1))
        self.assertEqual(rect_info.messages[0].k[0], 8.0)
        self.assertTrue(all(value == 0.0 for value in rect_info.messages[0].d))

    def test_ned_yaw_and_translation(self):
        yaw90 = (0.0, 0.0, math.sin(math.pi / 4), math.cos(math.pi / 4))
        origin = (10.0, 20.0, 3.0)
        self.assertTrue(np.allclose(body_to_world_point((1, 0, 0), origin, yaw90),
                                    (10, 21, 3)))
        self.assertTrue(np.allclose(world_to_body_point((10, 21, 3), origin, yaw90),
                                    (1, 0, 0)))
        self.assertTrue(np.allclose(body_to_world_vector((1, 0, 0), yaw90), (0, 1, 0)))

    def test_3d_roundtrip(self):
        axis = np.array([1.0, -2.0, 3.0])
        axis /= np.linalg.norm(axis)
        q = tuple(axis * math.sin(0.7)) + (math.cos(0.7),)
        point = (4.2, -1.1, 7.5)
        origin = (-3.0, 2.0, 0.5)
        self.assertTrue(np.allclose(world_to_body_point(body_to_world_point(point, origin, q),
                                                       origin, q), point))
        self.assertTrue(np.allclose(world_to_body_vector(body_to_world_vector(point, q), q),
                                    point))
        with self.assertRaises(ValueError):
            body_to_world_point(point, origin, (0, 0, 0, 0))

    def test_calibration_load_and_rectify(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / 'camera.yaml'
            file.write_text('''image_width: 8
image_height: 6
camera_matrix: {rows: 3, cols: 3, data: [8, 0, 4, 0, 8, 3, 0, 0, 1]}
distortion_model: plumb_bob
distortion_coefficients: {rows: 1, cols: 5, data: [0, 0, 0, 0, 0]}
''')
            width, height, k, d = load_calibration(file)
            image = np.arange(width * height * 3, dtype=np.uint8).reshape(height, width, 3)
            maps = cv2.initUndistortRectifyMap(k, d, None, k, (width, height), cv2.CV_32FC1)
            result = cv2.remap(image, *maps, interpolation=cv2.INTER_LINEAR)
            self.assertTrue(np.array_equal(result, image))
            file.write_text(file.read_text().replace('8, 0, 4', '0, 0, 4'))
            with self.assertRaises(ValueError):
                load_calibration(file)


if __name__ == '__main__':
    unittest.main()
