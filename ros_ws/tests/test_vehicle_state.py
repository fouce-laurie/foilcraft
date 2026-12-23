import json
from pathlib import Path
import sys
from types import SimpleNamespace

from builtin_interfaces.msg import Time
from nav_msgs.msg import Odometry
from sensor_msgs.msg import BatteryState, JointState
from std_msgs.msg import String
from vehicle_interfaces.msg import ActuatorFeedback, NavigationStatus

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src' / 'navigation'))
from navigation.vehicle_state import VehicleState


class Harness:
    fresh = VehicleState.fresh
    remember = VehicleState.remember
    publish_snapshot = VehicleState.publish_snapshot

    def __init__(self):
        self.samples = {}
        self.timeout = 1.0
        self.publisher = SimpleNamespace(publish=lambda message: setattr(self, 'output', message))
        self.clock = SimpleNamespace(now=lambda: SimpleNamespace(
            nanoseconds=10_000_000_000, to_msg=lambda: Time(sec=10)))

    def get_clock(self):
        return self.clock


def test_snapshot_freshness_and_missing_sources():
    node = Harness()
    node.publish_snapshot()
    assert not node.output.navigation_valid and not node.output.actuator_valid
    nav = Odometry()
    nav.header.stamp = Time(sec=10)
    nav.header.frame_id = 'map_ned'
    nav.child_frame_id = 'base_link'
    quality = NavigationStatus()
    quality.header = nav.header
    quality.valid = True
    actuator = ActuatorFeedback()
    actuator.header.stamp = Time(sec=9)
    actuator.header.frame_id = 'base_link'
    actuator.valid = True
    for key, msg in [('navigation', nav), ('navigation_quality', quality), ('actuator', actuator)]:
        node.remember(key, msg)
    node.publish_snapshot()
    assert node.output.navigation_valid and node.output.actuator_valid
    actuator.header.stamp = Time(sec=8)
    node.publish_snapshot()
    assert not node.output.actuator_valid and node.output.navigation_valid
    quality.valid = False
    node.publish_snapshot()
    assert not node.output.navigation_valid


def test_device_validity_and_json_confirmation():
    node = Harness()
    joint = JointState()
    joint.header.stamp = Time(sec=10)
    joint.header.frame_id = 'base_link'
    joint.name = ['front']
    joint.position = [0.1]
    battery = BatteryState()
    battery.header.stamp = Time(sec=10)
    battery.present = True
    battery.voltage, battery.current, battery.percentage, battery.temperature = 12., 1., .8, 20.
    node.remember('mechanism', joint)
    node.remember('battery', battery)
    node.remember('power', String(data=json.dumps({'receipt_stamp_sec': 10, 'protocol_confirmed': True, 'body': {}})))
    node.remember('safety_io', String(data='bad json'))
    node.publish_snapshot()
    assert node.output.mechanism_valid and node.output.battery_valid and node.output.power_valid
    assert not node.output.safety_io_valid
    battery.percentage = float('nan')
    node.remember('power', String(data=json.dumps({'receipt_stamp_sec': 10, 'protocol_confirmed': False, 'body': {}})))
    node.publish_snapshot()
    assert not node.output.battery_valid and not node.output.power_valid
