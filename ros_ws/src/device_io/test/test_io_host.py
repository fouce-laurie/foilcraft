"""实际ROS图中的归属：设备由IO节点承载，地面业务只通过DDS交互。"""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'device_io'), str(ROOT / 'onboard_system')]
from device_io.io_gateway import IoGateway
from onboard_system.ground_link_gateway import GroundLinkGateway

CONFIG = str(ROOT / 'device_io/config/io.yaml')


class IoHostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def create_node(self, cls, hardware=True):
        original = Node.__init__
        parameters = [Parameter('io_config_file', value=CONFIG)]
        if cls is IoGateway:
            parameters.append(Parameter('hardware_io_enabled', value=hardware))

        def initialize(node, name):
            original(node, name, parameter_overrides=parameters)

        with patch.object(Node, '__init__', initialize):
            node = cls()
        self.addCleanup(node.destroy_node)
        return node

    def test_device_topics_belong_to_io_and_business_has_no_hardware_switch(self):
        io = self.create_node(IoGateway)
        business = self.create_node(GroundLinkGateway)
        io_topics = dict(io.get_publisher_names_and_types_by_node('io_gateway', '/'))
        business_topics = dict(business.get_publisher_names_and_types_by_node('ground_link_gateway', '/'))
        self.assertIn('/io/mcu_a/telemetry', io_topics)
        self.assertIn('/io/mcu_b/telemetry', io_topics)
        self.assertNotIn('/io/mcu_a/telemetry', business_topics)
        self.assertNotIn('/io/mcu_b/telemetry', business_topics)
        self.assertIn('/io/ground/response', business_topics)
        self.assertFalse(business.has_parameter('hardware_io_enabled'))

    def test_external_backend_does_not_create_mcu_publishers(self):
        io = self.create_node(IoGateway, hardware=False)
        self.assertEqual(io.components, [])
        topics = dict(io.get_publisher_names_and_types_by_node('io_gateway', '/'))
        self.assertNotIn('/io/mcu_a/telemetry', topics)
        self.assertNotIn('/io/mcu_b/telemetry', topics)
