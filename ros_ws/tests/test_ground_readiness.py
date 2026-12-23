"""Operator readiness is revoked across standby and emergency boundaries."""
from threading import RLock
from types import SimpleNamespace

import pytest
from ground_station_web.server import GroundStation
from mission.main_mode import MainMode


class Publisher:
    def __init__(self):
        self.messages = []

    def publish(self, message):
        self.messages.append(message)


def station():
    node = object.__new__(GroundStation)
    node.lock = RLock()
    node.operator_ready = False
    node.reset_pending = False
    node.last_mode_state = None
    node.snapshot = {}
    node.readiness_pub = Publisher()
    return node


def mode(node, state):
    node.on_mode(SimpleNamespace(state=state, desired_mode='', transition_id='',
                                 controlled_exit=False, navigation_enabled=False, detail=''))


def test_operator_confirmation_drives_s1_only_with_mission_and_is_revoked():
    node = station()
    mode(node, 'S1')
    node.publish_readiness()
    machine = MainMode()
    machine.set_readiness(node.readiness_pub.messages[-1].auv_ready)
    machine.set_intent('mission', 'AUV')
    assert machine.state == 'S1'
    node.set_operator_readiness(True)
    machine.set_readiness(node.readiness_pub.messages[-1].auv_ready)
    assert machine.state == 'S2'
    mode(node, 'S2')
    mode(node, 'S1')
    node.publish_readiness()
    assert not node.readiness_pub.messages[-1].auv_ready


def test_emergency_requires_reset_before_new_confirmation():
    node = station()
    mode(node, 'S1')
    node.set_operator_readiness(True)
    mode(node, 'S6')
    assert not node.operator_ready
    with pytest.raises(ValueError):
        node.set_operator_readiness(True)
    node.reset_pending = True
    node.set_operator_readiness(True)
    assert node.readiness_pub.messages[-1].auv_ready
    node.on_safety_event(SimpleNamespace(data='fault'))
    assert not node.operator_ready and not node.reset_pending
    mode(node, 'S1')
    assert not node.operator_ready


def test_invalid_or_out_of_mode_confirmation_is_rejected():
    node = station()
    with pytest.raises(ValueError):
        node.set_operator_readiness(True)
    mode(node, 'S1')
    with pytest.raises(ValueError):
        node.set_operator_readiness('true')
    mode(node, 'S2')
    with pytest.raises(ValueError):
        node.set_operator_readiness(True)
