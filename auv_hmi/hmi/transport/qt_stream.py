"""One ordered, remote-only TCP or serial stream for V1.1. All I/O lives on the Qt thread."""

from PySide6.QtCore import QIODevice, QObject, QTimer
from PySide6.QtNetwork import QTcpSocket


class QtStream(QObject):
    def __init__(self, device, *, tcp=None, serial=None, baud=115200):
        super().__init__(device)
        self.device, self.tcp, self.serial, self.baud = device, tcp, serial, baud
        self.io = None
        self.closed = False
        self.label = f'TCP {tcp[0]}:{tcp[1]}' if tcp else f'{serial} · {baud}'
        self.retry = QTimer(self, singleShot=True, interval=2000)
        self.retry.timeout.connect(self.open)
        device.connection_lost.connect(self._session_ended)

    def _session_ended(self):
        if self.io is not None and self.device.writer is None:
            self._drop(self.io, '连接已关闭')

    def open(self):
        if self.closed or self.io is not None:
            return
        self.device.set_status(self.label + ' · 连接中')
        if self.tcp:
            io = self.io = QTcpSocket(self)
            io.setReadBufferSize(65536)
            io.connected.connect(lambda: self._ready(io))
            io.disconnected.connect(lambda: self._drop(io, '连接已断开'))
            io.errorOccurred.connect(lambda _error: self._drop(io, io.errorString()))
            io.readyRead.connect(lambda: self._read(io))
            io.connectToHost(*self.tcp)
        else:
            from PySide6.QtSerialPort import QSerialPort
            io = self.io = QSerialPort(self)
            io.setPortName(self.serial)
            io.setBaudRate(self.baud)
            io.setReadBufferSize(65536)
            io.errorOccurred.connect(lambda err: self._drop(io, io.errorString()) if err != QSerialPort.NoError else None)
            io.readyRead.connect(lambda: self._read(io))
            if io.open(QIODevice.OpenModeFlag.ReadWrite):
                self._ready(io)
            else:
                self._drop(io, io.errorString())

    def _ready(self, io):
        if self.io is io:
            self.device.attach(self.label, io.write)
            self._read(io)

    def _read(self, io):
        while self.io is io and io.bytesAvailable() and self.device.writer is not None:
            chunk = bytes(io.read(4096))
            if not chunk:
                break
            self.device.feed(chunk)

    def _drop(self, io, reason):
        if self.io is not io:
            return
        self.io = None
        io.blockSignals(True)
        io.close()
        io.deleteLater()
        self.device.detach(reason)
        if not self.closed:
            self.retry.start()

    def close(self):
        self.closed = True
        self.retry.stop()
        if self.io is not None:
            self._drop(self.io, '已关闭')
