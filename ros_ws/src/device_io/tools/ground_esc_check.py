#!/usr/bin/env python3
"""本机实 DDS/UDP 验证：分别启动IO宿主、地面业务和引导节点；不接实艇。

测试曲线仅存在于临时 YAML，不修改生产配置。确认参数实际改变、查询回报、
独立电调 PWM 指令与超时安全值。运行需要 ROS Humble 和已构建的消息接口。
"""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time

import yaml
ROOT = Path(__file__).resolve().parents[1]
for package in ('device_io', 'onboard_system', 'navigation'):
    sys.path.insert(0, str(ROOT.parent / package))
from device_io.ground_link import crc16


def udp():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('127.0.0.1', 0))
    sock.setblocking(False)
    return sock


def make_control(cycle, query_flag=0, values=(1.2, 12.), code=0x22):
    raw = bytearray(64)
    raw[:3] = b'\xeb\x90\x11'
    raw[4], raw[10], raw[11], raw[12], raw[40] = cycle, code, 1, 1, query_flag
    struct.pack_into('<dd', raw, 17, *values)
    raw[42:44] = crc16(raw[1:42], 'crc16_modbus').to_bytes(2, 'little')
    return bytes(raw)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report')
    args = parser.parse_args()
    config = yaml.safe_load((ROOT / 'config/io.yaml').read_text())
    # 即使生产YAML已配置实艇，也只启用下方被替换为回环的两条链路。
    for board in ('a', 'b'):
        config['mcu_' + board + '_gateway']['transport']['enabled'] = False
        config['mcu_' + board + '_gateway']['tx_enabled'] = False
    config['direct_sensors'] = []
    config['esc_links'] = [config['esc_links'][0]]
    ground_peer, esc_peer = udp(), udp()
    processes, logs = [], []
    result = {}
    probe = None
    with tempfile.TemporaryDirectory(prefix='foilcraft_ground_esc_') as folder:
        try:
            for name, peer in (('ground_link', ground_peer), ('esc', esc_peer)):
                reserve = udp()
                port = reserve.getsockname()[1]
                reserve.close()
                setting = config['ground_link'] if name == 'ground_link' else config['esc_links'][0]
                setting.update(enabled=True, protocol_confirmed=True)
                setting['transport'].update(enabled=True, mode='udp', bind_host='127.0.0.1', bind_port=port,
                                            peer_host='127.0.0.1', peer_port=peer.getsockname()[1])
            ground = config['ground_link']
            config['ground_business'].update(parameter_write_enabled=True, active_bearer=2)
            esc = config['esc_links'][0]
            esc.update(pwm_enabled=True, safe_pwm_us=1500., pwm_limits_us=[1100., 1900.],
                       thrust_pwm_curve=[[-10., 1100.], [0., 1500.], [10., 1900.]])
            # 原生DDS默认配置；域号与localhost只用于隔离本机测试。
            os.environ.update(ROS_DOMAIN_ID='77', ROS_LOCALHOST_ONLY='1')
            for key in ('FASTRTPS_DEFAULT_PROFILES_FILE', 'FASTDDS_DEFAULT_PROFILES_FILE'):
                os.environ.pop(key, None)
            os.environ['ROS_LOG_DIR'] = str(Path(folder) / 'ros_log')
            os.environ['PYTHONPATH'] = os.pathsep.join([str(ROOT.parent / p) for p in ('device_io', 'onboard_system', 'navigation')] + [os.environ.get('PYTHONPATH', '')])
            configpath = Path(folder) / 'io.yaml'
            configpath.write_text(yaml.safe_dump(config))
            import rclpy
            from std_msgs.msg import String
            rclpy.init()
            probe = rclpy.create_node('ground_esc_probe')
            reports, statuses, esc_data, ground_frames, pwm_values, params = [], [], [], [], [], []
            io_requests, io_responses, io_status = [], [], []
            probe.create_subscription(String, 'io/ground/request', lambda m: io_requests.append(json.loads(m.data)), 100)
            probe.create_subscription(String, 'io/ground/response', lambda m: io_responses.append(json.loads(m.data)), 100)
            probe.create_subscription(String, 'io/ground/status', lambda m: io_status.append(json.loads(m.data)), 20)
            probe.create_subscription(String, 'ground/command_report', lambda m: reports.append(json.loads(m.data)), 100)
            probe.create_subscription(String, 'io/esc/main/status', lambda m: statuses.append(json.loads(m.data)), 20)
            probe.create_subscription(String, 'io/esc/main/telemetry', lambda m: esc_data.append(json.loads(m.data)), 20)
            probe.create_subscription(String, 'control/parameters', lambda m: params.append(json.loads(m.data)), 10)
            command_pub = probe.create_publisher(String, 'io/esc/main/command', 10)
            tick = 0
            esc_reply_enabled = True

            def pump(seconds=0.05):
                nonlocal tick
                until = time.monotonic() + seconds
                while time.monotonic() < until:
                    rclpy.spin_once(probe, timeout_sec=0.005)
                    while True:
                        try:
                            data, peer = esc_peer.recvfrom(8192)
                        except BlockingIOError:
                            break
                        assert data[:2] == b'\xaa\xa5'
                        body = data[3:-1]
                        assert len(body) == data[2] and (sum(body) & 255) == data[-1]
                        function, address = body[:2]
                        if len(body) > 2:
                            assert function == 0x82 and body[2] == 1
                            pwm_values.append(struct.unpack_from('<H', body, 3)[0] / 10.)
                        if not esc_reply_enabled:
                            continue
                        if function == 0x82:
                            tick = (tick + 5) & 65535
                            response = body[:2] + struct.pack('<hhHHHhhhHHHh', 1234, 10, 480, 300, 15000, 300, 290, 28, 0, 0, tick, 12)
                        elif function == 0x81:
                            response = body[:2] + struct.pack('<4H', 1, 2, 3, 0)
                        else:
                            response = body[:2] + b'TEST_ESC_SERIAL1'
                        packet = b'\xaa\x55' + bytes([len(response)]) + response + bytes([sum(response) & 255])
                        esc_peer.sendto(packet, peer)
                    while True:
                        try:
                            data, peer = ground_peer.recvfrom(8192)
                        except BlockingIOError:
                            break
                        assert len(data) == 64 and data[:2] == b'\xeb\x90'
                        assert data[-1] == (sum(data[:-1]) & 255)
                        ground_frames.append(data)

            def wait_for(predicate, timeout=8.):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    pump()
                    for proc in processes:
                        assert proc.poll() is None, 'child exited: ' + '\n'.join(p.read_text() for p in logs)
                    if predicate():
                        return
                raise AssertionError('DDS/UDP deadline: ' + json.dumps(dict(reports=reports, statuses=statuses[-2:])))

            for module in ('navigation.path_planner', 'device_io.io_gateway', 'onboard_system.ground_link_gateway'):
                log = Path(folder) / (module + '.log')
                logs.append(log)
                with log.open('w') as output:
                    entry = f'from {module} import main; main()'
                    command = [sys.executable, '-c', entry]
                    if module != 'navigation.path_planner':
                        command += ['--ros-args', '-p', 'io_config_file:=' + str(configpath)]
                    processes.append(subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT))
            wait_for(lambda: statuses and statuses[-1]['data_fresh'] and command_pub.get_subscription_count() and len(ground_frames) > 3)
            owners = probe.get_publishers_info_by_topic('io/esc/main/telemetry')
            assert len(owners) == 1 and owners[0].node_name == 'io_gateway', owners
            requests = probe.get_publishers_info_by_topic('io/ground/request')
            responses = probe.get_publishers_info_by_topic('io/ground/response')
            assert len(requests) == 1 and requests[0].node_name == 'io_gateway', requests
            assert len(responses) == 1 and responses[0].node_name == 'ground_link_gateway', responses
            pump(1.0)
            target = ('127.0.0.1', ground['transport']['bind_port'])
            request = make_control(1)
            ground_peer.sendto(request, target)
            wait_for(lambda: any(r['cycle'] == 1 and r['status'] == 'applied' for r in reports))
            wait_for(lambda: any(p.get('cruise_speed_mps') == 1.2 and p.get('foil_cruise_speed_mps') == 12. for p in params))
            ground_peer.sendto(request, target)
            ground_peer.sendto(make_control(2, query_flag=1), target)
            wait_for(lambda: any(r['cycle'] == 2 and r['status'] == 'queried' for r in reports))
            wait_for(lambda: any(f[2] == 0x56 and f[3] == 2 and f[44] == 4 for f in ground_frames))
            reply = next(f for f in ground_frames if f[2] == 0x56 and f[3] == 2 and f[44] == 4)
            assert struct.unpack_from('<dd', reply, 12) == (1.2, 12.)
            bad = bytearray(make_control(3))
            bad[42] ^= 1
            ground_peer.sendto(bad, target)
            ground_peer.sendto(make_control(4, code=0x23), target)
            wait_for(lambda: any(r['cycle'] == 4 and r['status'] == 'ambiguous' for r in reports))
            assert not any(r['cycle'] == 3 for r in reports)
            assert not any(r['cycle'] == 3 for r in io_requests), 'bad CRC reached DDS'
            wait_for(lambda: len([r for r in io_requests if r['cycle'] == 1]) >= 2)
            duplicated = [r for r in io_requests if r['cycle'] == 1]
            assert duplicated[0]['request_id'] != duplicated[1]['request_id'], 'IO performed business deduplication'
            wait_for(lambda: any(r['cycle'] == 2 and r['status'] == 'queried' for r in io_responses))
            query_id = next(r['request_id'] for r in io_requests if r['cycle'] == 2)
            assert any(r['request_id'] == query_id and r['status'] == 'queried' for r in io_responses)
            wait_for(lambda: any(f[2] == 0x51 and f[41] == 12 for f in ground_frames))
            now = probe.get_clock().now().nanoseconds * 1e-9
            command_pub.publish(String(data=json.dumps(dict(stamp_sec=now, thrust_n=5.))))
            wait_for(lambda: 1700. in pwm_values)
            pump(0.5)
            assert pwm_values[-1] == 1500., pwm_values[-10:]
            esc_reply_enabled = False
            pump(0.6)
            wait_for(lambda: statuses and not statuses[-1]['data_fresh'])
            assert pwm_values[-1] == 1500.
            result = dict(passed=True, transport='real loopback UDP + DDS; separate device_io host, ground business and planner',
                io_business_boundary='separate IO/business processes exchange requests/responses/status on DDS; duplicates forwarded before business deduplication',
                dds_query_correlation_matched=True, esc_actual_rpm_uploaded=True,
                parameter_write='owning path_planner confirmed and published changed values',
                parameter_query_readback=[1.2, 12.], duplicate='cached result returned',
                ambiguous_command='rejected without dispatch', bad_crc='no command report',
                esc_measured_rpm=next(d['rpm'] for d in esc_data if d['function'] == 0x82),
                test_thrust_n=5., observed_pwm_us=1700., watchdog_safe_pwm_us=1500.,
                esc_stale_status_detected=True, telemetry_types=sorted({hex(f[2]) for f in ground_frames}))
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.send_signal(signal.SIGINT)
            for proc in processes:
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            if probe is not None:
                probe.destroy_node()
                if rclpy.ok():
                    rclpy.shutdown()
            ground_peer.close()
            esc_peer.close()
            result['child_exit_codes'] = [p.returncode for p in processes]
            if not result.get('passed'):
                print('\n'.join(p.read_text() for p in logs), file=sys.stderr)
        if args.report:
            Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
