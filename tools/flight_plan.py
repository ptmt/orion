"""Draw the selected nominal trip. Requires Playwright and Chrome or Chromium."""

from base64 import b64encode
from itertools import groupby, pairwise
from math import atanh, sinh
from pathlib import Path
from random import Random
from xml.sax.saxutils import escape

if __package__:
    from . import mission
else:
    import mission

W, H = 1600, 1440
LEFT, RIGHT = 308, 1520
INK, DIM, GRID = "#F2F6FB", "#ADC1D4", "#30445A"
BLUE, GREEN, GOLD = "#68D9FF", "#80E8CD", "#FFB866"


def profile():
    """Integrate secondary power against proper time on each side of the cutoffs."""
    ship = mission.evaluate()
    flight = mission.flight(ship, steps=240)
    if not flight["stopped"]:
        raise ValueError(f"Nominal flight failed at {flight['first']}")
    legs = []
    for phase, rows in groupby(flight["trace"], key=lambda row: row["phase"]):
        if phase == "shutdown":
            break
        points = list(rows)
        energy = sum(
            (b["year"] - a["year"]) *
            (a["screen_secondaries_W"] + b["screen_secondaries_W"]) / 2
            for a, b in pairwise(points)
        ) * mission.model.YEAR / 1e12
        legs.append((points, energy))
    return ship, legs


def poster(ship, legs):
    spec = ship["spec"]["mission"]
    years = ship["onboard_years"]
    beta = spec["cruise_c"]
    peak = max(row["screen_secondaries_W"] for rows, _ in legs for row in rows)
    # Constant proper acceleration gives linear rapidity on each powered leg.
    coast = ship["legs"]["coast_years"]
    u = atanh(beta)
    earth = (years - coast) * sinh(u) / u + coast * (1 - beta**2) ** -0.5

    def x(year):
        return LEFT + (RIGHT - LEFT) * year / years

    nodes = [rows[0] for rows, _ in legs] + [legs[-1][0][-1]]
    xs = [x(row["year"]) for row in nodes]
    a, b, c, d = xs
    middle = (b + c) / 2
    mids = [(l + r) / 2 for l, r in pairwise(xs)]
    svg = []
    add = svg.append

    def label(px, py, value, size=22, color=INK, weight=500, anchor="start",
              tracking=0, mono=False):
        font = "Menlo,Consolas,monospace" if mono else "Helvetica Neue,Arial,sans-serif"
        add(f'<text x="{px:g}" y="{py}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" letter-spacing="{tracking}" '
            f'fill="{color}">{escape(value)}</text>')

    def line(x1, y1, x2, y2, color=GRID, width=1.5, dash="none"):
        add(f'<path d="M{x1:g} {y1} L{x2:g} {y2}" stroke="{color}" '
            f'stroke-width="{width}" stroke-dasharray="{dash}" fill="none"/>')

    def dot(px, py, color, radius=6):
        add(f'<circle cx="{px:g}" cy="{py}" r="{radius}" fill="#091625" '
            f'stroke="{color}" stroke-width="3.5"/>')

    def row_title(y, title, caption, color=INK):
        label(62, y, title, 28, color, 650, tracking=-0.7)
        label(62, y + 32, caption, 20, DIM)

    def curve(key, top, base, limit, color, gradient):
        points = " ".join(
            f'{x(p["year"]):.2f},{base - (base-top)*p[key]/limit:.2f}'
            for rows, _ in legs for p in rows
        )
        add(f'<polygon points="{points}" fill="url(#{gradient})"/>')
        add(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="5"/>')
        for px, py in zip(xs, (base, top, top, base)):
            dot(px, py, color)

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" aria-labelledby="title description">')
    add("""<title id="title">Orion flight plan</title>
    <desc id="description">Speed, signed acceleration, secondary radiation at the bow
    and proposed low-speed scout support, aligned by years aboard Orion.</desc>
    <defs>
      <linearGradient id="sky" x2="0" y2="1">
        <stop stop-color="#030a15"/><stop offset="1" stop-color="#0b1b2c"/>
      </linearGradient>
      <radialGradient id="halo">
        <stop stop-color="#3779ac" stop-opacity=".36"/>
        <stop offset="1" stop-color="#154572" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="star">
        <stop stop-color="#fff"/><stop offset=".09" stop-color="#fff0cf"/>
        <stop offset=".27" stop-color="#ffc576" stop-opacity=".45"/>
        <stop offset="1" stop-color="#ff9940" stop-opacity="0"/>
      </radialGradient>
      <g id="scout" fill="none" stroke="#80e8cd" stroke-width="2.4" stroke-linejoin="round">
        <path d="M-19 -5H-8L-4 -10L13 -5L18 0L13 5L-4 10L-8 5H-19Z" fill="#13363c"/>
        <path d="M-12 -6V-14H0M-12 6V14H0M7 -6V6M-6 0H2"/>
        <path d="M24 -6Q29 0 24 6M30 -10Q38 0 30 10" stroke-width="2"/>
      </g>
    </defs>""")
    for name, color in (("speed", BLUE), ("power", GOLD)):
        add(f'<defs><linearGradient id="{name}" x2="0" y2="1">'
            f'<stop stop-color="{color}" stop-opacity=".34"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity=".03"/>'
            '</linearGradient></defs>')

    # Use the project render directly, with the bow facing the direction of travel.
    add(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    add('<ellipse cx="1130" cy="158" rx="560" ry="305" fill="url(#halo)"/>')
    render = mission.OUT.parent / "current" / "Orion.webp"
    add(f'<image href="data:image/webp;base64,{b64encode(render.read_bytes()).decode()}" width="700" height="295.3125" '
        'transform="translate(1472 302) rotate(180)" style="mix-blend-mode:lighten"/>')
    rng = Random(21)
    for _ in range(330):
        px, py = rng.randrange(8, W), rng.randrange(0, 292)
        if px < 765 and py > 28 or 812 < px < 1435 and abs(py - (145 - (px-1120)*.28)) < 98:
            continue
        add(f'<circle cx="{px}" cy="{py}" r="{rng.uniform(.4, 1.65):.1f}" '
            f'fill="#e1efff" opacity="{rng.uniform(.18, .8):.2f}"/>')
    add("""<g transform="translate(1492 83)">
      <circle r="60" fill="url(#star)"/>
      <path d="M-47 0L-3 -2L0 -32L3 -2L47 0L3 2L0 32L-3 2Z" fill="#fff5df"/>
    </g>
    <g transform="translate(83 55) rotate(-32)" fill="none" stroke="#68d9ff">
      <circle r="15" stroke-width="2"/><ellipse rx="26" ry="7" stroke-width="2"/>
      <circle cx="20" cy="-4" r="3" fill="#68d9ff"/>
    </g>""")
    label(122, 62, f'FICTIONAL DRIVE   /   {spec["crew"]} CREW   /   {ship["length_m"]} M',
          18, BLUE, 600, tracking=2, mono=True)
    label(58, 158, "Orion flight plan", 88, INK, 700, tracking=-3.6)
    for px, value, caption in (
        (62, spec["distance_ly"], "light-years"),
        (279, years, "years aboard"),
        (512, earth, "years on Earth"),
    ):
        label(px, 232, f"{value:.2f}", 48, INK, 600, tracking=-1.5)
        label(px + 1, 268, caption, 23, DIM)

    line(62, 306, 1538, 306)
    label(62, 362, "MILESTONES", 18, DIM, 600, tracking=2, mono=True)
    label(62, 414, "Years aboard", 22)
    label(62, 451, "Distance flown", 21, DIM)
    line(a, 375, d, 375, "#8caac3", 2)
    for i, (px, p, title) in enumerate(zip(xs, nodes, (
        "Earth departure", "Coast begins", "Braking begins", "Arrival at rest",
    ))):
        anchor = ["start", "middle", "middle", "end"][i]
        label(px, 353, title, 24, INK, 600, anchor, -0.4)
        dot(px, 375, INK, 7)
        label(px, 419, f'{p["year"]:.2f}', 30, INK, 600, anchor, mono=True)
        label(px, 451, f'{p["distance_ly"]:.2f} ly', 20, DIM, 500, anchor, mono=True)
        line(px, 474, px, 1136, "#456179", 1.5, "5 7")
    for yr in range(1, int(years)):
        line(x(yr), 370, x(yr), 380, "#8caac3", 2)
    for px in mids:
        add(f'<path d="M{px-7} 368l9 7-9 7" fill="none" stroke="{INK}" stroke-width="3"/>')

    row_title(565, "Speed", "Earth frame", BLUE)
    for py, value in ((515, beta), (598, beta/2), (681, 0)):
        line(a, py, d, py, GRID, 1.3, "5 5" if value else "none")
        label(a - 18, py + 7, f"{value:.2f}c" if value else "0", 19, DIM, anchor="end", mono=True)
    curve("beta", 515, 681, beta, BLUE, "speed")
    label(middle, 573, f"{beta:.2f}c", 40, INK, 650, "middle", -1)
    label(middle, 628, f"{beta * mission.model.C / 1000:,.0f} km/s", 20, INK, 500, "middle")
    for px, (rows, _), name in zip(mids, legs, ("Accelerate", "Coast", "Brake")):
        duration = rows[-1]["year"] - rows[0]["year"]
        label(px, 718, f"{name}  ·  {duration:.2f} yr", 23, INK, 600, "middle")

    row_title(812, "Acceleration", "Felt aboard", GREEN)
    line(a, 827, d, 827)
    add(f'<path d="M{a} 827V780H{b}V827H{c}V874H{d}V827" '
        f'stroke="{GREEN}" stroke-width="4" fill="{GREEN}" fill-opacity=".09"/>')
    for px, py, sign, caption in zip(mids, (815, 808, 862), ("+", "", "−"),
                                      ("Aft engines", "Engines off", "Bow engines · nose forward")):
        value = f"{sign}{spec['acceleration_g']:.2f} g" if sign else "0 g"
        label(px, py, value, 27, GREEN, 600, "middle", mono=True)
        label(px, 912, caption, 21, DIM, 500, "middle")
    dot(d, 827, GREEN)

    row_title(992, "Radiation", "At the bow shield", GOLD)
    label(62, 1123, f"≈ {sum(e for _, e in legs):.2f} TJ total", 23, GOLD, 600)
    line(a, 1082, d, 1082)
    line(a, 962, d, 962, GRID, 1.3, "5 5")
    label(a-18, 969, f"{peak / 1000:.0f} kW", 19, DIM, anchor="end", mono=True)
    label(a-18, 1089, "0", 19, DIM, anchor="end", mono=True)
    curve("screen_secondaries_W", 962, 1082, peak, GOLD, "power")
    label(middle, 1019, f"{legs[1][1] / sum(e for _, e in legs):.0%}", 36, INK, 650, "middle")
    label(middle, 1049, "of total energy", 20, INK, 500, "middle")
    for px, (_, energy) in zip(mids, legs):
        label(px, 1123, f"{energy:.2f} TJ", 24, GOLD, 600, "middle", mono=True)

    line(62, 1160, 1538, 1160)
    row_title(1217, "Scout drones", "Proposed support")
    for px, title, anchor in ((a, "Departure", "start"), (d, "Final approach", "end")):
        offset = 68 if anchor == "start" else -68
        add(f'<use href="#scout" transform="translate({px + offset/3} 1224)"/>')
        label(px + offset, 1232, title, 23, GREEN, 600, anchor)
    line(520, 1224, 696, 1224, GRID, 2, "4 6")
    line(1132, 1224, 1255, 1224, GRID, 2, "4 6")
    label(middle, 1231, "No active interception at cruise", 22, DIM, 500, "middle")
    line(62, 1285, 1538, 1285)
    label(62, 1326, "LOW-SPEED ASSIST", 18, GREEN, 600, tracking=1.6, mono=True)
    label(62, 1363, "Scouts would fly ahead and to both sides, tracking", 22)
    label(62, 1395, "crossing meteoroids and warning Orion of close passes.", 22)
    label(801, 1326, "SECONDARY RADIATION ONLY", 18, GOLD, 600, tracking=1.6, mono=True)
    label(801, 1363, "The model assigns 10% of incoming gas and dust energy", 22)
    label(801, 1395, "to secondary particles. Crew dose remains unknown.", 22)
    add("</svg>")
    return "".join(svg)


def export():
    from playwright.sync_api import sync_playwright

    drawing = poster(*profile())
    with sync_playwright() as pw:
        channel = None if Path(pw.chromium.executable_path).exists() else "chrome"
        browser = pw.chromium.launch(channel=channel)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
        page.set_content(f"""<!doctype html><meta charset="utf-8"><title>Orion flight plan</title>
            <style>@page {{size:{W}px {H}px;margin:0}}body{{margin:0}}svg{{display:block}}</style>
            {drawing}""")
        page.screenshot(path=mission.OUT / "flight-plan.png")
        page.pdf(path=mission.OUT / "flight-plan.pdf", prefer_css_page_size=True, print_background=True)
        browser.close()


if __name__ == "__main__":
    export()
