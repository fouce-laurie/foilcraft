"""用惊鲨 V1.1 原生 Qt 客户端向本工程的 V15 仿真装订三航点。"""
import argparse
import errno
import fcntl
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

import yaml
from PySide6.QtCore import QEvent, QEventLoop
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[2]
HMI = ROOT / 'auv_hmi - 副本 (2)'
sys.path.insert(0, str(HMI))
from hmi.application.console_state import ConsoleState
from hmi.application.mission_plan import Route, Waypoint
from hmi.application.wire_device import WireDevice
from hmi.protocol.parameters import Profile
from hmi.transport.qt_stream import QtStream

HOST = '127.0.0.1'
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def demo_route():
    points = [
        Waypoint(0., lat, kind, mode=mode, number=f'{i:02d}',
                 next_number=f'{i+1:02d}' if i < 3 else None)
        for i, (kind, mode, lat) in enumerate([
            ('起始', '水下', .0002), ('航行', '水翼', .007), ('结束', '水翼', .008)
        ], 1)
    ]
    return Route('01', 'V15 水下转水翼', points)


def show_station(app, state, device):
    from hmi.ui.desktop import SCREENS, create_windows
    from hmi.ui.components.console_chrome import project_icon
    app.setApplicationDisplayName('惊鲨 V1.1')
    app.setWindowIcon(project_icon())
    windows = create_windows(app, state, device, tuple(SCREENS), initial_route=demo_route())
    for window in windows:
        window.show()
    windows[0].raise_()
    windows[0].activateWindow()
    app.processEvents()
    print('惊鲨 V1.1 已打开总览监控、遥控与调参、地图与任务。Alt+Tab 切换窗口。', flush=True)
    return windows


def route(device, wait, before_start):
    def send(action):
        replies = []
        action(replies.append)
        wait(lambda: bool(replies), 8, '未收到 V1.1 回报，请核对艇端状态，不自动重发')
        if replies[0].error:
            raise RuntimeError(replies[0].error)

    for i, point in enumerate(demo_route().waypoints, 1):
        mode, lat = point.mode, point.latitude
        data = device.profile.waypoint_parameters(1, point, point.longitude, lat)
        send(lambda done: device.submit(0x2c, data, f'航点 {i}', done))
        print(f'2C 确认航点 {i} {mode} WGS84 (0, {lat})', flush=True)
    send(lambda done: device.select_mission_route(1, done))
    before_start()
    send(lambda done: device.submit_switch('StartMission', done))
    print('62 任务注册已确认，等待实际到达', flush=True)


def request(port, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f'http://{HOST}:{port}/api/{path}', data=data,
                                 headers={'Content-Type':'application/json'})
    try:
        with HTTP.open(req, timeout=3) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as exc:
        with exc:
            reason = exc.read(4096).decode('utf-8', 'replace')
        try:
            reason = json.loads(reason).get('error') or reason
        except (ValueError, AttributeError):
            pass
        raise RuntimeError(f'{req.get_method()} {req.full_url} HTTP {exc.code} · {reason or exc.reason}') from exc


def model_ready(port):
    # HTTP 监听先于 Octave 初始化。capacity 在参数加载后才出现。
    snapshot = request(port, 'state')
    if snapshot.get('error'):
        raise RuntimeError(f"V15 模型初始化失败 · {snapshot['error']}")
    return bool(snapshot.get('state')) and 'capacity' in snapshot


class PortBusy(RuntimeError):
    pass


def check_port(port):
    with socket.socket() as sock:
        # 与 ThreadingHTTPServer 和 HmiIO 一致，允许重用 TIME_WAIT。
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((HOST, port))
            sock.listen(1)
        except OSError as exc:
            if exc.errno != errno.EADDRINUSE:
                raise
            raise PortBusy(f'{HOST}:{port} 已占用') from exc


def select_instance(verify):
    # 启动器锁在工作区共享，能识别另一网络命名空间里的同项目实例。
    results = ROOT/'sim_ws/native/auv_model_v14/stonefish_v14/results'
    preferred = (18147, 18767, 19117, 214) if verify else (18140, 18765, 19114, 217)
    for slot in range(9):
        if slot:
            group = (18200+slot, 18800+slot, 19200+slot, 200+slot)
        else:
            group = preferred
        backend, web, tcp, domain = group
        guard = (results/f'hmi-{backend}.lock').open('a')
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with (results/f'launcher-{backend}.lock').open('a') as launcher:
                fcntl.flock(launcher, fcntl.LOCK_EX | fcntl.LOCK_NB)
                for port in (backend, web, tcp):
                    check_port(port)
        except (BlockingIOError, PortBusy) as exc:
            guard.close()
            print(f'仿真端口组 {backend}/{web}/{tcp} 忙，保留已有实例。{exc}', flush=True)
            continue
        except Exception:
            guard.close()
            raise
        print(f'新实例 · 后端 {backend} · 监控 {web} · V1.1 {tcp} · ROS 域 {domain}', flush=True)
        return group, guard
    raise RuntimeError('所有独立仿真端口组均忙，未改动已有实例')


def run(fresh, temp, verify_dir=None):
    if verify_dir:
        if not fresh:
            raise ValueError('自动验证只允许专用仿真')
        verify_dir.mkdir(parents=True, exist_ok=True)
        if (verify_dir/'timeline.jsonl').exists():
            verify_dir = Path(tempfile.mkdtemp(prefix='run-', dir=verify_dir))
        print(f'本轮验证目录 {verify_dir}', flush=True)
    seen = set()
    guard = None
    if fresh:
        (backend, web, tcp, domain), guard = select_instance(bool(verify_dir))
    else:
        backend, web, tcp = 8140, 8765, 19104
    process = None
    app = QApplication([str(HMI/'main.py')])
    state = ConsoleState(app)
    device = state.wire_device = WireDevice(state, profile=Profile.load(HMI/'foilcraft-v11.json'),
                                            source='模拟', timeout_ms=5000)
    stream = QtStream(device, tcp=(HOST, tcp))

    windows = []

    def record(event, **fields):
        if verify_dir:
            with (verify_dir/'timeline.jsonl').open('a', encoding='utf8') as log:
                print(json.dumps(dict(event=event, utc_ns=time.time_ns(),
                                      mono_ns=time.monotonic_ns(), **fields), ensure_ascii=False), file=log)

    def sample(tag):
        start = time.monotonic_ns()
        ros = request(web, 'state')
        bridge = request(backend, 'state')['bridge']
        record('sample', tag=tag, start_ns=start, mode=ros['mode'], mission=ros['mission'],
               references=(ros.get('controller_telemetry') or {}).get('references'),
               bridge={k:bridge.get(k) for k in ('model_time','owner','power_state','power_token','emergency_stop')},
               summary=state.overview.get('mission_summary'), progress=state.overview.get('mission_progress'),
               main_mode=state.overview.get('main_mode'))
        return ros, bridge

    if verify_dir:
        device.frame_received.connect(lambda f: record('rx', raw=f.raw.hex()))

    def wait(predicate, seconds, error):
        end = time.monotonic()+seconds
        while True:
            app.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 20)
            if windows and not any(w.isVisible() for w in windows):
                raise RuntimeError('已关闭全部惊鲨窗口，结束联调脚本')
            if predicate():
                break
            if process and process.poll() is not None:
                raise RuntimeError('仿真已退出')
            if time.monotonic() > end:
                raise RuntimeError(error)
            time.sleep(.02)

    def capture(tag):
        from PySide6.QtWidgets import QLabel
        app.processEvents()
        label = windows[0].findChild(QLabel, 'headerMode')
        summary = windows[0].findChild(QLabel, 'hmiMissionSummary')
        # The first-screen summary refreshes on a 250 ms timer. Distance can
        # change between frames, so compare state, phase and progress only.
        def aligned():
            current = state.overview.get('mission_summary','').split('目标')[0].strip()
            return (current and summary.text().startswith(current)
                    and windows[2].findChild(QLabel, 'hmiRouteProgress').text().startswith(current))
        wait(aligned, 3, '一、三屏任务摘要未同步 '+tag)
        snap, bridge = sample(tag)
        if tag.startswith('S') and snap['mode']['state'] != tag:
            raise RuntimeError('截图时 ROS 模态已变化 '+tag)
        expected = {'S1':'待命', 'S2':'水下', 'S3':'水下 → 水翼', 'S4':'水翼',
                    'S5':'水翼 → 水下', 'S6':'应急'}
        if tag in expected and label.text() != expected[tag]:
            raise RuntimeError(f'{tag} 屏一标题不一致 {label.text()}')
        if tag == 'T6' and (snap['mission']['phase'] != 'T6' or snap['mission']['current_index'] != 3):
            raise RuntimeError('截图时任务完成状态不一致')
        if tag == 'S6' and not bridge['emergency_stop']:
            raise RuntimeError('截图时急停未锁存')
        record('screens', tag=tag, header=label.text(), rendered=summary.text())
        print('三屏', tag, label.text(), state.overview.get('mission_summary'), flush=True)
        if len(windows) != 3 or not all(w.isVisible() for w in windows):
            raise RuntimeError('三屏未全部显示')
        for i, w in enumerate(windows, 1):
            if not w.grab().save(str(verify_dir/f'{tag}-{i}.png')):
                raise RuntimeError('截图失败')
            record('saved', tag=tag, screen=i)
        seen.add(tag)

    def switch(name):
        replies = []
        record('request', name=name)
        device.submit_switch(name, replies.append)
        wait(lambda: replies, 8, name+' 超时')
        if replies[0].error:
            raise RuntimeError(str(replies[0].error))
        record('ack', name=name)
        print('EB92', name, flush=True)

    def ready():
        try:
            return request(backend, 'identity') and request(web, 'state')
        except OSError:
            time.sleep(.2)
            return False

    def verify():
        identity = request(backend, 'identity')
        if (identity.get('deployment') != str(ROOT/'sim_ws/native/auv_model_v14/stonefish_v14')
                or identity.get('model_version') != 15 or not identity.get('ros_enabled')
                or identity.get('web_port') != web
                or (fresh and identity.get('ros_domain_id') != str(domain))):
            raise RuntimeError('未确认本项目 V15 仿真身份')
        plant = request(backend, 'state')
        bridge = plant.get('bridge') or {}
        ros = request(web, 'state')
        if (bridge.get('owner') != 'ros' or bridge.get('emergency_stop')
                or (ros.get('mission') or {}).get('phase') != 'T0'
                or (ros.get('mode') or {}).get('state') != 'S1'):
            raise RuntimeError('仿真非 ROS 待命状态，不覆盖当前任务')
        return plant

    def check_position():
        verify()
        wait(lambda: state.mission.position is not None and state.overview.get('navigation') == '正常',
             15, '融合定位未恢复，未启动任务。水下惯导断电后需要新的绝对位置观测')
        pos = state.mission.position
        if max(map(abs, pos)) > .0001:
            raise RuntimeError('艇位偏离示例原点，停止下发')

    try:
        windows = show_station(app, state, device)
        if fresh:
            cfg = yaml.safe_load((ROOT/'ros_ws/src/device_io/config/io.yaml').read_text())
            cfg['ground_link']['enabled'] = False
            cfg['hmi_v11'].update(enabled=True, bind_host=HOST, peer_host=HOST, bind_port=tcp)
            path = Path(temp)/'io.yaml'
            path.write_text(yaml.safe_dump(cfg))
            process = subprocess.Popen(['bash', str(ROOT/'sim_ws/tools/run_connected.sh'),
                *(['headless:=true'] if verify_dir else []), f'backend_port:={backend}', f'web_port:={web}', f'io_config_file:={path}'],
                cwd=ROOT, env=dict(os.environ, FOIL_VERIFY_SHM='1' if verify_dir else '0', ROS_DOMAIN_ID=str(domain), FOIL_MODEL_VERSION='15'),
                start_new_session=True)
            print(f'独立仿真监控 http://127.0.0.1:{web}', flush=True)
            wait(ready, 90, '仿真启动超时')
        else:
            request(backend, 'identity')
        print('等待 V15 动力学模型加载…', flush=True)
        wait(lambda: model_ready(backend), 120, '模型加载超时，请查看 stonefish_v14/results/worker.log')
        print('模型已加载，检查 ROS 状态和 V1.1 连接…', flush=True)
        wait(lambda: (request(web,'state').get('mission') or {}).get('phase') and
             request(web,'state').get('mode'), 20, '等待任务管理器超时')
        plant = verify()
        # IO 使用仿真时钟轮询 TCP，先推进 /clock 再等遥测。
        if not plant['running']:
            request(backend, 'action', {'action':'run'})
        windows[0].raise_()
        windows[0].activateWindow()
        stream.open()
        wait(lambda: device.writer is not None, 8, f'V1.1 未连接，请确认 {tcp} 已启用且未被其他客户端占用')
        wait(lambda: state.mission.position is not None, 30, '缺少 EB90 融合定位')
        check_position()
        wait(lambda: request(web, 'state').get('foil_available') is True, 15, '水翼控制未就绪')
        if verify_dir:
            original_write = device.writer
            def traced_write(data):
                count = original_write(data)
                record('tx', raw=bytes(data).hex(), written=count)
                return count
            device.writer = traced_write
            wait(lambda: state.overview.get('main_mode') == 1, 5, '缺少 S1')
            capture('S1')
            for i, name in enumerate(('Ins','Dvl','FrontDrive','RearDrive','FrontServoDrive',
                                      'RearServoDrive','Propulsor1','Propulsor2')):
                for on in (False, True):
                    before = request(backend,'state')['bridge']
                    if before['owner'] != 'ros' or before['emergency_stop']:
                        raise RuntimeError('仿真控制权或急停状态异常')
                    switch(name+('PowerOn' if on else 'PowerOff'))
                    wait(lambda: request(backend,'state')['bridge']['power_state'][i] == on,
                         3, name+' 回读错误')
                    _, after = sample(name+str(on))
                    if (after['power_state'][i] != on or not after.get('power_token')
                            or after['power_token'] == before.get('power_token')):
                        raise RuntimeError(name+' 无新电源回读')
        route(device, wait, check_position)
        wait(lambda: (request(web,'state').get('mission') or {}).get('mission_id','').startswith('hmi-v11-'),
             5, '未在仿真端匹配到 V1.1 任务')
        ros = request(web, 'state')
        mid = ros['mission']['mission_id']
        if ros['mission']['total_waypoints'] != 3:
            raise RuntimeError('航点数不匹配')
        if ros['mode']['state'] == 'S1':
            request(web, 'readiness', {'ready':True})
        end = time.monotonic()+900
        previous = None
        while time.monotonic() < end:
            ros = sample('route')[0] if verify_dir else request(web, 'state')
            m = ros['mission']
            phase, index, mode = m['phase'], m['current_index'], ros['mode']['state']
            if verify_dir and mode not in seen and state.overview.get('main_mode') == int(mode[1]):
                capture(mode)
            if mode == 'S6' or phase == 'T7':
                if verify_dir:
                    raise RuntimeError(str(m))
                print('任务中止，保留三屏查看应急和执行器反馈。', flush=True)
                app.exec()
                return
            if m['mission_id'] != mid:
                raise RuntimeError(str(m))
            if previous != (phase, index, mode):
                print(phase, mode, f'已到达 {index}/3', m['detail'], flush=True)
                previous = phase, index, mode
            if phase == 'T6' and mode in ('S1','S2'):
                if index != 3:
                    raise RuntimeError('提前退出，未到达全部航点')
                if verify_dir:
                    wait(lambda: state.overview.get('mission_progress', ()) == (1,3,3,0,6), 6, '缺少到达回报')
                    capture('T6')
                    switch('EmergencySurface')
                    wait(lambda: request(web,'state')['mode']['state'] == 'S6' and
                         state.overview.get('main_mode') == 6 and
                         device.latest[0x91].fields['safety_status'] & 1 and
                         request(backend,'state')['bridge']['emergency_stop'], 8, '急停未闭环')
                    capture('S6')
                    missing = {'S1','S2','S3','S4','S5','T6','S6'} - seen
                    if missing:
                        raise RuntimeError(f'缺少关键阶段截图 {sorted(missing)}')
                    print('验证结束', sorted(seen), flush=True)
                    return
                state.mission.end()
                print('航点任务完成，保留三屏。关闭全部窗口后结束联调。', flush=True)
                app.exec()
                return
            until = time.monotonic()+.4
            wait(lambda: time.monotonic() >= until, 2, '监视超时')
        raise RuntimeError('监视超时，未确认完成')
    finally:
        stream.close()
        for window in windows:
            window.close()
        app.processEvents()
        for window in windows:
            window.deleteLater()
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        if process and process.poll() is None:
            # 由 ros2 launch 向各节点转发一次退出信号。
            process.send_signal(signal.SIGINT)
            process.wait(timeout=25)
        if guard:
            guard.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fresh', action='store_true', help='另外启动专用 V15 仿真，结束后关闭该实例')
    parser.add_argument('--verify', type=Path, help='专用仿真自动验证并保存三屏截图')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            run(args.fresh, tmp, args.verify)
        except (OSError, RuntimeError, ValueError) as error:
            sys.exit(str(error))
