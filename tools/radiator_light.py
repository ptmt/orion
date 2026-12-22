"""Visible gray-body emission for Orion. No infrared goes into the RGB image."""

from pathlib import Path
from math import expm1
import csv
import json

HERE = Path(__file__).parent
# CIE 1931 2° observer, 380–780 nm, every tenth row of CIE.DS.xvudnb9b.
with (HERE / "data/cie1931-10nm.csv").open() as f:
    OBSERVER = [tuple(map(float, row)) for row in csv.reader(f)]
PHASES = ("Departure", "Coast", "Braking")
WHITE = 85.0  # cd/m² for a scene-linear neutral (1,1,1)


def temperatures():
    fins = json.loads(
        (HERE.parent / "docs/evidence/mission/hot-return.json").read_text()
    )["wrap"]["fins"]
    return [fins[key] for key in ("departure", "coast", "bank")]


def rgb(temp):
    """Planck spectral radiance to linear Rec.709, preserving photopic Y."""
    h, c, k = 6.62607015e-34, 299792458, 1.380649e-23
    x = y = z = 0.0
    for nm, xb, yb, zb in OBSERVER:
        w = nm * 1e-9
        value = 683 * 0.9 * 1e-8 * 2 * h * c * c / w**5 / expm1(h * c / (w * k * temp))
        x += value * xb
        y += value * yb
        z += value * zb
    r = max(0, 3.2404542 * x - 1.5371385 * y - 0.4985314 * z)
    g = max(0, -0.969266 * x + 1.8760108 * y + 0.041556 * z)
    b = max(0, 0.0556434 * x - 0.2040259 * y + 1.0572252 * z)
    scale = y / (0.2126 * r + 0.7152 * g + 0.0722 * b) / WHITE
    return (scale * r, scale * g, scale * b)
