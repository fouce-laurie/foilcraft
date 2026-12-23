"""Standalone TCP boat with the same per-frame browser controls as the local loopback."""

from functools import partial
import signal
import webbrowser

from PySide6.QtCore import QCoreApplication, QObject, QTimer
from PySide6.QtNetwork import QHostAddress, QTcpServer

from hmi.application.console_state import ConsoleState
from .web_device import Simulator, start_server
from .wire_boat import WireBoat
from .wire_web import WireWebDevice


class WebPeer(QObject):
    def __init__(self, state, profile):
        super().__init__(state)
        self.state, self.boat = state, WireBoat(profile)
        self.server = QTcpServer(self)
        self.server.newConnection.connect(self._accept)
        self.socket = self.frame_panel = None

    def listen(self, host, port):
        address = QHostAddress('127.0.0.1' if host == 'localhost' else host)
        if address.isNull() or not 0 <= port <= 65535:
            raise ValueError('请填写有效的 TCP 监听地址和端口')
        if not self.server.listen(address, port):
            raise OSError(self.server.errorString())

    @property
    def connected(self):
        return self.socket is not None

    def use_frame_panel(self, panel):
        self.frame_panel = panel

    def _accept(self):
        while self.server.hasPendingConnections():
            sock = self.server.nextPendingConnection()
            if self.connected:
                sock.abort()
                sock.deleteLater()
                continue
            self.socket = sock
            sock.disconnected.connect(partial(self._drop, sock))
            sock.readyRead.connect(partial(self._read, sock))
            self.boat.reset_link()
            self.frame_panel.open()
            self._read(sock)

    def _read(self, sock):
        if sock is self.socket:
            stream = self.boat.stream
            before = stream.crc_errors, stream.format_errors
            errors = self.boat.receive(bytes(sock.readAll()), on_frame=self._record_control)
            if errors or before != (stream.crc_errors, stream.format_errors):
                self.state.record_communication('接收', 'TCP', '模拟', '模拟艇拒收遥控',
                                                {'CRC错误': stream.crc_errors, '格式错误': stream.format_errors, '参数错误': errors})

    def _record_control(self, frame):
        self.state.record_communication('接收', 'TCP', '模拟', '遥控帧', frame.raw)

    def send_packet(self, packet):
        sock = self.socket
        if sock is None:
            return False
        if sock.write(packet) != len(packet):
            self._drop(sock)
            return False
        self.state.record_communication('发送', 'TCP', '模拟', f'遥测 EB {packet[1]:02X}', packet)
        return True

    def cycle(self):
        for kind in self.frame_panel.schema:
            self.frame_panel.send(kind)

    def _drop(self, sock):
        if self.socket is sock:
            self.socket = None
            self.frame_panel.suspend()
            sock.blockSignals(True)
            sock.abort()
            sock.deleteLater()

    def close(self):
        self.server.close()
        if self.socket is not None:
            self._drop(self.socket)


def run(host, port, profile, *, open_browser):
    app = QCoreApplication.instance() or QCoreApplication([])
    state = ConsoleState(app)
    peer = WebPeer(state, profile)
    simulator = Simulator(state, WireWebDevice(peer), wire_boat=peer.boat)
    peer.listen(host, port)
    http, url = start_server(simulator)
    previous = signal.signal(signal.SIGINT, lambda *_: app.quit())
    wake = QTimer(app, interval=250)  # Let Python dispatch Ctrl+C while waiting for the first connection.
    wake.timeout.connect(lambda: None)
    wake.start()
    try:
        print(f'模拟艇 TCP {peer.server.serverAddress().toString()}:{peer.server.serverPort()}\n模拟设备网页  {url}', flush=True)
        if open_browser:
            webbrowser.open(url)
        app.exec()
    finally:
        signal.signal(signal.SIGINT, previous)
        peer.close()
        http.shutdown()
        http.server_close()
