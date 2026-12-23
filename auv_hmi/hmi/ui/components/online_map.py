"""可选的高德地图。Qt 业务代码保存原始坐标，JS 对 WGS84 点做显示转换。"""

import json
from pathlib import Path
import sys
from urllib.parse import urlencode

from PySide6.QtCore import QCoreApplication, QFile, QIODevice, QObject, QProcess, QTimer, QUrl, Signal, Slot
from PySide6.QtWebChannel import QWebChannel

from hmi.ui.components.amap_config import read_map_config
from hmi.ui.components.mission_map_viewport import (
    EXPANDED_SCALE, HOME_CENTER, HOME_LONGITUDE_SPAN, LEG_FONT_STOPS, MARKER_STATE_PRIORITY,
)


LOAD_TIMEOUT_MS = 30_000
SATELLITE_RETRY_MS = 10_000
CONNECTED_STATUS = "高德地图已连接 · 拾点为 GCJ-02"


class MapBridge(QObject):
    basemap = Signal(str, str)

    @Slot(str, str)
    def baseChanged(self, mode, message):
        self.basemap.emit(mode, message)

    ready = Signal()
    failed = Signal(str)
    coordinates_picked = Signal(float, float, bool)
    waypoint_clicked = Signal(str, int)
    search_feedback = Signal(str)

    @Slot(str)
    def searchFinished(self, text):
        self.search_feedback.emit(text)

    @Slot()
    def mapReady(self):
        self.ready.emit()

    @Slot(str)
    def mapFailed(self, message):
        self.failed.emit(message)

    @Slot(float, float, bool)
    def pick(self, longitude, latitude, draft_only=False):
        self.coordinates_picked.emit(longitude, latitude, draft_only)

    @Slot(str, int)
    def select(self, route_id, index):
        self.waypoint_clicked.emit(route_id, index)


class OnlineMap(QObject):
    base_changed = Signal(str)
    search_feedback = Signal(str)

    def __init__(self, viewport, offline, status, pick, select, parent):
        super().__init__(parent)
        self.viewport = viewport
        self.offline = offline
        self.status = status
        self.pick = pick
        self.select = select
        self.view = None
        self.probe = None
        self._config = None
        self.engine_ready = False
        self.display_online = False
        self.loaded = False
        self.active_base = None
        self.routes = [], "", -1
        self.expanded = False
        self.base = 'satellite'
        self.nav = dict(segments=[], position=None, heading=None)
        self.target_lines = []
        self.pending_search = None
        self.retried_satellite = False
        self.base_notice = ""
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self._load_timeout)
        QCoreApplication.instance().aboutToQuit.connect(self._drop_view)

    def show(self):
        config = read_map_config()
        if config.missing:
            self._failed(f"高德地图未配置 · 缺少{config.missing}")
            return
        if self._config is not None and config != self._config:
            self._drop_view()
        if self.loaded and self.view is not None:
            self._show_loaded()
            return
        if self.timer.isActive():
            return
        self._config = config
        if self.engine_ready:
            self._load(config)
        else:
            self._check_engine(config)

    def _load_timeout(self):
        if self.view is not None and self.base == self.active_base == 'satellite':
            if not self.retried_satellite:
                self.retried_satellite = True
                self.status("卫星影像加载较慢，正在重试图块…")
                self.timer.start(LOAD_TIMEOUT_MS - SATELLITE_RETRY_MS)
                self.view.page().runJavaScript("window.consoleMap.retrySatellite(true)")
            else:
                self.set_base('standard', notice="卫星影像加载失败，已切换标准底图。可点击「卫星」重试。")
        else:
            reason = "标准底图加载超时" if self.active_base == 'standard' else "高德地图加载超时"
            self._failed(reason)

    def _show_loaded(self):
        self.display_online = True
        self.viewport.setCurrentWidget(self.view)
        self.status(self.base_notice or CONNECTED_STATUS)
        self._call("setExpanded", self.expanded)
        self._call("setRoutes", *self.routes)
        self._call("setBase", self.base)
        self._call("setNavigation", self.nav)
        self._call("setTargetLines", self.target_lines)
        if self.pending_search is not None:
            keyword, self.pending_search = self.pending_search, None
            self.search_place(keyword)

    def search_place(self, keyword):
        if self.display_online:
            self.search_feedback.emit(f"正在搜索「{keyword}」…")
            self._call("searchPlace", keyword)
        else:
            self.pending_search = keyword
            self.search_feedback.emit("正在连接地图，连接后将定位地名…")
            self.show()

    def _search_finished(self, text):
        if self.display_online and self.sender() is self.bridge:
            self.search_feedback.emit(text)

    def clear_search(self):
        self.pending_search = None
        self._call("clearSearch")

    def _check_engine(self, config):
        # 部分受限 Windows 会话在初始化 Chromium 时会直接退出。
        # 先在子进程检查，失败时主程序仍可编辑离线航线。
        probe = QProcess(self)
        self.probe = probe
        self.status("正在检查地图组件…")
        self.timer.start(LOAD_TIMEOUT_MS)

        def complete(code, status):
            if self.probe is not probe:
                return
            self.probe = None
            self.timer.stop()
            probe.deleteLater()
            if code or status != QProcess.ExitStatus.NormalExit:
                self._failed("当前 Windows 会话无法启动 Qt WebEngine")
                return
            self.engine_ready = True
            self._load(config)

        def error(reason):
            if self.probe is probe and reason == QProcess.ProcessError.FailedToStart:
                self._failed("无法启动地图组件检查")

        probe.finished.connect(complete)
        probe.errorOccurred.connect(error)
        probe.start(sys.executable, ["-c", (
            "from PySide6.QtWidgets import QApplication; "
            "from PySide6.QtWebEngineWidgets import QWebEngineView; "
            "app = QApplication([]); view = QWebEngineView(); view.page()"
        )])

    def _load(self, config):
        try:
            from PySide6.QtWebEngineWidgets import QWebEngineView
            from PySide6.QtWebEngineCore import QWebEnginePage

            class MapPage(QWebEnginePage):
                # SDK 控制台消息可能携带请求地址。只展示可操作的错误类型。
                def javaScriptConsoleMessage(page, level, message, line, source):
                    for code in ("INVALID_USER_KEY", "USERKEY_PLAT_NOMATCH", "INVALID_USER_SCODE",
                                 "INVALID_USER_DOMAIN", "INVALID_USER_SIGNATURE", "USER_DAILY_QUERY_OVER_LIMIT"):
                        if code in message and not self.loaded and self.view is not None and self.view.page() is page:
                            QTimer.singleShot(0, page, lambda c=code: self._failed(f"高德鉴权或配额错误 {c}"))
                            break

            self.view = QWebEngineView(self.viewport)
            self.view.setPage(MapPage(self.view))
            self.viewport.addWidget(self.view)
            self.viewport.setCurrentWidget(self.view)
            self.channel = QWebChannel(self.view)
            self.bridge = MapBridge(self.channel)
            self.channel.registerObject("mapBridge", self.bridge)
            self.view.page().setWebChannel(self.channel)
            self.bridge.basemap.connect(self._basemap_report)
            self.bridge.ready.connect(self._ready)
            self.bridge.failed.connect(self._bridge_failed)
            self.bridge.coordinates_picked.connect(lambda x, y, draft_only: self.pick(x, y, "GCJ-02", draft_only))
            self.bridge.waypoint_clicked.connect(self.select)
            self.bridge.search_feedback.connect(self._search_finished)
            self.view.loadFinished.connect(self._page_loaded)
            self.view.renderProcessTerminated.connect(self._render_terminated)

            webchannel = QFile(":/qtwebchannel/qwebchannel.js")
            if not webchannel.open(QIODevice.OpenModeFlag.ReadOnly):
                raise OSError("无法加载 Qt WebChannel")
            security = ({"serviceHost": config.service_host} if config.service_host
                        else {"securityJsCode": config.security_code})
            settings = {"security": security, "base": self.base, "center": HOME_CENTER, "longitudeSpan": HOME_LONGITUDE_SPAN,
                        "legFontStops": LEG_FONT_STOPS, "markerStatePriority": MARKER_STATE_PRIORITY,
                        "expandedScale": EXPANDED_SCALE, "apiUrl": "https://webapi.amap.com/maps?" +
                        urlencode({"v": "2.0", "key": config.key, "callback": "onAmapReady"})}
            html = Path(__file__).with_name("online_map.html").read_text(encoding="utf-8")
            html = html.replace("/* WEB_CHANNEL */", bytes(webchannel.readAll()).decode("utf-8"))
            html = html.replace("/* SETTINGS */", json.dumps(settings).replace("<", "\\u003c"))
            origin = QUrl(config.origin or "https://localhost/")
            if origin.scheme() != "https" or not origin.host():
                raise ValueError("AUV_HMI_AMAP_ORIGIN 应为 HTTPS 来源地址")
            self.status("正在连接高德地图…")
            self.timer.start(LOAD_TIMEOUT_MS)
            self.view.setHtml(html, origin)
        except (ImportError, OSError, ValueError) as error:
            self._failed(str(error))

    def hide(self):
        self.display_online = False
        if self.timer.isActive():
            self._drop_view()
        self.viewport.setCurrentWidget(self.offline)

    def _drop_view(self):
        self._config = None
        self.retried_satellite = False
        self.base_notice = ""
        self.display_online = False
        self.timer.stop()
        if self.probe is not None:
            probe, self.probe = self.probe, None
            if probe.state() != QProcess.ProcessState.NotRunning:
                probe.finished.connect(lambda *_: probe.deleteLater())
                probe.kill()
            else:
                probe.deleteLater()
        self.loaded = False
        self.active_base = None
        if self.view is not None:
            self.viewport.setCurrentWidget(self.offline)
            self.viewport.removeWidget(self.view)
            self.view.deleteLater()
            self.view = None

    def _page_loaded(self, success):
        if self.sender() is self.view and not success:
            self._failed("高德地图页面加载失败")

    def _render_terminated(self, *_):
        if self.sender() is self.view:
            self._failed("高德地图渲染进程已停止")

    def _bridge_failed(self, message):
        if self.view is not None and self.sender() is self.bridge:
            self._failed(message)

    def _failed(self, message):
        self.pending_search = None
        self._drop_view()
        self.hide()
        self.base_changed.emit("offline")
        self.status(f"{message}，当前为离线示意图")

    def _ready(self):
        if self.loaded or self.view is None or self.sender() is not self.bridge:
            return
        self.timer.stop()
        self.loaded = True
        self._show_loaded()

    def set_routes(self, scene, active, selected):
        self.routes = scene, active, selected
        self._call("setRoutes", *self.routes)

    def set_navigation(self, navigation):
        self.nav = navigation
        self._call('setNavigation', navigation)

    def set_target_lines(self, lines):
        # Computed once per geometry change, independently of the live telemetry rate.
        if self.target_lines is not lines:
            self.target_lines = lines
            self._call('setTargetLines', lines)

    def set_base(self, mode, *, notice=''):
        if mode not in ('standard', 'satellite'):
            return
        self.base = mode
        self.base_notice = notice
        if self.display_online:
            if self.active_base == mode:
                self.base_changed.emit(mode)
            self._call('setBase', mode, self.active_base == mode)
        elif self.view is not None and self.active_base is not None:
            # The SDK is running, even while the first set of tiles is incomplete.
            retry = self.active_base == mode
            if not retry:
                self.timer.start(LOAD_TIMEOUT_MS)
            self.view.page().runJavaScript(f"window.consoleMap.setBase({json.dumps(mode)}, {json.dumps(retry)})")
        else:
            self.show()

    def _basemap_report(self, mode, message):
        # A delayed tile report must not supersede a newer selection from the toolbar.
        if self.view is None or self.sender() is not self.bridge:
            return
        if mode != self.base:
            if self.active_base is None and not self.loaded:
                # A toolbar click may have overtaken the SDK bootstrap settings.
                self.view.page().runJavaScript(f"window.consoleMap.setBase({json.dumps(self.base)})")
            return
        if not self.loaded and self.active_base != mode:
            self.retried_satellite = False
            self.timer.start(SATELLITE_RETRY_MS if mode == 'satellite' else LOAD_TIMEOUT_MS)
        self.active_base = mode
        self.base_changed.emit(mode)
        if message:
            self.status(message)
        elif self.loaded or self.base_notice:
            self.status(self.base_notice or CONNECTED_STATUS)

    def set_expanded(self, expanded):
        self.expanded = expanded
        self._call("setExpanded", expanded)

    def _call(self, name, *args):
        if self.display_online and self.view is not None:
            arguments = ','.join(json.dumps(arg, allow_nan=False) for arg in args)
            self.view.page().runJavaScript(f"window.consoleMap.{name}({arguments})")

    def scale(self, factor):
        if self.display_online:
            self._call("scale", factor)
        else:
            self.offline.scale_view(factor)
