"""第一屏录屏按钮、FFmpeg 后台进程和会话目录管理。"""

from datetime import datetime
import os
from pathlib import Path
import shutil
from uuid import uuid4

from PySide6.QtCore import QEvent, QObject, QProcess, QTimer, Signal, Slot
from PySide6.QtWidgets import QMessageBox

from hmi.application.recording_journal import RecordingJournal
from hmi.ui.components.action_highlight import set_action_highlight


class DesktopRecording(QObject):
    journal_done = Signal(str)

    def __init__(self, window, button, state, output_root, report=None):
        super().__init__(window)
        self.window = window
        self.button = button
        self.output_root = Path(output_root)
        self.report = report
        self.phase = "idle"
        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self._read_progress)
        self.process.readyReadStandardError.connect(self._read_error)
        self.process.errorOccurred.connect(self._process_error)
        self.process.finished.connect(self._process_finished)
        self.timer = QTimer(self, singleShot=True)
        self.timer.timeout.connect(self._process_timeout)
        self.journal_done.connect(self._finish_directory)
        self.button.clicked.connect(self.toggle)
        state.communication.connect(self._record_event)

    def eventFilter(self, watched, event):
        if watched is self.window and event.type() == QEvent.Type.Close and self.phase != "idle":
            self.close_requested = True
            event.ignore()
            if self.phase in ("starting", "recording"):
                self.stop()
            return True
        return super().eventFilter(watched, event)

    def toggle(self):
        if self.phase == "idle":
            self.start()
        elif self.phase in ("starting", "recording"):
            self.stop()

    def capture_input(self):
        # gdigrab 的 desktop 输入读取整个 Windows 虚拟桌面，包括坐标为负的显示器。
        return ["-f", "gdigrab", "-framerate", "15", "-i", "desktop"]

    def start(self):
        configured = os.environ.get("AUV_HMI_FFMPEG")
        executable = configured or shutil.which("ffmpeg")
        if not executable:
            QMessageBox.warning(self.window, "数据记录", "找不到 FFmpeg，请将其加入 PATH 或配置 AUV_HMI_FFMPEG。")
            return
        try:
            self.staging = self.output_root / f".recording-{uuid4().hex}"
            self.staging.mkdir(parents=True)
        except OSError as error:
            QMessageBox.warning(self.window, "数据记录", f"无法创建记录目录：{error}")
            return
        self.failure = ""
        self.stderr = ""
        self.progress = ""
        self.has_frames = False
        self.close_requested = False
        self.ended = None
        self.phase = "starting"
        self.journal = RecordingJournal(self.staging, self.journal_done.emit)
        self.window.installEventFilter(self)
        self.button.setText("取消启动")
        self.timer.start(12000)
        self.process.start(executable, [
            "-hide_banner", "-loglevel", "error", "-nostats", "-progress", "pipe:1",
            *self.capture_input(), "-an", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "21",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            str(self.staging / "录屏.mp4"),
        ])

    def _read_progress(self):
        self.progress += bytes(self.process.readAllStandardOutput()).decode("utf-8", errors="replace")
        lines = self.progress.split("\n")
        self.progress = lines.pop()
        for line in lines:
            name, _, value = line.partition("=")
            if name == "frame" and value.strip().isdigit() and int(value) > 0:
                self.has_frames = True
                if self.phase == "starting":
                    self.phase = "recording"
                    self.timer.stop()
                    self.button.setText("结束数据记录")
                    set_action_highlight(self.button, True)

    def _read_error(self):
        chunk = bytes(self.process.readAllStandardError()).decode("utf-8", errors="replace")
        self.stderr = (self.stderr + chunk)[-2500:]

    @Slot(object)
    def _record_event(self, event):
        if self.phase in ("starting", "recording"):
            self.journal.append(event)

    def stop(self):
        self.ended = datetime.now()
        if self.phase == "starting":
            self.failure = "已取消录屏启动"
        self.phase = "stopping"
        self.button.setEnabled(False)
        self.button.setText("正在保存…")
        # q 让 MP4 封装完成，关闭窗口也等待这个步骤。
        self.process.write(b"q\n")
        self.timer.start(15000)

    def _process_timeout(self):
        self.failure = "屏幕捕获启动超时" if self.phase == "starting" else "录屏编码结束超时"
        self.process.kill()

    def _process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self.failure = self.failure or f"无法启动屏幕捕获：{self.process.errorString()}"
            self._finish_journal()

    def _process_finished(self, code, status):
        self._read_progress()
        self._read_error()
        if code or status != QProcess.ExitStatus.NormalExit:
            self.failure = self.failure or self.stderr.strip() or f"录屏编码提前结束（{code}）"
        elif not self.has_frames:
            self.failure = self.failure or "屏幕捕获没有产生画面"
        elif self.phase != "stopping":
            self.failure = "屏幕捕获意外结束"
        self._finish_journal()

    def _finish_journal(self):
        if self.phase == "finalizing":
            return
        self.timer.stop()
        self.ended = self.ended or datetime.now()
        self.phase = "finalizing"
        self.button.setEnabled(False)
        self.button.setText("正在保存…")
        self.journal.finish()

    @Slot(str)
    def _finish_directory(self, journal_error):
        stamp = self.ended.strftime("%Y-%m-%d_%H-%M-%S")
        folder = self.output_root / stamp
        suffix = 2
        while folder.exists():
            folder = self.output_root / f"{stamp}_{suffix}"
            suffix += 1
        errors = [error for error in (self.failure, journal_error) if error]
        try:
            self.staging.rename(folder)
        except OSError as error:
            errors.append(f"无法归档记录目录：{error}")
            folder = self.staging
        self.phase = "idle"
        self.window.removeEventFilter(self)
        self.button.setEnabled(True)
        self.button.setText("开始数据记录")
        set_action_highlight(self.button, False)
        self.button.setToolTip(f"上次记录目录：{folder}")
        self.button.setStatusTip(self.button.toolTip())
        if errors:
            QMessageBox.warning(self.window, "数据记录", "\n".join([*errors, f"已写入的文件保存在：{folder}"]))
        elif self.report:
            self.report(f"数据记录已保存 · {folder.name}")
        if self.close_requested:
            self.window.close()
