"""Generate two vector plates from hot_return.py and the SpaceX AI1 power spec."""

from math import cos, sin, pi
from xml.sax.saxutils import escape

if __package__:
    from . import hot_return
else:
    import hot_return

OUT = hot_return.OUT
INK, DIM, LINE, SKY, HEAT, COOL, ALERT = (
    "#f3f6fa",
    "#abbfd2",
    "#30465b",
    "#77c9fa",
    "#ffac63",
    "#72e3c2",
    "#ff8479",
)
W, H = 1440, 1000
AI_AVG, AI_PEAK = 175, 250


class Plate:
    def __init__(self, index, title, subtitle):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica Neue,Arial,sans-serif"><title>{escape(title)}</title>'
        ]
        self.rect(0, 0, W, H, "#0a1421")
        self.text(
            60, 54, "ORION    /    THERMAL SYSTEMS     +     115 M", 19, COOL, 600
        )
        self.text(1380, 54, f"DESIGN STUDY     /     0{index}", 19, DIM, 600, "end")
        self.text(60, 123, title, 52, INK, 700)
        self.text(60, 168, subtitle, 24, DIM)
        self.line(60, 198, 1380, 198)

    def text(self, x, y, label, size=22, color=INK, weight=450, align="start"):
        self.items.append(
            f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(label)}</text>'
        )

    def line(self, x, y, u, v, color=LINE, width=2):
        self.items.append(
            f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="{width}"/>'
        )

    def rect(self, x, y, w, h, fill, r=0):
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
        )

    def circle(self, x, y, r, fill):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

    def path(self, d, fill):
        self.items.append(f'<path d="{d}" fill="{fill}"/>')

    def save(self, name, foot):
        self.line(60, 923, 1380, 923)
        self.text(60, 965, foot, 19, DIM)
        (OUT / f"{name}.svg").write_text("\n".join(self.items + ["</svg>"]) + "\n")


def route(data):
    cases = data["base"]["cases"]
    r = cases["reference"]["onset"]
    hw = data["hardware"]
    p = Plate(
        1,
        "Keeping the brake loop out of the cabin",
        "Two active circuits run inside a hollow spine. A second pair stays isolated for backup.",
    )
    # Axial stations from the clearance probe, pipe spacing exaggerated.
    p.text(60, 247, "BOW OUTLETS", 19, SKY, 650)
    p.text(319, 247, "HABITAT", 19, SKY, 650)
    p.text(630, 247, "FLUID CELLS", 19, SKY, 650)
    p.text(1090, 247, "AFT RADIATORS", 19, SKY, 650)
    p.rect(65, 266, 10, 210, DIM, 4)
    p.rect(74, 355, 1286, 32, LINE, 5)
    p.rect(280, 296, 252, 150, "#224158", 34)
    for i in range(1, 6):
        x = 301 + 42 * i
        p.line(x, 303, x, 439, "#406078")
    for x in (296, 507):
        p.line(x, 306, x, 436, SKY, 3)
    for y in (291, 325, 389, 423):
        for x in (540, 767):
            p.rect(x, y, 222, 31, "#294258", 15)
            p.line(x + 20, y + 6, x + 202, y + 6, "#48667c")
    for y in (280, 462):
        p.line(992, y, 1314, y + (7 if y == 280 else -7), HEAT, 4)
        p.path(f"M992 {y} L1314 {y+(7 if y==280 else -7)} V371 H992Z", "#563830")
    for x in range(1000, 1315, 20):
        p.line(x, 292, x, 450, "#ae6240", 3)
    p.rect(1316, 332, 51, 78, "#3e5a71", 6)
    p.rect(130, 271, 21, 200, LINE, 4)
    p.rect(129, 351, 1185, 40, "#091522", 4)
    for y in (270, 452):
        p.rect(116, y, 51, 20, HEAT, 4)
    for x, y in ((134, 361), (146, 381)):
        p.line(x, 282, x, y, HEAT if y == 361 else COOL, 6)
        p.line(x, y, 1296, y, HEAT if y == 361 else COOL, 6)
    p.line(1296, 358, 1296, 384, DIM, 7)
    for x in (238, 706, 1050):
        p.path(f"M{x} 352l19 9 -19 9Z", HEAT)
        p.path(f"M{x} 372l-19 9 19 9Z", COOL)
    p.text(197, 491, "1,500 K to the fins  →", 22, HEAT, 600)
    p.text(485, 491, "←  1,300 K back to the bow", 22, COOL, 600)
    p.text(
        1380,
        491,
        f'{hw["installed_m"]:.0f} m installed    /    +{hw["mass_t"]:.1f} t',
        22,
        DIM,
        500,
        "end",
    )
    p.line(60, 522, 1380, 522)
    p.text(60, 576, "Inside each jacket", 30, INK, 650)
    p.text(680, 576, "Propulsion heat reaching the habitat", 30, INK, 650)
    p.text(
        680,
        610,
        "Three fins operating at brake onset   /   600 K feed surfaces",
        20,
        DIM,
    )
    for radius, fill in (
        [(130, SKY), (125, "#122739")]
        + [(r, "#52788b" if r % 2 else "#112233") for r in range(121, 85, -1)]
        + [(86, DIM), (81, "#633827")]
    ):
        p.circle(197, 745, radius, fill)
    p.text(197, 743, "180 mm", 30, HEAT, 700, "middle")
    p.text(197, 770, "flow bore", 19, INK, 500, "middle")
    for y, tag, label in [
        (664, "280 mm outside", "20 mm fit guard"),
        (748, "40 foil shields", "Vacuum between layers"),
        (832, "2 mm pipe wall", "Trial dimensions"),
    ]:
        p.text(354, y, tag, 23, INK, 650)
        p.text(354, y + 28, label, 20, DIM)
    for i, (tag, label, color) in enumerate(
        [
            ("bare_feeds", "40 shields + bare feeds", ALERT),
            ("thin", "10 shields + clad feeds", HEAT),
            ("reference", "40 shields + clad feeds", COOL),
        ]
    ):
        value = cases[tag]["onset"]["propulsion_to_habitat_kW"]
        y = 655 + 68 * i
        p.text(680, y, label, 21)
        p.rect(937, y - 17, 310, 19, LINE, 4)
        p.rect(937, y - 17, 310 * value / 220, 19, color, 4)
        p.text(1380, y, f"{value:.1f} kW", 23, color, 650, "end")
    p.text(
        680,
        852,
        f'{r["warm_margin_kW"]:.1f} kW warm margin after pump heat',
        24,
        COOL,
        650,
    )
    emergency = data["wrap"]["cases"]["reference"]["onset"]["emergency_margin_kW"]
    p.text(
        680,
        888,
        f"With windings on emergency power, only {emergency:.1f} kW electric remains.",
        20,
        DIM,
    )
    p.save(
        "thermal-route",
        "Schematic spacing. Assumes a clear spine bore and ideal vacuum gaps. Housings, bends, supports and exchanger fit still need testing.",
    )


def glow(data):
    fins = data["base"]["fins"]
    p = Plate(
        2,
        "When the radiators glow",
        "At the same braking power, three surviving fins run much hotter than eight. Most emitted energy remains infrared.",
    )
    for x, t in (
        (60, "PHASE"),
        (361, "HOT LOAD  /  CAPACITY"),
        (828, "PEAK FACE"),
        (1055, "VISIBLE GLOW IN DARKNESS"),
    ):
        p.text(x, 246, t, 18, SKY, 650)
    for i, (key, label, color, description) in enumerate(
        [
            ("departure", "Departure", "#cc441e", "Red"),
            ("coast", "Coast", "#253548", "Dark"),
            ("brake", "Shared brake", "#75211c", "Faint red"),
            ("bank", "Single bank", "#ec5526", "Red-orange"),
            ("damaged", "Damaged brake", "#ff863d", "Bright orange-red"),
        ]
    ):
        f = fins[key]
        y = 297 + 79 * i
        n = {"damaged": 3, "bank": 4}.get(key, 8)
        for j in range(8):
            a = pi * (j + 0.5) / 4
            p.line(
                98,
                y,
                98 + 36 * cos(a),
                y + 36 * sin(a),
                color if j in (range(0, 2 * n, 2) if n < 8 else range(8)) else LINE,
                8,
            )
        p.circle(98, y, 10, DIM)
        p.text(152, y - 2, label, 24, INK, 650)
        p.text(152, y + 25, f"{n} active fins", 19, DIM)
        p.text(361, y - 2, f'{f["load_MW"]:.2f}  /  {f["capacity_MW"]:.2f} MW', 23)
        p.rect(361, y + 13, 2.4 * f["capacity_MW"], 12, LINE, 3)
        p.rect(361, y + 13, 2.4 * f["load_MW"], 12, HEAT, 3)
        p.text(828, y - 2, f'{f["peak_K"]:,.0f} K', 27, INK, 650)
        p.text(828, y + 25, f'{f["wien_um"]:.2f} µm peak', 19, DIM)
        p.text(1055, y - 2, description, 24, INK, 600)
        v = f["peak_cd_m2"]
        p.text(
            1055, y + 25, ("<0.001" if v < 0.001 else f"{v:.2f}") + " cd/m²", 19, DIM
        )
    p.line(60, 665, 1380, 665)
    p.text(60, 718, "SpaceX Starmind AI1", 32, INK, 650)
    p.text(60, 755, "Published compute payload", 21, DIM)
    for i, (val, tag) in enumerate([(AI_AVG, "Average"), (AI_PEAK, "Peak")]):
        y = 818 + 54 * i
        p.text(60, y, tag, 22)
        p.rect(175, y - 17, val, 19, SKY, 4)
        p.text(454, y, f"{val} kW", 22, SKY, 600)
    p.line(618, 700, 618, 894)
    ratio = fins["departure"]["load_MW"] * 1000 / AI_PEAK
    p.text(671, 751, f"{ratio:.0f}×", 62, HEAT, 700)
    p.text(880, 723, "Orion departure heat load", 25, INK, 600)
    p.text(880, 753, "divided by AI1 peak compute power", 23, DIM)
    p.text(671, 814, "AI1 targets open sky for cooling. Orion’s fins", 23)
    p.text(671, 848, "see open sky in about 45% of weighted directions.", 23)
    p.text(671, 885, "SpaceX gives no radiator rating in the cited AI1 spec.", 20, DIM)
    p.save(
        "thermal-glow",
        "Orion model with brake loop mass, before heat diversion. Illustrative colors. Power scale only. Sources include SpaceX AI1 and CIE V(λ).",
    )


if __name__ == "__main__":
    result = hot_return.study()
    route(result)
    glow(result)
