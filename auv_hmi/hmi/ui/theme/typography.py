"""Register project fonts once and resolve the actual platform family names."""
from html import escape
from pathlib import Path
import re
from PySide6.QtGui import QFont, QFontDatabase, QFontInfo
from PySide6.QtWidgets import QApplication, QStyledItemDelegate
from hmi.ui.theme.color_config import INK

FONTS = Path(__file__).resolve().parents[3] / 'assets' / 'fonts'
FAMILIES = {}
DESIGN_SIZES = dict(title=28, panel=20, label=16, data=22, readout=32, gauge=30,
                    compact=14, tick=13, unit=15, button=16, table=14, log=14, time=14, footer=13, mode=32)

# Family role, reference pixels at 1920 px, Qt weight. QSS and QPainter use the same table.
TEXT_STYLES = {
    'system': ('cn', 27, 700), 'panel': ('cn', 20, 600), 'section': ('cn', 17, 600),
    'task': ('cn', 16, 600), 'power_button': ('cn', 15, 600), 'device': ('cn', 15, 500),
    'parameter': ('cn', 14, 500), 'input': ('cn', 15, 500), 'action': ('cn', 14, 600),
    'unit': ('cn', 14, 400), 'live': ('number_bold', 18, 700), 'log': ('mono', 13, 400),
    'plot_title': ('cn', 15, 600), 'legend': ('cn', 13, 500), 'axis': ('cn', 11, 400),
}

# The original MiSans files use named faces with non-CSS weight numbers.
_MI_FACES = {400: 'Regular', 500: 'Medium', 600: 'Semibold', 700: 'Bold'}

# Existing text slots measured at the five WindowTypography breakpoints. Keeping
# these reservations prevents a shorter font ascent from moving the three columns.
_SLOTS = {
    'title_width': (362, 394, 412, 444, 460), 'title_height': (32, 35, 36, 39, 40),
    'clock_height': (19, 20, 20, 21, 24), 'selector_button': (16, 17, 19, 19, 20),
    'function_caption': (45, 49, 53, 53, 56),
    'transition_width': (77, 84, 89, 89, 94),
}


def register_fonts():
    if FAMILIES:
        return
    installed = set(QFontDatabase.families())
    for face in _MI_FACES.values():
        font_id = QFontDatabase.addApplicationFont(str(FONTS / f'MiSans-{face}.ttf'))
        installed.update(QFontDatabase.applicationFontFamilies(font_id))
    FAMILIES['cn'] = next((f for f in ('MiSans', 'MiSans VF', 'HarmonyOS Sans SC', 'Microsoft YaHei UI')
                           if f in installed), 'Microsoft YaHei UI')
    for role, filename, fallback in (
        ('number', 'D-DIN.otf', 'Arial'), ('number_bold', 'D-DIN-Bold.otf', 'Arial'),
        ('mono', 'JetBrainsMono-Regular.ttf', 'Consolas'),
    ):
        families = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(FONTS / filename)))
        FAMILIES[role] = families[0] if families else fallback
    QApplication.instance().setFont(QFont(FAMILIES['cn']))


def design_scale(width):
    return min(1, max(.80, width / 1920))


def text_slot(name, width):
    band = min(4, max(0, round((width - 1536) / 96)))
    return _SLOTS[name][band]


def sheet(source, width):
    scale = design_scale(width)
    def text_style(match):
        role, size, weight = TEXT_STYLES[match[1]]
        family = f'"{FAMILIES[role]}"'
        if role != 'cn':
            family += f', "{FAMILIES["cn"]}"'
        return f'font-family: {family}; font-size: {round(size * scale)}px; font-weight: {weight}'

    source = re.sub(r'@text\.(\w+)@', text_style, source)
    # Windows 11 measures the native popup arrow using the combo's pointSize().
    combo_pixels = round(TEXT_STYLES['input'][1] * scale)
    combo_size = f'{combo_pixels}px'
    if QApplication.style().name().lower() == 'windows11':
        font = QFont(FAMILIES['cn'])
        font.setPixelSize(combo_pixels)
        combo_size = f'{QFontInfo(font).pointSizeF():g}pt'
    source = source.replace('@combo_input_size@', combo_size)
    source = re.sub(r'@ink\.(\w+)@', lambda m: getattr(INK, m[1]), source)
    source = re.sub(r'@slot\.(\w+)@', lambda m: f'{text_slot(m[1], width)}px', source)
    for role, size in DESIGN_SIZES.items():
        source = source.replace('@' + role + '@', str(round(scale * size)) + 'px')
    for role, name in FAMILIES.items():
        source = source.replace('$' + role + '$', name)
    return source


# Keep identifiers such as WGS84 in the caption font, including their digits.
_LIVE_NUMBER = re.compile(r"(?<![A-Za-z0-9_])([+−-]?\d+(?:\.\d+)?)")


def telemetry_html(text):
    """Style measured numbers in a mixed caption without interpreting device text as HTML."""
    parts = _LIVE_NUMBER.split(text)
    family = escape(FAMILIES['number_bold'], quote=True)
    runs = (f'<span style="font-family: {family}; font-weight: 700">{escape(part)}</span>'
            if i % 2 else escape(part) for i, part in enumerate(parts))
    return '<span style="white-space: pre">' + ''.join(runs) + '</span>'


def exact_face(font):
    face = _MI_FACES.get(font.weight()) if font.family() in ('MiSans', 'MiSans VF') else None
    if face:
        font = QFont(font)
        font.setStyleName(face)
    elif font.family() in (FAMILIES.get('number'), FAMILIES.get('number_bold'), FAMILIES.get('mono')):
        # A named MiSans instance inherited from the parent can mask D-DIN Bold.
        font = QFont(font)
        font.setStyleName('')
    return font


def themed_font(role, size, weight=QFont.Weight.Normal):
    font = QFont(FAMILIES[role])
    font.setPixelSize(max(1, round(size)))
    font.setWeight(weight)
    return exact_face(font)


def text_font(style, scale=1):
    family, size, weight = TEXT_STYLES[style]
    return themed_font(family, size * scale, QFont.Weight(weight))


class TableTypography(QStyledItemDelegate):
    """Keep per-column font families while respecting the view's scaled size."""

    def __init__(self, table, columns):
        super().__init__(table)
        self.columns = columns
        table.setItemDelegate(self)

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        font = QFont(option.font)
        role = self.columns.get(index.column(), 'cn')
        font.setFamilies([FAMILIES[role], FAMILIES['cn']] if role != 'cn' else [FAMILIES['cn']])
        option.font = exact_face(font)
