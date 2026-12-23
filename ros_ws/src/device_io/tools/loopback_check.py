#!/usr/bin/env python3
"""Real DDS + device_io host owns MCU/ESC/sensors. Local fake devices only."""

import argparse
from copy import deepcopy
import json
import math
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from device_io.mcu_gateway import SCHEMAS, FrameStream, encode_body, decode_body, encode_frame
from device_io.io_common import crc16_modbus


def free_udp():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(('127.0.0.1', 0))
    return s


def sample(name):
    values = {}
    for key, fmt in SCHEMAS[name]:
        count = int(fmt[:-1] or 1)
        value = 1.25 if fmt[-1] == 'f' else 0
        values[key] = [value] * count if count > 1 else value
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '--config', default=str(Path(__file__).resolve().parents[1] / 'config/io.yaml')
    )
    parser.add_argument('--report')
    args = parser.parse_args()
    source = yaml.safe_load(Path(args.config).read_text())
    processes = []
    sockets = []
    with tempfile.TemporaryDirectory(prefix='foilcraft_io_loopback_') as folder:
        config = deepcopy(source)
        # 生产配置可能已有实艇电调地址；本工具不启用它们。
        for channel in config.get('esc_links', []):
            channel['enabled'] = False
        config['ground_link']['enabled'] = False
        config['direct_sensors'] = []
        ports = {}
        peers = {}
        for board in ('a', 'b'):
            peer = free_udp()
            sockets.append(peer)
            peer.setblocking(False)
            peers[board] = peer
            reserve = free_udp()
            ports[board] = reserve.getsockname()[1]
            reserve.close()
            c = config['mcu_' + board + '_gateway']
            c.update(protocol_confirmed=True, tx_enabled=True)
            c['transport'].update(
                enabled=True,
                mode='udp',
                bind_host='127.0.0.1',
                bind_port=ports[board],
                peer_host='127.0.0.1',
                peer_port=peer.getsockname()[1],
            )
        direct_peers = {}
        direct_ports = {}
        definitions = [
            ('bench_depth', 'depth_ascii'),
            ('bench_level', 'level_modbus'),
            ('bench_displacement', 'displacement_modbus'),
            ('bench_range', 'ultrasound_modbus'),
            ('bench_uart', 'ultrasound_uart'),
            ('bench_cr6061', 'level_cr6061'),
        ]
        for name, kind in definitions:
            peer = free_udp()
            sockets.append(peer)
            peer.setblocking(False)
            direct_peers[name] = peer
            reserve = free_udp()
            direct_ports[name] = reserve.getsockname()[1]
            reserve.close()
            config['direct_sensors'].append(
                dict(
                    id=name,
                    kind=kind,
                    enabled=True,
                    protocol_confirmed=True,
                    unit='mm',
                    address=1,
                    period_sec=0.1,
                    response_timeout_sec=0.2,
                    transport=dict(
                        enabled=True,
                        mode='udp',
                        bind_host='127.0.0.1',
                        bind_port=direct_ports[name],
                        peer_host='127.0.0.1',
                        peer_port=peer.getsockname()[1],
                    ),
                )
            )
        a = config['mcu_a_gateway']
        a['command_limits'] = {'fold_target_deg': [-180.0, 180.0]}
        a['depth'].update(calibrated=True, upstream_age_bound_sec=0.02)
        configpath = Path(folder) / 'io.yaml'
        configpath.write_text(yaml.safe_dump(config))
        # 仅隔离本机测试，不生成或加载自定义DDS XML。
        os.environ.update(ROS_DOMAIN_ID='76', ROS_LOCALHOST_ONLY='1')
        for key in ('FASTRTPS_DEFAULT_PROFILES_FILE', 'FASTDDS_DEFAULT_PROFILES_FILE'):
            os.environ.pop(key, None)
        os.environ['ROS_LOG_DIR'] = str(Path(folder) / 'ros_logs')
        os.environ['PYTHONPATH'] = os.pathsep.join(
            [str(Path(__file__).resolve().parents[2] / p) for p in ('device_io',)]
            + [os.environ.get('PYTHONPATH', '')]
        )
        import rclpy
        from rclpy.node import Node
        from std_msgs.msg import String
        from vehicle_interfaces.msg import DepthMeasurement, ActuatorCommand

        rclpy.init()
        probe = Node('io_loopback_probe')
        rx = {'a': [], 'b': []}
        status = {'a': None, 'b': None}
        depth = []
        sensor_data = {}
        for board in ('a', 'b'):
            probe.create_subscription(
                String,
                'io/mcu_' + board + '/telemetry',
                lambda m, b=board: rx[b].append(json.loads(m.data)),
                10,
            )
            probe.create_subscription(
                String,
                'io/mcu_' + board + '_gateway/status',
                lambda m, b=board: status.__setitem__(b, json.loads(m.data)),
                10,
            )
        probe.create_subscription(
            String,
            'io/sensor_readings',
            lambda m: sensor_data.__setitem__(json.loads(m.data)['sensor_id'], json.loads(m.data)),
            10,
        )
        probe.create_subscription(
            DepthMeasurement, 'navigation/input/depth', lambda m: depth.append(m), 10
        )
        pubs = {
            b: probe.create_publisher(String, 'io/mcu_' + b + '/command', 10) for b in ('a', 'b')
        }
        actuator_pub = probe.create_publisher(ActuatorCommand, 'actuators/mcu_a/command', 10)
        logs = []

        def pump(seconds=0.05):
            until = time.monotonic() + seconds
            while time.monotonic() < until:
                rclpy.spin_once(probe, timeout_sec=0.005)
                for name, kind in definitions:
                    while True:
                        try:
                            request, peer = direct_peers[name].recvfrom(8192)
                        except BlockingIOError:
                            break
                        if kind == 'level_cr6061':
                            reply = b'*CFV0100FA32B6\r\n'
                        else:
                            assert crc16_modbus(request[:-2]) == int.from_bytes(
                                request[-2:], 'little'
                            )
                            registers = (
                                [522]
                                if kind == 'level_modbus'
                                else [0x2EC7, 1] if kind == 'displacement_modbus' else [1953]
                            )
                            reply = bytes([1, 3, 2 * len(registers)]) + b''.join(
                                v.to_bytes(2, 'big') for v in registers
                            )
                            reply += crc16_modbus(reply).to_bytes(2, 'little')
                        direct_peers[name].sendto(reply, peer)

        def wait_for(predicate, timeout=8.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                pump()
                if predicate():
                    return
                if any(p.poll() is not None for p in processes):
                    raise RuntimeError('gateway exited: ' + ''.join(p.read_text() for p in logs))
            raise AssertionError('DDS loopback deadline')

        try:
            log = Path(folder) / 'io_gateway.log'
            logs.append(log)
            with log.open('w') as output:
                processes.append(
                    subprocess.Popen(
                        [
                            sys.executable,
                            '-c',
                            'from device_io.io_gateway import main; main()',
                            '--ros-args',
                            '-p',
                            'io_config_file:=' + str(configpath),
                        ],
                        stdout=output,
                        stderr=subprocess.STDOUT,
                    )
                )
            wait_for(lambda: all(status.values()))
            assert all(not s['data_fresh'] for s in status.values())
            names = set(probe.get_node_names())
            assert 'io_gateway' in names and not names.intersection(
                {'ground_link_gateway', 'mcu_a_gateway', 'mcu_b_gateway'}
            ), names
            for board in ('a', 'b'):
                owners = probe.get_publishers_info_by_topic('io/mcu_' + board + '/telemetry')
                assert len(owners) == 1 and owners[0].node_name == 'io_gateway', owners

            direct_peers['bench_depth'].sendto(
                b'T=25.27D=1.21\r', ('127.0.0.1', direct_ports['bench_depth'])
            )
            direct_peers['bench_uart'].sendto(
                bytes.fromhex('ff07a1a7'), ('127.0.0.1', direct_ports['bench_uart'])
            )
            wait_for(lambda: all(name in sensor_data for name, _ in definitions))
            expected = {
                'bench_depth': 1.21,
                'bench_level': 0.522,
                'bench_displacement': 0.77511,
                'bench_range': 1.953,
                'bench_uart': 1.953,
                'bench_cr6061': 64050.0,
            }
            for name, value in expected.items():
                assert (
                    sensor_data[name]['valid'] and abs(sensor_data[name]['value'] - value) < 1e-6
                ), (name, sensor_data[name])
            va = sample('mcu_a_rx')
            va['depth_valid'] = 1
            va['front_level_valid'] = 1
            pa = encode_frame('mcu_a_rx', encode_body('mcu_a_rx', va))
            pb = encode_frame('mcu_b_rx', encode_body('mcu_b_rx', sample('mcu_b_rx')))
            bad = bytearray(pa)
            bad[-1] ^= 1
            peers['a'].sendto(bad, ('127.0.0.1', ports['a']))
            pump(0.1)
            assert not rx['a'], 'bad CRC published telemetry'
            peers['a'].sendto(pa[:7], ('127.0.0.1', ports['a']))
            pump(0.02)
            peers['a'].sendto(pa[7:] + pa, ('127.0.0.1', ports['a']))
            peers['b'].sendto(pb, ('127.0.0.1', ports['b']))
            wait_for(lambda: len(rx['a']) >= 2 and rx['b'] and depth)
            assert depth[-1].valid and abs(depth[-1].depth_m - 1.25) < 1e-6
            assert rx['a'][-1]['body'] == va
            initial_count = len(rx['a'])
            start = time.monotonic()
            for _ in range(100):
                peers['a'].sendto(pa, ('127.0.0.1', ports['a']))
                deadline = start + (_ + 1) * 0.02
                while time.monotonic() < deadline:
                    pump(min(0.005, deadline - time.monotonic()))
            wait_for(lambda: len(rx['a']) >= initial_count + 100)
            elapsed = time.monotonic() - start
            sustained = dict(sent=100, received=len(rx['a']) - initial_count, elapsed_sec=elapsed)
            # Check a fresh exact-body downlink through real DDS, then UDP bytes.
            command = {}
            for key, fmt in SCHEMAS['mcu_a_tx']:
                n = int(fmt[:-1] or 1)
                v = None if fmt[-1] == 'f' else 255
                command[key] = [v] * n if n > 1 else v
            command.update(control_enable=1, fold_enable=[1, 1], fold_target_deg=[10.0, 10.0])

            def publish(board, body, age=0):
                pubs[board].publish(
                    String(
                        data=json.dumps(
                            dict(
                                stamp_sec=probe.get_clock().now().nanoseconds * 1e-9 - age,
                                body=body,
                            )
                        )
                    )
                )

            streams = {b: FrameStream('mcu_' + b + '_tx') for b in ('a', 'b')}

            def collect(board):
                out = []
                while True:
                    try:
                        data, _ = peers[board].recvfrom(8192)
                    except BlockingIOError:
                        break
                    out += streams[board].feed(data)
                return out

            wait_for(lambda: all(pub.get_subscription_count() > 0 for pub in pubs.values()))
            publish('a', command, age=10)
            pump(0.15)
            assert not collect('a'), 'stale command sent'
            publish('a', command)
            pump(0.15)
            sent = collect('a')
            assert len(sent) == 1
            assert decode_body('mcu_a_tx', sent[0])['fold_target_deg'] == [10.0, 10.0]
            wait_for(lambda: actuator_pub.get_subscription_count() > 0)
            disabled = ActuatorCommand()
            disabled.header.stamp = probe.get_clock().now().to_msg()
            disabled.enabled = False
            actuator_pub.publish(disabled)
            pump(0.15)
            sent = collect('a')
            assert len(sent) == 1
            disable_body = decode_body('mcu_a_tx', sent[0])
            assert disable_body['control_enable'] == 0 and disable_body['fold_enable'] == [255, 255]
            disabled.enabled = True
            disabled.header.stamp = probe.get_clock().now().to_msg()
            actuator_pub.publish(disabled)
            pump(0.15)
            assert not collect('a'), 'unsupported partial autonomous motion sent'
            cb = dict(
                power_request=[0] * 7,
                emergency_stop_request=1,
                release_request=0,
                release_request_id=0,
            )
            publish('b', cb)
            pump(0.15)
            sent = collect('b')
            assert len(sent) == 1 and decode_body('mcu_b_tx', sent[0]) == cb
            unsafe = dict(cb, power_request=[0, 0, 0, 0, 0, 0, 1])
            publish('b', unsafe)
            pump(0.15)
            assert not collect('b')
            publish('b', dict(cb, release_request=1, release_request_id=123))
            pump(0.15)
            assert not collect('b')
            pump(1.2)
            assert all(not s['data_fresh'] for s in status.values()), 'lost RX remained fresh'
            # MCU停止上报后，独立设备仍由同一宿主轮询，不受MCU新鲜度控制。
            previous = sensor_data['bench_level']['receipt_stamp_sec']
            pump(0.3)
            assert (
                sensor_data['bench_level']['receipt_stamp_sec'] > previous
            ), 'direct sensor stopped with MCU'

            log_text = ''.join(path.read_text() for path in logs)
            assert 'XMLPARSER Error' not in log_text and 'Error parsing' not in log_text, log_text
            result = dict(
                passed=True,
                scope='Local loopback only; no real hardware',
                checks=[
                    'device_io host owns hardware DDS interfaces; ground business absent',
                    'two MCU RX/TX',
                    'CRC rejection',
                    'split/glued frames',
                    'depth topic mapping',
                    'six independent sensor links alongside MCU objects',
                    'direct polling continues after MCU timeout',
                    '100 consecutive frames at approximately 50Hz',
                    'stale command rejected',
                    'whole-controller disable forwarded',
                    'unsupported autonomous motion rejected',
                    'Jetson self-power rejected',
                    'release rejected',
                    'RX timeout status',
                ],
                telemetry_counts={k: len(v) for k, v in rx.items()},
                sustained_a=sustained,
                direct_sensor_values={name: sensor_data[name] for name in expected},
                statuses=status,
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            if args.report:
                Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2))
        finally:
            import signal

            for process in processes:
                process.send_signal(signal.SIGINT)
            for process in processes:
                try:
                    process.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            for sock in sockets:
                sock.close()
            probe.destroy_node()
            rclpy.shutdown()


if __name__ == '__main__':
    main()
