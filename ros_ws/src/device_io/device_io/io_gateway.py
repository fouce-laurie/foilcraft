"""IO宿主：装配设备连接、轮询收发并关闭资源；业务通过DDS交接。"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import rclpy
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
import yaml

from .direct_sensor import DirectSensor
from .esc import EscLink
from .ground_link import GroundIO
from .mcu_gateway import McuGateway


class IoGateway(Node):
    def __init__(self):
        super().__init__('io_gateway')
        default = str(Path(get_package_share_directory('device_io')) / 'config/io.yaml')
        self.declare_parameter('io_config_file', default, ParameterDescriptor(read_only=True))
        self.declare_parameter('hardware_io_enabled', True, ParameterDescriptor(read_only=True))
        config = yaml.safe_load(Path(self.get_parameter('io_config_file').value).read_text(encoding='utf8'))
        self.components = []
        if self.get_parameter('hardware_io_enabled').value:
            for board in ('a', 'b'):
                self.components.append(McuGateway(self, board, config['mcu_' + board + '_gateway']))
            for setting in config.get('esc_links', []):
                if setting.get('enabled', False):
                    self.components.append(EscLink(self, setting))
            for setting in config.get('direct_sensors', []):
                if setting.get('enabled', False):
                    self.components.append(DirectSensor(self, setting))
        if config.get('hmi_v11', {}).get('enabled', False):
            from .hmi_v11 import HmiIO
            if config.get('ground_link', {}).get('enabled', False):
                raise ValueError('select exactly one ground protocol')
            self.components.append(HmiIO(self, config['hmi_v11']))
        if config.get('ground_link', {}).get('enabled', False):
            self.components.append(GroundIO(self, config['ground_link']))
        self.timer = self.create_timer(0.005, self.poll)

    def poll(self):
        for component in self.components:
            component.poll()

    def destroy_node(self):
        self.destroy_timer(self.timer)
        for component in reversed(self.components):
            component.close()
        return super().destroy_node()


def main():
    rclpy.init()
    node = IoGateway()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # launch may forward SIGINT again while resources are being closed.
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
