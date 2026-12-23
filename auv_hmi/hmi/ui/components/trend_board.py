"""Second screen trend board. Only telemetry and acknowledged setpoints enter the plots."""

from collections import deque
from math import cos, floor, isclose, radians
from time import monotonic

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget

from hmi.application.mission_telemetry import number
from hmi.ui.components.pid_outputs import PidOutputPanel
from hmi.ui.theme.color_config import INK
from hmi.ui.theme.typography import design_scale, text_font

PANELS = (
    ('north', '北向位置', 'm'),
    ('east', '东向位置', 'm'),
    ('depth', '航深', 'm'),
    ('pitch', '俯仰角', '°'),
    ('speed', '航速', 'm/s'),
    ('heading', '航向角', '°'),
    ('roll', '横滚角', '°'),
)
TARGETS = {
    'Depth': {'editDepthSetpoint': 'depth'},
    'Speed': {'editSpeedLongitudinal': 'speed'},
    'Heading': {'editHeadingSetpoint': 'heading'},
}
WINDOW = 32  # seconds of history visible. The clock itself never wraps.
VISIBLE_CARDS = 5
CARD_GAP = 4
DEFAULT_PERIOD_S = 1.0
PERIOD_TOLERANCE = 0.25


class TrendData(QObject):
    changed = Signal()

    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.origin = None
        self.samples = {key: deque(maxlen=8192) for key, _, _ in PANELS}
        self.targets = {key: deque(maxlen=1024) for fields in TARGETS.values() for key in fields.values()}
        self._elapsed = 0.0
        self._last_packet_at = None
        self._previous_gap = None
        self._last_valid = {}  # Channel -> (receipt time, source), until explicitly invalidated.
        # Display cached readings at t=0. Only a fresh packet can start acquisition.
        for key, value in self._values(state.overview, state.mission.position).items():
            self.samples[key].append((0.0, value))
        state.mission.fix_lost.connect(self._lose_fix)
        state.telemetry_sampled.connect(self._sample)

    def now(self):
        return self._elapsed

    def _lose_fix(self):
        self._last_valid.pop('north', None)
        self._last_valid.pop('east', None)

    def _values(self, frame, fix):
        values = {}
        for key, value in frame.items():
            if key in self.samples and key not in ('north', 'east'):
                if number(value):
                    values[key] = float(value)
                else:
                    self._last_valid.pop(key, None)
        if fix is not None:
            self.origin = self.origin or fix
            lon, lat = self.origin
            values['east'] = (fix[0] - lon) * 111319.49 * cos(radians(lat))
            values['north'] = (fix[1] - lat) * 111319.49
        return values

    def _sample(self, frame, fix, source, period_s):
        if period_s == 0:
            # Restarting one transmitter must leave another live transmitter's time intact.
            self._last_valid = {key: sample for key, sample in self._last_valid.items() if sample[1] != source}
            self._previous_gap = None
        values = self._values(frame, fix)
        reported_targets = {key: frame["target_" + key] for key in self.targets
                            if number(frame.get("target_" + key))}
        if not values and not reported_targets:
            return
        received = monotonic()
        last_valid = max((at for at, _ in self._last_valid.values()), default=None)
        if last_valid is not None:
            gap = received - self._last_packet_at
            age = received - last_valid
            if not period_s:
                # Untimed adapters normally report at 1 Hz or faster. Two similar
                # intervals establish a slower cadence without charging an isolated pause.
                continuous = age <= DEFAULT_PERIOD_S * (1 + PERIOD_TOLERANCE) or (
                    last_valid == self._last_packet_at and self._previous_gap is not None
                    and isclose(gap, self._previous_gap, rel_tol=PERIOD_TOLERANCE))
            else:
                continuous = age <= period_s * (1 + PERIOD_TOLERANCE)
            if continuous:
                self._elapsed += gap
            self._previous_gap = gap if period_s is None else period_s
        else:
            self._previous_gap = None
        self._last_packet_at = received
        for key, value in reported_targets.items():
            self.targets[key].append((self._elapsed, value))
        for key, value in values.items():
            self._last_valid[key] = (received, source)
            self.samples[key].append((self._elapsed, value))
        self.changed.emit()

    def confirmed(self, group, values):
        t = self.now()
        for field, key in TARGETS.get(group, {}).items():
            try:
                value = float(values[field])
            except (KeyError, TypeError, ValueError):
                continue
            if number(value):
                self.targets[key].append((t, value))
                self.changed.emit()


def pen(color, width=1, dashed=False):
    p = QPen(QColor(color), width)
    p.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    if dashed:
        p.setDashPattern([4, 3])
    return p


class TrendCard(QWidget):
    def __init__(self, spec, data):
        super().__init__()
        self.key, self.title, self.unit = spec
        self.data = data
        self.view_time = data.now()
        self.setMinimumHeight(80)
        self.setObjectName('trend_' + self.key)
        self.setAccessibleName(self.title)

    def paintEvent(self, event):
        data, key = self.data, self.key
        with QPainter(self) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.fillRect(self.rect(), QColor('#0c1e30'))
            p.setPen(pen('#24435a'))
            p.drawRect(self.rect().adjusted(0, 0, -1, -1))
            scale = design_scale(self.window().width())
            p.setFont(text_font('plot_title', scale))
            p.setPen(QColor(INK.title))
            p.drawText(10, 19, self.title)
            unit_x = 16 + p.fontMetrics().horizontalAdvance(self.title)
            p.setFont(text_font('unit', scale))
            p.setPen(QColor(INK.unit))
            p.drawText(unit_x, 19, f'({self.unit})')
            samples = data.samples[key]
            setpoints = data.targets.get(key, ())
            legends = [('实测', INK.measured_line, INK.data, samples, False)]
            if key in data.targets:
                legends.append(('目标', INK.target, INK.target, setpoints, True))
            label_font, value_font = text_font('legend', scale), text_font('live', scale)
            right = self.width() - 12
            for label, line_color, value_color, series, dashed in reversed(legends):
                value = f'{series[-1][1]:.4g}' if series else '-'
                p.setFont(value_font)
                value_x = right - p.fontMetrics().horizontalAdvance(value)
                p.setPen(QColor(value_color if series else INK.placeholder))
                p.drawText(value_x, 19, value)
                p.setFont(label_font)
                x = value_x - 4 - p.fontMetrics().horizontalAdvance(label)
                p.setPen(QColor(INK.parameter))
                p.drawText(x, 19, label)
                p.setPen(pen(line_color, 1.6, dashed))
                p.drawLine(x - 23, 14, x - 5, 14)
                right = x - 38

            plot = QRectF(47, 29, self.width() - 63, self.height() - 50)
            p.setFont(text_font('axis'))
            t = self.view_time
            left = max(0.0, t - WINDOW)
            end = left + WINDOW
            points = [(s, v) for s, v in samples if s >= left - 1]
            steps = [(s, v) for s, v in setpoints if s >= left]
            prior = next((v for s, v in reversed(setpoints) if s < left), None)
            if prior is not None:
                steps.insert(0, (left, prior))
            if steps:
                steps.append((t, steps[-1][1]))
            values = [v for _, v in points + steps]
            lo, hi = (min(values), max(values)) if values else (0, 1)
            margin = max((hi - lo) * 0.12, 0.2 if key == 'speed' else 1)
            lo, hi = lo - margin, hi + margin
            if key in ('speed', 'depth') and (not values or min(values) >= 0):
                lo = max(0.0, lo)

            def xy(s, v):
                dy = (v - lo) * plot.height() / (hi - lo)
                y = plot.top() + dy if key == 'depth' else plot.bottom() - dy
                return QPointF(plot.left() + (s - left) * plot.width() / WINDOW, y)

            divisions = 3 if plot.height() >= 60 else 2
            for i in range(divisions + 1):
                v = lo + (hi - lo) * i / divisions
                y = xy(t, v).y()
                p.setPen(pen('#243f53'))
                p.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
                p.setPen(QColor(INK.axis))
                label = QRectF(1, y - 9, plot.left() - 7, 18)
                p.drawText(label, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, f'{v:.3g}')
            spacing = 10 if plot.width() < 300 else 5
            for sec in range(floor(left / spacing) * spacing, floor(end) + 1, spacing):
                if sec < left or end - sec < 2.8:
                    continue
                x = xy(sec, lo).x()
                p.setPen(pen('#22394b'))
                p.drawLine(QPointF(x, plot.top()), QPointF(x, plot.bottom()))
                p.setPen(QColor(INK.axis))
                p.drawText(QPointF(x - 5, plot.bottom() + 15), str(sec))
            p.setPen(pen('#547487'))
            p.drawLine(plot.topLeft(), plot.bottomLeft())
            p.setPen(QColor(INK.axis))
            end_label = f'{int(end)} s'
            p.drawText(QPointF(plot.right() - p.fontMetrics().horizontalAdvance(end_label),
                               plot.bottom() + 15), end_label)
            p.save()
            p.setClipRect(plot.adjusted(-1, -1, 2, 2))
            for seq, color, step in [(steps, INK.target, True), (points, INK.measured_line, False)]:
                path = QPainterPath()
                previous = None
                for s, v in seq:
                    q = xy(s, v)
                    if previous is None or (not step and s - previous[0] > 15):
                        path.moveTo(q)
                    else:
                        if step:
                            path.lineTo(xy(s, previous[1]))
                        path.lineTo(q)
                    previous = (s, v)
                p.setPen(pen(color, 1.65 if step else 2, step))
                p.drawPath(path)
                if seq and not step:
                    p.drawEllipse(xy(*seq[-1]), 2, 2)
            p.restore()
            if not values:
                self._empty(p, plot)

    def _empty(self, p, plot):
        p.setPen(QColor(INK.placeholder))
        p.drawText(plot, Qt.AlignmentFlag.AlignCenter, '-')


class TrendClock(QLabel):
    def paintEvent(self, event):
        caption, _, seconds = self.text().rpartition(' = ')
        scale = design_scale(self.window().width())
        runs = ((caption + ' = ', 'legend', INK.parameter), (seconds.removesuffix(' s'), 'live', INK.data),
                (' s', 'unit', INK.unit))
        with QPainter(self) as painter:
            right = self.width()
            metrics = QFontMetrics(text_font('live', scale))
            baseline = (self.height() + metrics.ascent() - metrics.descent()) // 2
            for text, style, color in reversed(runs):
                painter.setFont(text_font(style, scale))
                right -= painter.fontMetrics().horizontalAdvance(text)
                painter.setPen(QColor(color))
                painter.drawText(right, baseline, text)


class TrendScroll(QScrollArea):
    """Five full-width cards fill one viewport at every supported window size."""

    def __init__(self, cards, footer):
        super().__init__()
        self.setObjectName('trendScroll')
        self.setAccessibleName('实时曲线列表')
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.cards = cards
        contents = QWidget()
        contents.setObjectName('trendContents')
        stack = QVBoxLayout(contents)
        stack.setContentsMargins(0, 0, 0, 0)
        stack.setSpacing(CARD_GAP)
        for card in cards:
            stack.addWidget(card)
        stack.addWidget(footer)
        self.setMinimumHeight(VISIBLE_CARDS * 80 + (VISIBLE_CARDS - 1) * CARD_GAP)
        self.setWidget(contents)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        usable = self.viewport().height() - (VISIBLE_CARDS - 1) * CARD_GAP
        height, remainder = divmod(usable, VISIBLE_CARDS)
        for index, card in enumerate(self.cards):
            card.setFixedHeight(max(80, height + (index % VISIBLE_CARDS < remainder)))
        self.widget().layout().activate()
        self.verticalScrollBar().setSingleStep(max(1, (height + CARD_GAP) // 4))


class TrendBoard(QWidget):
    def __init__(self, state, parent):
        super().__init__(parent)
        self.data = TrendData(state, self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.clock = TrendClock()
        self.clock.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.clock)
        self.cards = [TrendCard(spec, self.data) for spec in PANELS]
        self.pid_panel = PidOutputPanel(state)
        self.scroll = TrendScroll(self.cards, self.pid_panel)
        layout.addWidget(self.scroll, 1)
        self.timer = QTimer(self, interval=250, singleShot=True)
        self.timer.timeout.connect(self.refresh)
        self.data.changed.connect(self._request_refresh)
        self.refresh()

    def _request_refresh(self):
        if self.isVisible() and not self.timer.isActive():
            self.timer.start()

    def refresh(self):
        now = self.data.now()
        self.clock.setText(f'累计时间  t = {int(now)} s')
        for card in self.cards:
            card.view_time = now
            card.update()

    def showEvent(self, e):
        super().showEvent(e)
        self.refresh()

    def hideEvent(self, e):
        super().hideEvent(e)
        self.timer.stop()
