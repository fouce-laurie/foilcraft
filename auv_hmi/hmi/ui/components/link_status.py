"""总览屏和地图屏共用的通信链路状态显示。"""

from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QLabel
from shiboken6 import isValid


class LinkStatus(QObject):
    LINKS = {"satellite": ("卫星通信", "Satellite"), "lora": ("LoRa 通信", "Lora"), "fiber": ("光纤通信", "Fiber")}
    STATUS_TEXT = {"unused": "未使用", "online": "已连接", "waiting": "等待", "error": "异常", "offline": "未连接"}

    SUMMARY_SEVERITY = {"unused": "unknown", "online": "normal", "waiting": "pending", "error": "fault", "offline": "unknown"}

    def __init__(self, window, state, *, show_summary=False):
        super().__init__(window)
        self.state = state
        self.labels = {}
        self.displayed = {}
        for link, (name, widget_suffix) in self.LINKS.items():
            header = window.findChild(QLabel, f"lblHeader{widget_suffix}Link")
            if header is None:
                continue
            glow = QGraphicsDropShadowEffect(header)
            glow.setOffset(0, 0)
            glow.setBlurRadius(10)
            glow.setColor(QColor(52, 222, 255, 220))
            glow.setEnabled(False)
            header.setGraphicsEffect(glow)
            summary = window.findChild(QLabel, f"lblStatus{widget_suffix}Link") if show_summary else None
            self.labels[link] = name, header, summary
            status, source = state.links.get(link, ("offline", "")) if state is not None else ("offline", "")
            self.update_link(link, status, source)
        if state is not None:
            state.link_changed.connect(self.update_link)

    @Slot(str, str, str)
    def update_link(self, link, status, source):
        if link not in self.labels:
            return
        name, header, summary = self.labels[link]
        # A disconnect can be delivered between window.deleteLater() and Qt releasing this receiver.
        if not isValid(header):
            return
        status = status if status in self.STATUS_TEXT else "offline"
        primary = (status == "online" and self.state is not None
                   and self.state.overview.get("primary_link") == link)
        appearance = (status, source, primary)
        if self.displayed.get(link) == appearance:
            return
        self.displayed[link] = appearance
        suffix = f" · {source}" if source and source != "真实" else ""
        text = self.STATUS_TEXT[status] + suffix
        caption = "主链路" if primary else self.STATUS_TEXT[status]
        header.setProperty("primaryLink", primary)
        header.graphicsEffect().setEnabled(primary)
        header.setToolTip(f"{name} {text}" + (" · 当前主链路" if primary else ""))
        self._set_status(header, status, f"{name} {caption}{suffix}")
        if summary is not None and isValid(summary):
            summary.set_status(text, self.SUMMARY_SEVERITY[status])

    @staticmethod
    def _set_status(label, status, text):
        label.setText(text)
        label.setProperty("linkState", status)
        label.style().unpolish(label)
        label.style().polish(label)
