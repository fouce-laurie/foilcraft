"""Run in ROS Humble with the supplied workstation checkout and PySide6."""
from pathlib import Path
import sys
import time
from unittest.mock import Mock, patch

import pytest
import yaml
import rclpy
from rclpy.executors import SingleThreadedExecutor
from nav_msgs.msg import Odometry
from vehicle_interfaces.msg import NavigationStatus, ActuatorFeedback

SRC = Path(__file__).resolve().parents[2]
HMI = SRC.parents[1] / 'auv_hmi - 副本 (2)'
if not HMI.is_dir():
    pytest.skip('requires ground station checkout', allow_module_level=True)
pytest.importorskip('PySide6')
sys.path[:0] = [str(HMI)] + [str(SRC/x) for x in ('onboard_system','device_io','mission','navigation')]
from device_io.hmi_v11 import controls, navigation, packet, guidance
from device_io.io_gateway import IoGateway
from onboard_system.ground_link_gateway import GroundLinkGateway
from mission.mission_manager import MissionManager
from hmi.protocol.frame_encoder import encode_command, BENCH_AXES, EMPTY_PARAMS
from hmi.protocol.frame_decoder import decode_telemetry
from hmi.protocol.parameters import Profile
from hmi.application.mission_plan import Waypoint
from hmi.application.console_state import ConsoleState
from hmi.application.wire_device import WireDevice
from PySide6.QtCore import QCoreApplication


def test_wire():
    raw = encode_command(2, BENCH_AXES, 0x61)
    bad = bytearray(raw)
    bad[7] = 0x62
    buf = bytearray()
    assert not list(controls(buf, b'junk'+bad+raw[:13]))
    assert list(controls(buf, raw[13:]+raw)) == [raw, raw]
    f = decode_telemetry(packet(0x90, 255, navigation(dict(heading_deg=330, motor1_rpm=-2150))))
    profile = Profile.load(HMI/'foilcraft-v11.json')
    assert profile.telemetry_value('heading', f.fields['heading']) == 330
    assert profile.telemetry_value('rpm_front', f.fields['rpm_front']) == -2150
    assert f.fields['longitude'] is None


def test_status_frames():
    app = QCoreApplication.instance() or QCoreApplication([])
    state = ConsoleState()
    device = state.wire_device = WireDevice(state, profile=Profile.load(HMI/'foilcraft-v11.json'), source='模拟')
    device.attach('test', len)
    values = dict(latitude_deg=0., longitude_deg=0., front_fold=45., rear_fold=39.,
                  attitude_limit=25., angular_z=-.12, navigation_valid=True,
                  main_mode='S3', phase='T3', route=1, reached=1, total=3, waypoint=7,
                  distance=153.2, cross_track=-.75, start_n=110., end_n=330.)
    device.feed(packet(0x90, 0, navigation(values)))
    state.mission.start((0.,0.), '模拟')
    device.feed(packet(0x91, 1, guidance(values)))
    assert state.overview['mission_progress'] == (1,1,3,7,3)
    assert '153.2 m' in state.overview['mission_summary']
    assert state.overview['mode'] == dict(current='水下', target='水翼')
    assert state.mission.guidance.current['cross_track'] == -.75
    assert state.mission.guidance.current['waypoint_distance'] == 153.2
    assert state.overview['angular_z'] == -.12
    assert state.overview['pitch_limit'] == 25
    assert state.parts['aft_deployment'][0] == 39
    assert state.overview['energy'] == '未提供'
    assert 'volume_forward' not in state.overview
    device.feed(packet(0x91, 2, guidance({})))
    assert state.mission.guidance.stale
    assert '等待任务状态' in state.overview['mission_summary']
    device.detach()


def test_task(tmp_path):
    app = QCoreApplication.instance() or QCoreApplication([])
    cfg = yaml.safe_load((SRC/'device_io/config/io.yaml').read_text())
    cfg['hmi_v11']['enabled'] = True
    path = tmp_path/'io.yaml'
    path.write_text(yaml.safe_dump(cfg))
    nav = tmp_path/'nav.yaml'
    nav.write_text('navigation_fusion: {ros__parameters: {origin_configured: true, origin_latitude_deg: 37.0, origin_longitude_deg: 121.0, origin_altitude_m: 0.0}}')
    rclpy.init(args=['--ros-args','-p','io_config_file:='+str(path),'-p','hardware_io_enabled:=false',
                     '-p','navigation_config_file:='+str(nav)])
    executor = SingleThreadedExecutor()
    nodes = []
    try:
        listener, peer = Mock(), Mock()
        listener.accept.side_effect = [(peer, ('192.168.10.10', 50000))] + [BlockingIOError]*5000
        inbound, outbound = bytearray(), bytearray()
        def receive(n):
            if not inbound:
                raise BlockingIOError
            data = bytes(inbound[:19])
            del inbound[:19]
            return data
        peer.recv.side_effect = receive
        def send(data):
            outbound.extend(data[:41])
            return min(len(data),41)
        peer.send.side_effect = send
        with patch('device_io.hmi_v11.socket.socket', return_value=listener):
            io = IoGateway()
        nodes.append(io)
        ground = GroundLinkGateway()
        nodes.append(ground)
        manager = MissionManager()
        nodes.append(manager)
        for node in nodes:
            executor.add_node(node)
        state = ConsoleState()
        device = state.wire_device = WireDevice(state, profile=Profile.load(HMI/'foilcraft-v11.json'))
        device.attach('test', lambda data: inbound.extend(data) or len(data))
        quality = io.create_publisher(NavigationStatus,'navigation/quality',10)
        pose = io.create_publisher(Odometry,'navigation/odometry',10)
        feedback = io.create_publisher(ActuatorFeedback,'actuators/feedback',10)
        def wait(condition):
            end = time.monotonic()+3
            next_data = 0
            while not condition():
                assert time.monotonic() < end, (manager.phase,ground.ground_business.counts,device.latest)
                if time.monotonic() >= next_data:
                    q = NavigationStatus(valid=True)
                    q.header.stamp = io.get_clock().now().to_msg()
                    quality.publish(q)
                    od = Odometry(child_frame_id='base_link')
                    od.header.stamp = q.header.stamp
                    od.header.frame_id = 'map_ned'
                    od.pose.pose.orientation.w = 1.
                    pose.publish(od)
                    feedback.publish(ActuatorFeedback(header=q.header, valid=True, propeller_rpm=1800.))
                    next_data = time.monotonic()+.08
                executor.spin_once(timeout_sec=.005)
                if outbound:
                    device.feed(bytes(outbound))
                    outbound.clear()
                app.processEvents()
        wait(lambda: state.mission.position == (121.,37.))
        replies = []
        def submit(code, params=EMPTY_PARAMS):
            device.submit(code,params,'test',replies.append)
            wait(lambda: bool(replies))
            assert not replies.pop().error
        for num, kind, mode in [(1,'起始','水下'),(2,'结束','水翼')]:
            pt = Waypoint(121.,37.+num*.001,kind,mode=mode,number=str(num),next_number='2' if num==1 else None)
            submit(0x2c, device.profile.waypoint_parameters(1,pt,pt.longitude,pt.latitude))
        submit(0x38, bytes([1])+bytes(30))
        hmi = ground.ground_business.hmi
        hmi.routes[1][1]['next'] = 1
        with pytest.raises(ValueError, match='存在环'):
            hmi.route()
        hmi.routes[1][1]['next'] = 3
        with pytest.raises(ValueError, match='缺失航点'):
            hmi.route()
        hmi.routes[1][1]['next'] = 2
        assert manager.task is None
        device.submit(0x62, EMPTY_PARAMS, 'no FOIL', replies.append)
        wait(lambda: bool(replies))
        assert '艇端拒绝' in replies.pop().error
        assert not state.mission.active and manager.task is None
        manager.foil_available = True
        submit(0x62)
        assert [w.required_mode for w in manager.task.waypoints] == ['AUV','FOIL']
        assert manager.task.waypoints[0].north_m == pytest.approx(111, abs=.5)
        wait(lambda: state.overview.get('mission_progress') == (1,0,2,1,1))
        assert f'{manager.task.waypoints[0].north_m:.1f} m' in state.overview['mission_summary']
        submit(0x63)
        wait(lambda: manager.standby_requested)
        device.submit(0x69, EMPTY_PARAMS, 'lower mast', replies.append)
        wait(lambda: bool(replies))
        assert '艇端拒绝' in replies.pop().error
        assert device.latest[0x90].fields['rpm_front'] == 1800
        device.detach()
        link = io.components[0]
        link.disconnect()
        listener.accept.side_effect = [(peer, ('192.168.10.99', 50001)),
                                      (peer, ('192.168.10.10', 50002))]+[BlockingIOError]*5000
        link.poll()
        assert link.client is None
        device.attach('test', lambda data: inbound.extend(data) or len(data))
        device.submit(0x38, bytes([1])+bytes(30), 'old route', replies.append)
        wait(lambda: bool(replies))
        assert '艇端拒绝' in replies.pop().error and not hmi.routes

        from mission.mode_manager import ModeManager
        from vehicle_interfaces.msg import SafetyCommand
        from std_msgs.msg import String
        import json
        modes = ModeManager()
        nodes.append(modes)
        executor.add_node(modes)
        stops = []
        io.create_subscription(SafetyCommand, 'actuators/mcu_b/command', stops.append, 10)
        feedback_pub = io.create_publisher(String, 'simulation/native_status', 10)
        states = [True]*8
        def relay(message):
            body = json.loads(message.data)['body']
            states[body['index']] = body['on']
            feedback_pub.publish(String(data=json.dumps(dict(
                power_token=body['token'], power_state=states, emergency_stop=False))))
        io.create_subscription(String, 'simulation/power_request', relay, 10)
        wait(lambda: state.overview.get('main_mode') == 1)
        for index in range(8):
            submit(0x6b+2*index)
            assert states[index] is False
            submit(0x6a+2*index)
            assert all(states)
        submit(0x61)
        wait(lambda: stops and state.overview.get('main_mode') == 6)
        assert stops[-1].emergency_stop and 'S6 应急' in state.overview['mission_summary']
        device.detach()
    finally:
        executor.shutdown()
        for node in nodes:
            node.destroy_node()
        rclpy.shutdown()


@pytest.mark.parametrize('code', [0, *range(0x60, 0x7a), *range(0x20, 0x39)])
def test_v11_all_downlink_codes(code):
    params = bytes([1])+bytes(30) if code == 0x38 else EMPTY_PARAMS
    raw = encode_command(255, BENCH_AXES, code, params)
    assert len(raw) == 64
    assert list(controls(bytearray(), raw)) == [raw]


def test_v11_pages_status_and_queries():
    from device_io.hmi_v11 import path_page
    from device_io.io_common import crc16_modbus
    from hmi.protocol.frame_encoder import CONFIG_QUERY_PARAMS
    for code in (0x24, 0x25, 0x26, 0x32):
        raw = encode_command(0, BENCH_AXES, code, CONFIG_QUERY_PARAMS)
        assert list(controls(bytearray(), raw)) == [raw]
        bad = bytearray(raw)
        bad[38] = 1
        bad[40:42] = crc16_modbus(bad[1:40]).to_bytes(2, 'little')
        assert not list(controls(bytearray(), bad))
    for n in (1, 9):
        slots = tuple(bytes([i])*6 for i in range(n))
        decoded = decode_telemetry(path_page(255, 1, 1, slots))
        assert decoded.fields['point_slots'] == slots
        assert decoded.fields['reserved'] == bytes(2)
    with pytest.raises(ValueError):
        path_page(0, 1, 1, [bytes(6)]*10)
    for mode in range(1, 7):
        v = dict(main_mode=f'S{mode}', communication_bits=0, waypoint=9,
                 reached=2, stop_feedback=int(mode == 6))
        f = decode_telemetry(packet(0x91, 0, guidance(v))).fields
        assert f['reserved'][2] == mode and f['reserved'][4] == 2
        assert f['path_id'] == 9 and f['main_status'] & 7 == 7
        assert f['safety_status'] == int(mode == 6)


def test_v11_quantization_and_missing():
    import struct
    from device_io.io_common import crc16_modbus
    assert crc16_modbus(b'123456789') == 0x4b37
    raw = packet(0x90, 255, navigation(dict(longitude_deg=121.25, latitude_deg=-37.5,
                 heading_deg=359.9, pitch_deg=-12, roll_deg=128, speed_mps=2.3,
                 depth_m=25.6, motor1_rpm=-1234)))
    assert raw[3:19] == struct.pack('<dd',121.25,-37.5)
    assert raw[23:31] == bytes([255,23,255,255,255,0,244,128])
    assert raw[31:35] == struct.pack('<hh',-32768,-1234)
    assert raw[62:] == struct.pack('<H',crc16_modbus(raw[:62]))
    for value, expected in ((6553.4,65534), (6553.5,65535), (-1,65535), (float('nan'),65535)):
        assert guidance(dict(distance=value))[-2:] == struct.pack('<H',expected)
    assert guidance(dict(main_mode='S6'))[48] == 0


def test_v11_unconfirmed_power():
    from types import SimpleNamespace
    from onboard_system.hmi_mission import HmiMission
    import json
    h = HmiMission.__new__(HmiMission)
    h.b, h.reply, h.power_pub = Mock(timeout=2.), Mock(), Mock()
    h.b.node.get_clock.return_value.now.return_value.nanoseconds = 10**9
    h.hardware, h.power_enabled, h.power_pending, h.pending = False, False, None, None
    frame = SimpleNamespace(switch=0x6a, request_id='test/1')
    with pytest.raises(ValueError, match='未标定'):
        h.power(frame)
    h.power_pub.publish.assert_not_called()
    h.power_enabled = True
    h.power(frame)
    with pytest.raises(ValueError, match='回读中'):
        h.power(frame)
    for token, state in [('stale', True), ('test/1', False)]:
        h.power_feedback(SimpleNamespace(data=json.dumps(dict(power_token=token, power_state=[state]*8))))
    h.reply.assert_not_called()
    with patch('onboard_system.hmi_mission.time.monotonic', return_value=h.power_pending[-1]+1):
        h.poll()
    h.reply.assert_called_once_with(frame, 'timeout', '电源未确认')


def test_v11_setpoints_follow_controller_and_expire():
    import json
    import math
    from types import SimpleNamespace as NS
    from onboard_system.hmi_mission import HmiMission
    from onboard_system.ground_link_gateway import GroundBusiness

    h = HmiMission.__new__(HmiMission)
    h.b = Mock(data_timeout=1., hmi=h)
    h.b.stamped.return_value = True
    clock = h.b.node.get_clock.return_value.now.return_value
    clock.nanoseconds = 10**10
    h.limit_deg = h.last_status = h.last_mode = h.reference = None
    h.mode(NS(state='S3'))
    quality = NS(valid=True)

    def send(mode='S3', **refs):
        h.on_reference(NS(data=json.dumps(dict(stamp=10., mode=mode, references=refs))))

    def frame():
        fields = dict(target_speed_mps=0., target_depth_m=0., target_heading_deg=15.)
        h.telemetry(fields, quality)
        return packet(0x90, 1, navigation(fields))

    # S3 的 LOS 零速仅作为航向提示，不能覆盖实际调度的速度。
    GroundBusiness.on_guidance(h.b, NS(valid=True, target_speed_mps=0., target_down_m=.1))
    h.b.put.assert_not_called()
    assert frame()[23:28:2] == bytes([255]*3)
    send(target_speed_mps=4.5, target_down_m=.7, target_heading_rad=math.radians(-10))
    assert frame()[23:28:2] == bytes([45, 7, 175])
    quality.valid = False
    assert frame()[23:28:2] == bytes([255]*3)
    quality.valid = True
    clock.nanoseconds += 1100000000
    assert frame()[23:28:2] == bytes([255]*3)
    clock.nanoseconds = 10**10
    h.mode(NS(state='S4'))
    send(target_speed_mps=4.)
    assert frame()[23] == 255
    send('S4', target_speed_mps=5.5, target_down_m=-.65)
    assert frame()[23:28:2] == bytes([55, 255, 255])
    h.mode(NS(state='S5'))
    send('S5', target_down_m=.6)
    assert frame()[23:28:2] == bytes([255, 6, 255])
    send('S5', target_speed_mps=0., target_heading_rad=math.radians(359.9))
    assert frame()[23:28:2] == bytes([0, 255, 0])
    h.on_reference(NS(data='bad'))
    assert frame()[23:28:2] == bytes([255]*3)


def test_v11_surge_uses_body_x_and_preserves_legacy_magnitude():
    from onboard_system.ground_link_gateway import GroundBusiness
    msg = Odometry(child_frame_id='base_link')
    msg.header.frame_id = 'map_ned'
    msg.pose.pose.orientation.w = 1.
    msg.twist.twist.linear.x, msg.twist.twist.linear.y = 3., 4.
    b = Mock()
    b.recent.return_value = NavigationStatus(valid=True)
    b.stamped.return_value = True
    for b.hmi, expected in ((Mock(), 3.), (None, 5.)):
        GroundBusiness.on_odometry(b, msg)
        assert b.put.call_args.kwargs['speed_mps'] == expected
