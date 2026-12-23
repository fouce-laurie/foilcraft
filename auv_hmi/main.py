import argparse
from pathlib import Path
from subprocess import list2cmdline
import sys

from PySide6.QtCore import QCoreApplication, QEvent, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication

from hmi.application.console_state import ConsoleState
from hmi.application.wire_device import DEFAULT_REPLY_FRAMES, DEFAULT_REPLY_IDLE_MS, WireDevice
from hmi.ui.components.console_chrome import PROJECT_ICON, project_icon
from hmi.ui.desktop import SCREENS, create_windows


SCREEN_ALIASES = {"1": "first", "2": "second", "3": "third"}


def main():
    parser = argparse.ArgumentParser(description="多模态航行器上位机")
    parser.add_argument(
        "--screen",
        type=lambda name: SCREEN_ALIASES.get(name, name),
        choices=[*SCREENS, "all", "overview"],
        default="all",
        help="选择屏幕，默认同时打开三个窗口",
    )
    simulator_args = parser.add_mutually_exclusive_group()
    simulator_args.add_argument("--buoyancy-simulator", action="store_true", help="同时打开浮力遥测模拟窗口")
    simulator_args.add_argument("--simulator", action="store_true",
                                help="打开 V1.1 协议模拟艇及网页面板，默认加载 telemetry-direct.json")
    simulator_args.add_argument("--ui-simulator", action="store_true", help="打开界面字段演示网页（含扩展遥测）")
    parser.add_argument("--no-browser", action="store_true", help="启动模拟服务时只打印网页地址")
    simulator_args.add_argument('--wire-demo', action='store_true', help='本机 V1.1 字节流演示')
    simulator_args.add_argument('--tcp', metavar='HOST:PORT', help='连接艇端 TCP 字节流')
    simulator_args.add_argument('--serial', metavar='PORT', help='连接艇端串口，例如 COM3')
    parser.add_argument('--baud', type=int, default=115200, help='串口波特率，默认 115200 8N1')
    parser.add_argument('--profile', metavar='JSON', help='定标 JSON，raw 直读十进制，bench 使用演示定标')
    parser.add_argument('--axes', metavar='X1,Y1,X2,Y2', help='本次发送使用的四轴原始值，0～255')
    parser.add_argument('--reply-frames', type=int, default=DEFAULT_REPLY_FRAMES, metavar='N',
                        help=f'V1.1 上位机等待回报的有效 EB 92 帧数，默认 {DEFAULT_REPLY_FRAMES}')
    parser.add_argument('--reply-idle-ms', type=int, default=DEFAULT_REPLY_IDLE_MS, metavar='MS',
                        help=f'V1.1 上位机的回报停传超时毫秒数，默认 {DEFAULT_REPLY_IDLE_MS}')
    args = parser.parse_args()
    if args.reply_frames < 1 or args.reply_idle_ms < 1:
        parser.error('--reply-frames 和 --reply-idle-ms 必须为正整数')
    tcp = None
    try:
        if args.tcp:
            host, port = args.tcp.rsplit(':', 1)
            if not host or not 1 <= int(port) <= 65535:
                raise ValueError('TCP 地址或端口无效')
            tcp = host.strip('[]'), int(port)
        from hmi.protocol.frame_encoder import octets
        from hmi.protocol.parameters import Profile
        axes = octets(tuple(int(v, 0) for v in args.axes.split(',')), 4, '摇杆轴') if args.axes else None
        local_boat = args.simulator or args.wire_demo
        if args.profile == 'bench' or (args.wire_demo and not args.profile):
            from hmi.simulation.wire_boat import demo_profile
            profile = demo_profile()
        elif args.profile == 'raw':
            profile = Profile(direct_counts=True)
        elif args.simulator and not args.profile:
            from hmi.simulation.wire_boat import simulator_profile
            profile = simulator_profile(Path(__file__).resolve().with_name('telemetry-direct.json'))
        else:
            profile = Profile.load(args.profile)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    if sys.platform == "win32":
        from hmi.ui import windows_taskbar

        windows_taskbar.set_process_id()
    app = QApplication(sys.argv[:1])
    app.setApplicationDisplayName("惊鲨")
    app.setWindowIcon(project_icon())
    state = ConsoleState(app)
    names = tuple(SCREENS) if args.screen == "all" else ("first", "second") if args.screen == "overview" else (args.screen,)
    server = None
    device = None
    stream = None
    if tcp or args.serial or local_boat:
        device = state.wire_device = WireDevice(
            state, profile=profile, axes=axes, reply_frames=args.reply_frames, timeout_ms=args.reply_idle_ms,
            source='模拟' if local_boat or args.profile == 'bench' else '真实',
        )
        if local_boat:
            from hmi.simulation.wire_bench import WireBench
            stream = WireBench(device)
        else:
            from hmi.transport.qt_stream import QtStream
            stream = QtStream(device, tcp=tcp, serial=args.serial, baud=args.baud)
    if args.ui_simulator or args.buoyancy_simulator:
        from hmi.simulation.tuning_device import SimulatedTuningDevice

        device = SimulatedTuningDevice(state, state=state)
    if args.simulator or args.ui_simulator:
        from hmi.simulation.web_device import Simulator, start_server

        if args.simulator:
            from hmi.simulation.wire_web import WireWebDevice
            simulator = Simulator(state, WireWebDevice(stream), wire_boat=stream.boat)
        else:
            simulator = Simulator(state, device)
        server, simulator_url = start_server(simulator)
    windows = create_windows(app, state, device, names)
    if args.buoyancy_simulator:
        from hmi.ui.screens.buoyancy_simulator import BuoyancySimulator

        simulator = BuoyancySimulator(state, telemetry=device.telemetry)
        windows.append(simulator)
    if sys.platform == "win32" and app.platformName() == "windows":
        executable = [sys.executable]
        if not getattr(sys, "frozen", False):
            executable.append(str(Path(__file__).resolve()))
        command = list2cmdline([*executable, *sys.argv[1:]])
        for window in windows:
            window.taskbar_identity = windows_taskbar.TaskbarWindow(
                window, command, PROJECT_ICON, app.applicationDisplayName()
            )
    for window in windows:
        window.show()
    if server is not None:
        print(f"模拟设备网页  {simulator_url}", flush=True)
        if not args.no_browser:
            QDesktopServices.openUrl(QUrl(simulator_url))
    if stream is not None:
        stream.open()
    try:
        return app.exec()
    finally:
        if stream is not None:
            stream.close()
        if server is not None:
            server.shutdown()
            server.server_close()
        # 在 QApplication 和渲染后端仍然有效时释放各屏窗口（含地图的 Chromium 页面）。
        for window in windows:
            window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


if __name__ == "__main__":
    sys.exit(main())
