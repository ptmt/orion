"""Label the paired orthographic views. Both profiles use 72 pixels per metre."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/voyage"))
from edit import face

out = ROOT / "renders/voyage15"
navy = "#0c151f"
paper = "#e7f2fe"
gold = "#ffbd72"
ice = "#88cbec"
muted = "#9cb1c1"
canvas = Image.new("RGB", (1800, 1270), navy)
draw = ImageDraw.Draw(canvas)


def txt(x, y, s, size=21, color=paper, anchor="lm", mono=False):
    draw.text((x, y), s, font=face(size, mono), anchor=anchor, fill=color)


txt(36, 47, "ORION    /    L01", 24, gold, mono=True)
txt(316, 44, "Bow laser", 40)
txt(1764, 48, "SIDE VIEW    /    CUT 15", 22, muted, "rm", True)
draw.line((177, 87, 1623, 87), fill="#2d4153", width=1)
for j, (name, action, detail) in enumerate(
    [("deployed", "Deployed", "Window open"), ("stowed", "Stowed", "Window closed")]
):
    x = 24 + j * 888
    y = 166
    canvas.paste(Image.open(out / (name + ".png")), (x, y))
    txt(x + 12, 124, f"0{j+1}", 25, gold, mono=True)
    txt(x + 82, 122, action, 33)
    txt(x + 844, 125, detail, 23, muted, "rm")

    def dash(x0, x1, h, c):
        for i in range(x0, x1, 18):
            draw.line((x + i, y + h, x + min(i + 10, x1), y + h), fill=c, width=2)

    def dimension(i, top, bottom, label):
        draw.line((x + i, y + top, x + i, y + bottom), fill=gold, width=2)
        for h in [top, bottom]:
            draw.line((x + i - 10, y + h, x + i + 10, y + h), fill=gold, width=3)
        txt(x + i + 15, y + (top + bottom) // 2 - 26 * j, label, 21, gold, mono=True)

    dash(230, 838, 306, "#75889d")
    txt(x + 26, y + 307, "Shield rim", 24, muted)
    draw.line((x + 154, y + 306, x + 214, y + 306), fill=muted, width=2)
    if j == 0:
        dash(42, 451, 167, ice)
        txt(x + 42, y + 134, "Optical axis", 22, ice)
        dimension(294, 167, 306, "1.93 m")
        txt(x + 274, y + 753, "Spine mount", 24)
        draw.line((x + 410, y + 754, x + 441, y + 754, x + 505, y + 898), fill=muted, width=2)
        draw.ellipse((x + 501, y + 894, x + 509, y + 902), fill=gold)
    else:
        dash(485, 728, 167, muted)
        dash(684, 728, 428, muted)
        dimension(728, 167, 428, "3.63 m")
        txt(x + 465, y + 136, "Raised pivot", 21, muted)
        txt(x + 278, y + 596, "Outer sleeve", 23)
        draw.line((x + 430, y + 596, x + 535, y + 596), fill=muted, width=2)
        draw.ellipse((x + 531, y + 592, x + 539, y + 600), fill=gold)
    draw.rounded_rectangle((x + 287, y + 949, x + 493, y + 988), radius=4, fill="#0b1824")
    txt(x + 390, y + 968, "Axial structure", 22, paper, "mm")
    draw.line((x + 39, y + 882, x + 111, y + 882), fill=paper, width=3)
    for dx in [39, 111]:
        draw.line((x + dx, y + 876, x + dx, y + 888), fill=paper, width=2)
    txt(x + 75, y + 854, "1 m", 18, muted, "mm", True)
txt(35, 1221, "←   FORWARD", 21, gold, mono=True)
txt(1765, 1221, "Orthographic projection    /    Scout supports hidden", 21, muted, "rm")
canvas.save(out / "L01.png")
