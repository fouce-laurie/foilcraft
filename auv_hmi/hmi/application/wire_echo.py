"""Match telemetry-3 to submitted PC frames on one connection; 00H is nonterminal."""

from dataclasses import dataclass
from datetime import datetime

from hmi.protocol.frame_encoder import COMBO_CODES
from hmi.protocol.parameters import config_readback


def code_text(code):
    return '-' if code is None else f'{code:02X}H'


@dataclass(eq=False)
class WireExchange:
    title: str
    time: str
    sent_code: int
    params: bytes
    echo_code: int | None = None
    status: str = '等待回包'
    detail: str = ''
    response_failed: bool | None = None
    waiting: bool = True


class EchoLedger:
    """Record exchanges and match only the current in-flight command."""
    def __init__(self, publish, limit=80):
        self.publish = publish
        self.limit = limit
        self.rows = []
        self.previous = None

    def sent(self, title, code, params):
        row = WireExchange(title, datetime.now().strftime('%H:%M:%S'), code, bytes(params))
        self.rows.append(row)
        if len(self.rows) > self.limit:
            self.rows.pop(0)
        self.publish(row, '已发送', '')
        return row

    def update(self, row, code, status, detail=''):
        if (row.echo_code, row.status, row.detail) != (code, status, detail):
            row.echo_code, row.status, row.detail = code, status, detail
            self.publish(row, '已发送', status)

    def receive(self, code, params, active):
        signature = (code, params if code in COMBO_CODES else b'')
        repeated = signature == self.previous
        self.previous = signature
        if active is None or not active.waiting:
            return None
        if code == 0:
            self.update(active, 0, '等待回报', '收到 B04=00H，继续等待对应功能码')
            return None
        if active.sent_code != code:
            if not repeated:
                self.update(active, code, '等待对应回报码', f'实际 B04={code:02X}H，等待 {active.sent_code:02X}H')
            return None
        detail = '开关功能码一致'
        if code in COMBO_CODES:
            if active.params == params:
                detail = '组合参数 31 字节一致'
            elif config_readback(code, active.params, params) == params:
                detail = '已返回所查询的配置值'
            else:
                diff = [f'P{i} (上行 B{i+9:02}/回报 B{i+4:02}) {a:02X}→{b:02X}'
                        for i, (a, b) in enumerate(zip(active.params, params, strict=True), 1) if a != b]
                self.update(active, code, '已响应 · 参数不一致', '，'.join(diff))
                return None
        if repeated:
            self.update(active, code, '回报归属待定', 'EB 92 持续上报相同回报码和参数，等待新回报')
            return None
        active.waiting = False
        active.response_failed = False
        self.update(active, code, '已响应', detail)
        return active

    def timeout(self, row, detail):
        if row.waiting:
            row.waiting = False
            row.response_failed = True
            self.update(row, row.echo_code, '收不到回报', detail)

    def disconnect(self):
        for row in self.rows:
            if row.waiting:
                row.waiting = False
                self.update(row, row.echo_code, '连接已断开', '此连接的回报等待已结束')
        self.rows.clear()
        self.previous = None
