"""第二屏的设备回包和请求超时处理。设备适配器在界面线程交付回包。"""

from dataclasses import dataclass
from datetime import datetime

from PySide6.QtCore import QTimer


@dataclass(frozen=True)
class TuningReply:
    values: dict | None = None
    error: str = ""
    detail: str = ""
    echo_code: int | None = None


@dataclass(eq=False)
class CommandExchange:
    title: str
    time: str
    response_failed: bool | None = None
    sent_code: int | None = None
    echo_code: int | None = None


def request_reply(owner, send, complete, timeout_ms=3000, *, command_title=None, command_code=None, publish=None):
    """每条请求只处理一次结果，超时后的回包不再改动界面。

    实际写指令提供 command_title，设备接受发送后再建行，回报更新同一行。
    """
    timer = QTimer(owner)
    timer.setSingleShot(True)
    finished = False
    waiting_late = False
    exchange = None

    def mark_sent():
        nonlocal exchange
        if command_title and publish is not None and exchange is None:
            exchange = CommandExchange(command_title, datetime.now().strftime("%H:%M:%S"), sent_code=command_code)
            publish(exchange, "已发送", "")

    def echo_update(code):
        if not finished and exchange is not None:
            exchange.echo_code = code
            publish(exchange, "已发送", "无响应" if code == 0 else "等待对应回报码")

    def finish(reply, *, submitted=True):
        nonlocal finished, waiting_late
        received_code = getattr(reply, 'echo_code', None)
        if finished:
            if (waiting_late and exchange and received_code == exchange.sent_code
                    and received_code is not None and not reply.error):
                waiting_late = False
                exchange.echo_code = received_code
                exchange.response_failed = False
                publish(exchange, "已发送", "已响应")
            return False
        if submitted and received_code is not None:
            mark_sent()
            if exchange is not None:
                exchange.echo_code = received_code
                if received_code != exchange.sent_code:
                    publish(exchange, "已发送", "无响应" if received_code == 0 else "等待对应回报码")
                    return True
        finished = True
        timer.stop()
        timer.deleteLater()
        if submitted:
            # 有些设备适配器在 send 返回前同步交付回包。
            mark_sent()
        detail = complete(reply)
        if exchange is not None:
            # complete 可返回回包校验错误。保留设备原文，同时把结果交给日志着色。
            error = reply.error or detail
            exchange.response_failed = bool(error)
            status = "已响应" if received_code is not None else "已回报"
            if waiting_late and exchange.echo_code == 0:
                status = "无响应"
                exchange.response_failed = None
            else:
                status = error or status
            publish(exchange, "已发送", status)
        return True

    def timeout():
        nonlocal waiting_late
        waiting_late = True
        finish(TuningReply(error="等待回包超时"))

    def abandon():
        nonlocal finished
        finished = True

    finish.echo_update = echo_update
    timer.destroyed.connect(abandon)
    timer.timeout.connect(timeout)
    timer.start(timeout_ms)
    try:
        send(finish)
    except OSError as error:
        finish(TuningReply(error=str(error) or "发送失败"), submitted=False)
    else:
        if not finished:
            mark_sent()
