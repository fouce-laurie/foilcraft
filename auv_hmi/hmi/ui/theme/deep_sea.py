"""Shared visual tokens in reference SVG units (720 × 390)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SeaTheme:
    sky_core: str = '#0B2350'
    sky_middle: str = '#050F29'
    sky_edge: str = '#02040D'
    grid: str = '#24699D'
    node: str = '#24A8E4'
    edge: str = '#1D77B5'
    orbit: str = '#155D99'
    panel: str = '#08152B'
    rim: str = '#24558C'
    accent: str = '#28A9E8'
    ink: str = '#E4F2FF'
    muted: str = '#8FAAC4'
    data: str = '#00D5FF'
    particles: int = 105
    stars: int = 45
    radius: float = 165
    tilt: float = -23
    opacity: float = 1.0  # Multiplies reference per-element alpha.
    degrees_per_second: float = 1.0
    fps: int = 15
    orbits: tuple = ((265, 92, -34), (282, 102, 25), (290, 145, -12))


THEME = SeaTheme()
