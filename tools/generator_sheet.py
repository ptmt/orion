"""Combine the three rendered cameras into the twin-generator review plate."""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/mission"
DATA = json.loads((OUT / "generator-fit.json").read_text())
INK, DIM, LINE = "#f3f6fa", "#abbfd2", "#385168"
A, B = "#70f3c8", "#c3a2ff"
plate = Image.new("RGB", (2560, 2048), "#0a1421")
draw = ImageDraw.Draw(plate)


def label(x, y, value, size=34, color=INK, bold=False, anchor="ls"):
    mac = "/System/Library/Fonts/HelveticaNeue.ttc"
    font = (
        ImageFont.truetype(mac, size, index=int(bold))
        if Path(mac).exists()
        else ImageFont.truetype(
            "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size
        )
    )
    draw.text((x, y), value, fill=color, font=font, anchor=anchor)


def render(name, x, y, width):
    im = Image.open(OUT / f"generator-{name}.png").convert("RGBA")
    if im.width != width:
        im = im.resize(
            (width, round(im.height * width / im.width)), Image.Resampling.LANCZOS
        )
    plate.paste(im, (x, y), im)


label(
    76,
    80,
    "ORION     /     POWER SYSTEMS                                      115 m     •     Ø19.5 m",
    31,
    DIM,
    True,
)
label(76, 174, "Two independent 100 kW generators", 76, INK, True)
for x, bank, color in [(1865, "A", A), (2185, "B", B)]:
    draw.rounded_rectangle((x, 119, x + 48, 167), 8, fill=color)
    label(x + 70, 158, f"Bank {bank}", 40, color, True)
render("profile", 0, 234, 2560)
draw.rounded_rectangle((199, 253, 379, 694), 16, outline=INK, width=3)
for x, name in [
    (286, "Power bays"),
    (693, "Habitat"),
    (1355, "Working fluid"),
    (2100, "Propulsion fins"),
]:
    label(x, 752, name, 36, INK if x == 286 else DIM, True, "ms")
draw.line((76, 806, 2484, 806), fill=LINE, width=3)
draw.line((1280, 855, 1280, 1956), fill=LINE, width=3)
for left, name, title, caption in [
    (
        0,
        "banks",
        "Radiator banks",
        "Eight main panels and two electronics panels per side",
    ),
    (
        1280,
        "modules",
        "Panels hidden",
        "Separate supply lines, mounts and coolant headers",
    ),
]:
    label(left + 76, 905, title, 52, INK, True)
    label(left + 76, 963, caption, 34, DIM)
    render(name, left + 100, 990, 1080)
margin = DATA["shadow_margin_m"] * 1000
label(
    76,
    2003,
    f"Bow station 10 m    /    10.5 m between modules    /    {margin:.0f} mm beyond the shield allowance    /    Blender fit study",
    33,
    DIM,
)
plate.save(OUT / "generator-layout.png")
