"""Shared caption, input and action columns for the second-screen command catalogue."""
from PySide6.QtCore import QEvent, QObject, QRect, QTimer, Qt
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import (
    QComboBox, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QStackedWidget,
    QStyle, QStyleOptionComboBox, QWidget,
)

from hmi.ui.theme.typography import DESIGN_SIZES, design_scale, text_slot


def editor_width(field):
    if isinstance(field, QComboBox):
        band = field.window().theme_scale.band
        if field.objectName() == 'comboConfigurationChangeTransition':
            return text_slot('transition_width', band)
        choices = [field.itemText(i) for i in range(field.count())] + [field.placeholderText()]
        option = QStyleOptionComboBox()
        field.initStyleOption(option)
        option.rect = QRect(0, 0, 120, field.sizeHint().height())
        text_box = field.style().subControlRect(QStyle.ComplexControl.CC_ComboBox, option,
                                                QStyle.SubControl.SC_ComboBoxEditField, field)
        inset = option.rect.width() - text_box.width()
        # The existing command grid reserves a compact-type slot; changing its
        # display face to the input role must not move the two parameter columns.
        slot_font = QFont(field.font())
        slot_font.setPixelSize(round(DESIGN_SIZES['compact'] * design_scale(band)))
        metrics = QFontMetrics(slot_font)
        return max(metrics.horizontalAdvance(text) for text in choices) + inset
    return 0


class ParameterLine:
    """Put the existing form widgets into shared columns without cloning their inputs."""

    def __init__(self, line):
        pairs = []
        while line.count():
            widget = line.takeAt(0).widget()
            if widget is None:
                continue
            if isinstance(widget, (QLabel, QStackedWidget)):
                pairs.append([])
            pairs[-1].append(widget)

        # For three parameters, keep the selector above its two related numeric values.
        rows = [pairs[:1], pairs[1:]] if len(pairs) == 3 else [pairs]
        self.grid = QGridLayout()
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.cells = []
        for row, values in enumerate(rows):
            for column, pair in enumerate(values):
                cell = QHBoxLayout()
                for widget in pair:
                    cell.addWidget(widget)
                cell.addStretch(1)
                span = 2 if len(values) == 1 else 1
                self.grid.addLayout(cell, row, column, 1, span)
                self.cells.append((cell, pair[-1], span))
        self.grid.setColumnStretch(2, 1)
        line.addLayout(self.grid)

    def fit(self, caption, field, gap, row_gap):
        self.grid.setHorizontalSpacing(gap)
        self.grid.setVerticalSpacing(row_gap)
        self.grid.setColumnMinimumWidth(0, caption + gap + field)
        for cell, editor, span in self.cells:
            cell.setSpacing(gap)
            if isinstance(editor, QStackedWidget):
                editor.setFixedWidth(caption + gap + field)
                for i in range(editor.count()):
                    editor.widget(i).layout().setSpacing(gap)
            else:
                editor.setFixedWidth(max(field, editor_width(editor)) if span == 2 else field)


class ParameterLayout(QObject):
    def __init__(self, window):
        super().__init__(window)
        self.scroll = window.findChild(QScrollArea, 'commandScroll')
        self.grid = window.findChild(QGridLayout, 'combinedLayout')
        self.panel = self.grid.parentWidget()
        self.column = window.findChild(QWidget, 'commandsPanel')
        self.sheet = window.findChild(QWidget, 'controllerGroup')
        self.sheet_body = window.findChild(QWidget, 'controllerBody')
        self.selector = window.findChild(QHBoxLayout, 'controllerSelectorRow')
        self.selector_grid = window.findChild(QGridLayout, 'controllerSelectorLayout')
        self.entry = window.findChild(QPushButton, 'btnControllerPanel')
        self.lines = [ParameterLine(line) for line in self.panel.findChildren(QHBoxLayout)
                      if line.objectName().endswith('Line1')]
        buttons = self.panel.findChildren(QPushButton)
        self.names = [b for b in buttons if b.property('combinationSend')]
        self.actions = [b for b in buttons if b.property('parameterAction')]
        self.labels = [label for label in self.panel.findChildren(QLabel)
                       if label.objectName().startswith('label') and label.objectName() != 'labelDeploymentAngleUnit']
        self.titles = [label for label in self.panel.findChildren(QLabel) if label.property('commandSection')]
        self.fields = self.panel.findChildren(QLineEdit) + self.panel.findChildren(QComboBox)
        self.servos = window.findChild(QGridLayout, 'servoGrid')
        self.servos.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.stack = window.findChild(QStackedWidget, 'stackDeploymentParameter')
        self.line_count = self.servos.rowCount() + sum(line.grid.rowCount() for line in self.lines)
        self.section_gaps = [row for row in range(self.grid.rowCount()) if not self.grid.itemAtPosition(row, 0)]
        self.sizing = None
        self.timer = QTimer(self, singleShot=True, interval=0)
        self.timer.timeout.connect(self.fit)
        for item in (self.scroll.viewport(), self.panel, self.sheet, self.sheet_body, window.centralWidget().viewport()):
            item.installEventFilter(self)
        self.fit()

    def eventFilter(self, obj, event):
        if event.type() in (QEvent.Type.StyleChange, QEvent.Type.FontChange):
            self.sizing = None
        if event.type() in (QEvent.Type.Resize, QEvent.Type.StyleChange, QEvent.Type.FontChange,
                           QEvent.Type.Show, QEvent.Type.Hide):
            self.timer.start()
        return super().eventFilter(obj, event)

    def fit(self):
        view = self.scroll.viewport()
        gap = 3 if view.width() < 540 else 4
        caption = max(label.fontMetrics().horizontalAdvance(label.text()) for label in self.labels) + 3
        name = max(b.fontMetrics().horizontalAdvance(b.text()) for b in self.names) + 6
        action = max(b.fontMetrics().horizontalAdvance('保存中') for b in self.actions) + 4
        short_combo = self.panel.findChild(QComboBox, 'comboDrainageDirection')
        minimum_field = editor_width(short_combo)
        # Reserve two readable pairs even on a narrow display or with the scrollbar open.
        margins = self.grid.contentsMargins()
        rails = margins.left() + margins.right() + name + 2 * action + 3 * self.grid.horizontalSpacing()
        outer = self.column.layout().contentsMargins()
        outer_width = outer.left() + outer.right() + 2 + self.scroll.verticalScrollBar().sizeHint().width()
        minimum_width = outer_width + rails + 2 * (caption + minimum_field) + 4 * gap
        self.column.setMinimumWidth(minimum_width)
        field = max(minimum_field, (view.width() - rails - 4 * gap) // 2 - caption)
        height = view.height()
        if not self.sheet.isHidden() and self.sheet_body.isHidden():
            height -= self.sheet.sizeHint().height() + self.scroll.widget().layout().spacing()
        row_gap = 1 if height < 650 else 3
        title_height = min(30, max(22, height // 27))
        total_rows = self.line_count + len(self.titles) + len(self.section_gaps)
        frame_insets = margins.top() + margins.bottom() + sum(self.grid.rowMinimumHeight(r) for r in self.section_gaps)
        usable = height - len(self.titles) * title_height - frame_insets - total_rows * row_gap
        line_height = min(26, max(self.labels[0].fontMetrics().height() + 1, usable // self.line_count))
        gutter = max(0, self.scroll.contentsRect().width() - view.width())
        metrics = (caption, name, action, field, gap, row_gap, title_height, line_height, gutter)
        if metrics == self.sizing:
            return
        self.sizing = metrics
        self.selector.setContentsMargins(0, 0, gutter, 0)
        self.selector_grid.setContentsMargins(margins.left() - 1, 4, margins.right() - 1, 6)
        self.entry.setFixedWidth(name)
        self.grid.setVerticalSpacing(row_gap)
        for title in self.titles:
            title.setFixedHeight(title_height)
        for button in self.names:
            button.setFixedSize(name, line_height)
        for button in self.actions:
            button.setFixedSize(action, line_height)
        for label in self.labels:
            label.setFixedSize(caption, line_height)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for widget in self.fields:
            widget.setFixedSize(field, line_height)
        self.stack.setFixedHeight(line_height)
        for line in self.lines:
            line.fit(caption, field, gap, row_gap)
        self.servos.setHorizontalSpacing(gap)
        self.servos.setVerticalSpacing(row_gap)
        self.grid.activate()
        self.scroll.widget().layout().activate()
