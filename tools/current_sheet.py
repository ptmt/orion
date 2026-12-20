"""Typeset the two matching 125 m orthographic frames at 1:250 on A2."""

from pathlib import Path
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

out = Path(__file__).resolve().parents[1] / "docs/evidence/current"
c = Canvas(str(out / "Orion-A2.pdf"), pagesize=(594 * mm, 420 * mm))
c.setTitle("Orion   /   General arrangement   /   1:250")
c.scale(mm, mm)
c.setFillColor(HexColor("#030a13"))
c.rect(0, 0, 594, 420, stroke=0, fill=1)
paper = "#e9f2f7"
cyan = "#7cdbec"
orange = "#ffb472"
grey = "#a8bfd1"


def label(x, y, t, size=5, color=paper, font="Helvetica", center=False):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    (c.drawCentredString if center else c.drawString)(x, y, t)


def line(a, b, x, y, color="#557685"):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(0.3)
    c.line(a, b, x, y)


def span(a, b, y, t):
    x, z = 67 + 4 * a, 67 + 4 * b
    line(x, y, z, y)
    for u in [x, z]:
        line(u, y - 1.6, u, y + 1.6, cyan)
    label((x + z) / 2, y + 3, t, 4.6, cyan, "Helvetica", True)


label(28, 388, "ORION", 16, paper, "Helvetica-Bold")
label(98, 389, "General arrangement", 9)
label(420, 396, "MISSION DESIGN    /    20 DEC 2026", 4.6, orange, "Helvetica-Bold")
label(420, 386, "A2     /     1:250 at actual size     /     metres", 5, grey)
line(28, 378, 566, 378)
for name, y in [("profile", 285), ("structure", 129)]:
    c.drawImage(str(out / (name + ".png")), 47, y - 50, 500, 100)
label(28, 361, "01    EXTERIOR", 5.5, orange, "Helvetica-Bold")
span(0, 115, 345, "115 m nominal")
line(54, 246, 54, 324)
for y in [246, 324]:
    line(52, y, 56, y, cyan)
c.saveState()
c.translate(49, 285)
c.rotate(90)
label(0, 0, "Ø19.5 m screen", 5, cyan, center=True)
c.restoreState()
for a, b, t in [
    (0, 18.21, "4 brakes at 20°"),
    (18.5, 40.5, "22 m habitat"),
    (41.1, 81.1, "40 m split tank bay"),
    (81.15, 110.2, "29.05 m radiator bank"),
]:
    span(a, b, 233, t)
label(506, 236, "Drive", 4.6, cyan)
label(28, 199, "02    STRUCTURE", 5.5, orange, "Helvetica-Bold")
label(
    109,
    199,
    "Shell, warm panel, near-side cells and four fins removed for visibility.",
    5,
    grey,
)
for x, t, u in [
    (65, "Fore assembly", "Paired supports and feeds"),
    (149, "Six decks", "12 rails and twin headers"),
    (245, "Cartridges", "17.5 m source bay"),
    (322, "Partner supply", "17.5 m source bay"),
    (402, "Cooling", "8 fins and two headers"),
    (486, "Aft drive", "Converter envelope"),
]:
    label(x, 69, t, 5.4, paper, "Helvetica-Bold")
    label(x, 60, u, 4.55, grey)
line(28, 44, 566, 44)
label(
    28,
    28,
    "24 working-fluid cells, each Ø3.172 × 19.8 m. The 0.4 m gap separates the two banks.",
    5.3,
)
label(
    28,
    17,
    "The last modeled surface is at 114.75 m. Hardware envelopes show allocated space. The direct converter is fictional.",
    4.6,
    grey,
)
for i in range(4):
    c.setFillColor(HexColor(paper if i % 2 == 0 else "#446479"))
    c.rect(461 + 20 * i, 25, 20, 3, stroke=0, fill=1)
for i in [0, 1, 2, 4]:
    label(461 + 20 * i, 17, str(i * 5) + " m", 4.2, grey, center=True)
c.save()
