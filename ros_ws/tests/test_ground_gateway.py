"""地面业务层测试：参数事务、指令分发、DDS响应及既有ROS任务注册桥。"""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/device_io'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src/onboard_system'))
from onboard_system.ground_link_gateway import GroundLinkGateway


class Publisher:
    def __init__(self):
        self.messages = []
    def publish(self, message):
        self.messages.append(message)


class RegistrationBridgeTest(unittest.TestCase):
    def test_registration_and_ack_forwarded(self):
        node = SimpleNamespace(registration_pub=Publisher(), ground_ack_pub=Publisher(),
                               ground_business=SimpleNamespace(hmi=None))
        request, ack = object(), object()
        GroundLinkGateway.on_ground_task(node, request)
        GroundLinkGateway.on_registration_ack(node, ack)
        self.assertIs(node.registration_pub.messages[0], request)
        self.assertIs(node.ground_ack_pub.messages[0], ack)

# 业务事务测试在onboard_system侧；IO测试不依赖或调用这些业务对象。
from concurrent.futures import Future
import copy
import math
import struct
import time
import yaml
from rcl_interfaces.msg import ParameterType, ParameterValue
from onboard_system.ground_link_gateway import GroundBusiness

BUSINESS_CONFIG = yaml.safe_load((Path(__file__).resolve().parents[1] / 'src/device_io/config/io.yaml').read_text())['ground_business']


class BusinessNode:
    def __init__(self):
        self.publishers = {}
        for name in ('report_pub', 'decoded_pub', 'emergency_pub', 'link_status_pub', 'link_detail_pub'):
            setattr(self, name, Publisher())
    def create_publisher(self, kind, topic, depth):
        self.publishers[topic] = Publisher()
        return self.publishers[topic]
    def create_subscription(self, *args):
        return args
    def create_client(self, *args):
        return SimpleNamespace(service_is_ready=lambda: False)
    def create_timer(self, *args):
        return args
    def get_clock(self):
        return SimpleNamespace(now=lambda: SimpleNamespace(nanoseconds=10000000000))


class ParameterClient:
    def __init__(self):
        self.sets, self.gets = [], []
    def services_are_ready(self):
        return True
    def set_parameters_atomically(self, values):
        future = Future()
        self.sets.append((values, future))
        return future
    def get_parameters(self, names):
        future = Future()
        self.gets.append((names, future))
        return future


def business_request(cycle=1, operation=0, values=(1.2, 12.), code=0x22, switch=0, stamp=10.):
    injection = bytearray(31)
    injection[0], injection[1], injection[29] = 1, 1, operation
    struct.pack_into('<dd', injection, 6, *values)
    return String(data=json.dumps(dict(request_id=f'test/0/{cycle}', receipt_stamp_sec=stamp,
        mode=0, cycle=cycle, joystick=[0]*4, switch_code=switch, combination_code=code,
        injection_hex=injection.hex(), parameter_page=dict(
            function=1, page=1, operation=operation, values=list(values)))))


from std_msgs.msg import String


class BusinessTest(unittest.TestCase):
    def setUp(self):
        config = copy.deepcopy(BUSINESS_CONFIG)
        config['parameter_write_enabled'] = True
        self.node = BusinessNode()
        self.business = GroundBusiness(self.node, config)
        self.client = ParameterClient()
        self.business.clients['/path_planner'] = self.client

    def last_status(self):
        return json.loads(self.node.report_pub.messages[-1].data)['status']

    def readback(self, values):
        return SimpleNamespace(values=[ParameterValue(type=ParameterType.PARAMETER_DOUBLE, double_value=float(v)) for v in values])

    def test_missing_io_status_does_not_report_online(self):
        self.business.publish_link_status()
        status = json.loads(self.node.link_detail_pub.messages[-1].data)
        self.assertFalse(status['configured'])
        self.assertFalse(status['online'])

    def test_atomic_write_requires_owner_confirmation_and_readback(self):
        b, c = self.business, self.client
        b.on_request(business_request())
        self.assertEqual(self.last_status(), 'pending')
        self.assertEqual(len(c.sets), 1)
        c.sets[0][1].set_result(SimpleNamespace(result=SimpleNamespace(successful=True)))
        self.assertEqual(self.last_status(), 'pending')
        c.gets[0][1].set_result(self.readback([1.2, 12.]))
        self.assertEqual(self.last_status(), 'applied')
        report = json.loads(b.response_pub.messages[-1].data)
        self.assertEqual(report['parameter_values'], [1.2, 12.])
        b.on_request(business_request())
        self.assertEqual(len(c.sets), 1)
        self.assertEqual(self.last_status(), 'applied')
        self.assertEqual(b.counts['duplicate'], 1)

    def test_query_does_not_write_and_carries_actual_values(self):
        self.business.on_request(business_request(operation=1, values=(math.nan, math.nan)))
        self.assertFalse(self.client.sets)
        self.client.gets[0][1].set_result(self.readback([2., 13.]))
        report = json.loads(self.business.response_pub.messages[-1].data)
        self.assertEqual(report['status'], 'queried')
        self.assertEqual(report['parameter_values'], [2., 13.])

    def test_business_rejects_range_and_expired_requests(self):
        self.business.on_request(business_request(values=(0., 12.)))
        self.assertEqual(self.last_status(), 'rejected')
        self.business.on_request(business_request(cycle=2, stamp=1.))
        self.assertEqual(self.last_status(), 'rejected')
        self.assertFalse(self.client.sets)

    def test_owner_rejection_never_reported_successful(self):
        self.business.on_request(business_request())
        self.client.sets[0][1].set_result(SimpleNamespace(result=SimpleNamespace(successful=False, reason='owner rejected')))
        self.assertEqual(self.last_status(), 'rejected')
        self.assertFalse(self.client.gets)

    def test_timeout_locks_writes_and_ignores_late_completion(self):
        self.business.on_request(business_request())
        self.business.pending['deadline'] = 0
        self.business.poll()
        self.assertEqual(self.last_status(), 'timeout')
        self.assertTrue(self.business.write_uncertain)
        self.client.sets[0][1].set_result(SimpleNamespace(result=SimpleNamespace(successful=True)))
        self.assertFalse(self.client.gets)
        self.business.on_request(business_request(cycle=2))
        self.assertEqual(self.last_status(), 'rejected')
        self.assertEqual(len(self.client.sets), 1)

    def test_command_dispatch_and_state_synthesis_stay_in_business(self):
        self.business.on_request(business_request(code=0x23))
        self.assertEqual(self.last_status(), 'ambiguous')
        self.business.on_request(business_request(cycle=2, code=0, switch=0x69))
        self.assertEqual(len(self.node.emergency_pub.messages), 1)
        self.assertEqual(self.last_status(), 'received')
        self.assertEqual(self.business.values()['communication_bits'], 255)
        self.business.poll()
        data = json.loads(self.business.telemetry_pub.messages[-1].data)
        self.assertEqual(data['values']['communication_bits'], 255)


if __name__ == '__main__':
    unittest.main()
