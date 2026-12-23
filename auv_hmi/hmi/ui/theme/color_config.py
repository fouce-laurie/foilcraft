"""Shared text inks for the widget stylesheet and custom painters."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextColors:
    button: str = '#EAF4FF'
    title: str = '#D6EEFF'
    emergency: str = '#FFE7A6'
    device: str = '#D2E3F2'
    parameter: str = '#B7C9DA'
    data: str = '#35D6F7'
    placeholder: str = '#6888A5'
    unit: str = '#79A9C8'
    axis: str = '#8FA8BE'
    target: str = '#FFBE65'
    normal: str = '#4CFF50'
    attention: str = '#FFF23D'
    battery_critical: str = '#FF3333'
    fault: str = '#FF647C'
    safety: str = '#F3D58E'
    measured_line: str = '#51DED4'


INK = TextColors()


def battery_color(percent):
    if percent is None:
        return INK.axis
    if percent < 10:
        return INK.battery_critical
    if percent < 30:
        return INK.attention
    return INK.normal
