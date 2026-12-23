"""Local browser simulator. HTTP threads hand work to Qt's application thread."""

from collections import deque
from concurrent.futures import Future, TimeoutError
from contextlib import suppress
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from secrets import compare_digest, token_urlsafe
from threading import Thread

from PySide6.QtCore import QObject, Qt, Signal, Slot

from hmi.simulation.device_telemetry import SOURCE
from hmi.simulation.fields import page_schema


WEB = Path(__file__).with_name("web")
MAX_BODY = 32 * 1024


class Simulator(QObject):
    requested = Signal(object, object)

    def __init__(self, state, device, *, wire_boat=None):
        super().__init__(state)
        self.state = state
        self.device = device
        self.wire_boat = wire_boat
        self.schema = page_schema(device.telemetry.groups, device.commands)
        self.frames = None
        if wire_boat is not None:
            from .frame_panel import FramePanel
            self.frames = FramePanel(device.telemetry.bench)
            self.schema.update(wire=True, modes=list(wire_boat.profile.modes.values()),
                               frames=list(self.frames.schema.values()), pathBase=self.frames.base,
                               hasPath=bool(wire_boat.path_pages))
        self.events = deque(maxlen=80)
        self.event_revision = 0
        state.communication.connect(self._record_event)
        self.requested.connect(self._handle, Qt.ConnectionType.QueuedConnection)

    @Slot(object)
    def _record_event(self, event):
        if event["来源"] == SOURCE:
            self.events.appendleft(event)
            self.event_revision += 1

    @Slot(object, object)
    def _handle(self, request, future):
        if not future.set_running_or_notify_cancel():
            return
        try:
            future.set_result(self.dispatch(request))
        except Exception as error:
            future.set_exception(error)

    def dispatch(self, request):
        if not isinstance(request, dict):
            raise ValueError("需要 JSON 对象")
        action = request.get("action")
        if action == 'frame' and self.frames is not None:
            return self.frames.operate(request)
        if action == "overview":
            result = {"parameters": self.device.parameter_snapshot(), "telemetry": dict(self.device.telemetry.values),
                      "mode": self.state.overview.get("mode"), "eventRevision": self.event_revision}
            if self.wire_boat is not None:
                boat = self.wire_boat
                last = boat.last_control
                checksum = f'{int.from_bytes(last.raw[40:42], "little"):04X}H' if last else None
                result['control'] = {'axes': boat.axes, 'counter': last.counter if last else None,
                                     'code': last.code if last else None, 'crc': checksum, 'crcErrors': boat.stream.crc_errors,
                                     'rejected': boat.stream.format_errors + boat.rejected}
                result['frames'] = {kind: self.frames.status(kind) for kind in self.frames.schema}
                result['peer'] = self.frames.bench.connected
            if request.get('history', True) and request.get('after') != self.event_revision:
                result['events'] = ([self.frames.describe_event(event) for event in self.events]
                                    if self.frames is not None else list(self.events))
            return result
        if action == "telemetry":
            interval = request.get("intervalMs")
            if interval is not None and (type(interval) is not int or interval not in (0, 1000, 2000, 5000, 10000)):
                raise ValueError("无效的周期发送间隔")
            period_s = None if interval is None else interval / 1000
            return self.device.telemetry.send(request.get("values", {}), request.get("repeat", ()), period_s=period_s)
        if self.wire_boat is not None and action in ('mission', 'mission_path', 'mission_guidance'):
            raise ValueError('协议模式通过 EB 91 和 EB 93 上报任务引导与路径')
        if action == "mission":
            frame = request.get('feedback')
            self.state.report_mission_execution(frame, SOURCE)
            return {'execution': self.state.mission.execution}
        if action in ('mission_path', 'mission_guidance'):
            if self.state.mission.guidance.source == '真实':
                raise ValueError('地图正在使用实艇引导遥测')
            report = request.get('feedback')
            if action == 'mission_path':
                self.state.report_mission_path(report, SOURCE)
            else:
                self.state.report_mission_guidance(report, SOURCE)
            return {'accepted': True}
        if action == "parameters":
            group, values = request.get("group"), request.get("values")
            if not isinstance(group, str):
                raise ValueError("未知组合指令")
            actual = self.device.set_simulated_parameters(group, values)
            return {"accepted": list(values), "values": actual}
        raise ValueError("无法识别请求")


def start_server(simulator):
    token = token_urlsafe(24)
    page = (WEB / "index.html").read_text(encoding="utf-8").replace("__SESSION_TOKEN__", token)
    assets = {
        "/": ("text/html", page.encode("utf-8")),
        "/style.css": ("text/css", (WEB / "style.css").read_bytes()),
        "/console.js": ("text/javascript", (WEB / "console.js").read_bytes()),
        "/frames.js": ("text/javascript", (WEB / "frames.js").read_bytes()),
        "/schema.json": ("application/json", json.dumps(simulator.schema, ensure_ascii=False).encode("utf-8")),
    }

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(4)
            super().setup()

        def log_message(self, *_args):
            pass

        def send_bytes(self, status, mime, data):
            self.send_response(status)
            self.send_header("Content-Type", f"{mime}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            with suppress(ConnectionError):
                self.wfile.write(data)

        def send_json(self, status, payload):
            self.send_bytes(status, "application/json", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

        def trusted_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.trusted_host():
                return self.send_json(403, {"error": "请使用终端里的本机地址"})
            asset = assets.get(self.path)
            if asset is None:
                return self.send_json(404, {"error": "页面不存在"})
            self.send_bytes(200, *asset)

        def do_POST(self):
            origin = self.headers.get("Origin")
            presented = self.headers.get("X-Simulator-Token", "").encode("utf-8")
            if (not self.trusted_host() or not compare_digest(presented, token.encode("ascii"))
                    or origin not in (None, f"http://127.0.0.1:{self.server.server_port}")):
                return self.send_json(403, {"error": "会话已失效，请刷新网页"})
            if self.path != "/api/session":
                return self.send_json(404, {"error": "接口不存在"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= MAX_BODY or self.headers.get_content_type() != "application/json":
                    raise ValueError("请求内容或长度无效")
                request = json.loads(self.rfile.read(length))
            except (ValueError, TimeoutError, RecursionError):
                return self.send_json(400, {"error": "请求格式无效"})
            future = Future()
            simulator.requested.emit(request, future)
            try:
                payload = future.result(timeout=3)
            except TimeoutError:
                future.cancel()
                return self.send_json(503, {"error": "上位机暂未响应"})
            except ValueError as error:
                return self.send_json(400, {"error": str(error)})
            except Exception:
                return self.send_json(500, {"error": "上位机未能处理模拟请求"})
            self.send_json(200, payload)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, name="simulator-http", daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/"
