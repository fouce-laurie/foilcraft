"""Qt loopback transport between the desktop host and the byte-oriented simulated boat."""

from PySide6.QtCore import QObject, QTimer

from hmi.protocol.frame_encoder import encode_telemetry as telemetry_bytes
from .wire_boat import DEMO_PATH, PERIOD_MS, WireBoat, demo_profile


class WireBench(QObject):
    def __init__(self, device):
        super().__init__(device)
        self.device = device
        self.boat = WireBoat(device.profile)
        self.data = self.boat.data  # Raw B04–B62 blocks for existing bench probes.
        self.timer = QTimer(self, interval=PERIOD_MS)
        self.timer.timeout.connect(self.cycle)
        self.frame_panel = None

    @property
    def connected(self):
        return self.device.writer is not None

    def use_frame_panel(self, panel):
        self.frame_panel = panel
        if self.timer.isActive():
            self.timer.stop()
            panel.open()

    def send_packet(self, packet):
        self.device.feed(packet)
        return True

    def open(self):
        self.boat.reset_link()
        self.device.attach('本机协议模拟', self.write)
        if self.frame_panel is not None:
            self.frame_panel.open()
        else:
            self.cycle()
            self.timer.start()

    def close(self):
        self.timer.stop()
        if self.frame_panel is not None:
            self.frame_panel.suspend()
        self.device.detach('模拟已关闭')
        self.boat.reset_link()

    def cycle(self):
        self.device.feed(b''.join(self.boat.frames()))

    def write(self, raw):
        stream = self.boat.stream
        before = stream.crc_errors, stream.format_errors
        errors = self.boat.receive(raw)
        if errors or before != (stream.crc_errors, stream.format_errors):
            self.device.state.record_communication('接收', self.device.link, self.device.source, '模拟艇拒收遥控',
                                                   {'CRC错误': stream.crc_errors, '格式错误': stream.format_errors,
                                                    '参数错误': errors})
        return len(raw)
