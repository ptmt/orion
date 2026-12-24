"""Centre flight display and adjacent instrument textures, in English."""

from functools import lru_cache
import json
from math import cos, sin, radians
from pathlib import Path
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/stern/long"
W, H = 2560, 1440
BG = "#09132b"
DIM = "#a3b5d3"
LINE = "#394e72"
TEXT = "#eef5ff"
BLUE = "#6ccaff"
GOLD = "#ffca7b"
SANS = "/System/Library/Fonts/HelveticaNeue.ttc"


@lru_cache(None)
def font(size, medium):
    return ImageFont.truetype(SANS, size, index=10 if medium else 0)


def label(d, xy, text, size, colour=TEXT, medium=False, anchor="lm"):
    d.text(xy, text, font=font(size, medium), fill=colour, anchor=anchor)


def page():
    # Night palette with a slight variation in panel luminance.
    ramp = Image.linear_gradient("L").resize((W, H))
    return ImageOps.colorize(ramp, "#131f40", "#081126")


def pos(x, y):
    return round(441 + x * 10.8), round(726 - y * 10.8)


def vehicle(img):
    # The plan camera covers exactly 118 x 22 m, with 1.5 m clear at the bow.
    plan = Image.open(OUT / "plan.png").convert("RGBA")
    size = (round(118 * 10.8), round(22 * 10.8))
    alpha = plan.getchannel("A")
    grey = ImageOps.grayscale(plan)
    hull = ImageOps.colorize(grey, "#465e80", "#ffffff", mid="#9cacc4")
    hull.putalpha(alpha)
    hull = hull.resize(size, Image.Resampling.LANCZOS)
    img.paste(hull, pos(-1.5, 11), hull)


def nav(d, active):
    d.rectangle((0, 1320, W, H), "#0d1832")
    d.line((0, 1320, W, 1320), LINE, 2)
    for i, name in enumerate(
        ("Guidance", "Vehicle", "Propulsion", "Power", "Thermal", "Comms")
    ):
        x = 60 + i * 325
        ink = TEXT if i == active else DIM
        if i == active:
            d.rectangle((x, 1320, x + 275, 1325), BLUE)
        label(d, (x + 138, 1380), name, 35, ink, i == active, "mm")
    label(d, (2494, 1380), "AUTO", 32, BLUE, True, "rm")


def heading(d, x, title):
    label(d, (x, 54), title, 30, DIM)


def readout(d, x, value, unit):
    label(d, (x, 124), value, 60)
    if unit:
        dx = d.textlength(value, font=font(60, False))
        label(d, (x + dx + 14, 130), unit, 36, DIM)


def backdrop(row):
    img = page()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 187), "#0a142d")
    d.line((0, 187, W, 187), LINE, 2)
    for x, title, value, unit in [
        (65, "Flight phase", "Main burn", ""),
        (746, "Velocity", f"{row['beta']:.4f}", "c"),
        (1296, "Acceleration", "0.100", "g"),
        (1970, "Engine cutoff", "", ""),
    ]:
        heading(d, x, title)
        if value:
            readout(d, x, value, unit)
    # Concentric range marks are centred on the magnetic-field sample.
    x, y = pos(24, 7.8)
    d.line((1850, 188, 1850, 1319), LINE, 2)
    label(d, (66, 263), "Particle environment", 43, TEXT, True)
    label(d, (1790, 263), "Plan view", 32, DIM, False, "rm")
    for radius in (108, 216, 324):
        d.ellipse(
            (x - radius, y - radius, x + radius, y + radius), outline="#2a3e62", width=2
        )
    for i in range(0, 360, 5):
        a = radians(i)
        length = 12 if i % 30 == 0 else 5
        d.line(
            [(x + t * cos(a), y + t * sin(a)) for t in (324, 324 - length)],
            "#5b7299",
            2,
        )
    for xx in range(55, 1790, 32):
        d.line((xx, 726, xx + 14, 726), "#53698e", 2)
    # One direct readout, tied to the field probe on the ship.
    d.line([(x, y), (x + 115, 446), (x + 225, 446)], BLUE, 2)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), BLUE)
    label(d, (x + 239, 444), f"{row['field_T']:.3f} T", 42, BLUE, True)
    for xx, colour, name in [(70, BLUE, "Protons"), (375, GOLD, "Dust")]:
        d.line((xx, 1232, xx + 59, 1232), colour, 3)
        d.ellipse((xx + 53, 1226, xx + 65, 1238), colour)
        label(d, (xx + 88, 1232), name, 33)
    label(d, (757, 1232), "Simulation   0.30 µs/s", 31, DIM)
    d.line((1568, 1232, 1784, 1232), DIM, 2)
    for xx in (1568, 1784):
        d.line((xx, 1222, xx, 1242), DIM, 2)
    label(d, (1676, 1192), "20 m", 30, DIM, False, "mm")

    # Keep units next to values and right-align both sections on the same axis.
    def group(y, name, rows):
        label(d, (1905, y), name, 40, TEXT, True)
        d.line((1905, y + 46, 2502, y + 46), LINE, 2)
        for i, (title, value, unit) in enumerate(rows):
            yy = y + 129 + i * 110
            label(d, (1905, yy), title, 34, DIM)
            label(d, (2502, yy), f"{value} {unit}", 40, TEXT, False, "rm")

    group(
        263,
        "Protection",
        [
            ("Coil groups", "3", "online"),
            ("Shield temp (est.)", f"{row['screen_estimate_K']:.0f}", "K"),
            ("Heat load", f"{row['screen_heat_W']*.001:.1f}", "kW"),
        ],
    )
    group(
        761,
        "Propulsion",
        [
            ("Propellant", f"{row['working_t']:.2f}", "t"),
            ("Antimatter", f"{row['each_source_t']:.2f}", "t"),
            ("Mass flow", f"{row['flow_kg_s']*1000:.2f}", "g/s"),
            ("Radiators", f"{row['hot_K']:.0f}", "K"),
        ],
    )
    nav(d, 1)
    return img


GUIDANCE_CENTRE = (2100, 734)


def guidance(t):
    # Magnified pointing errors in milliradians. The inertial reference stays fixed.
    img = guidance_face().copy()
    d = ImageDraw.Draw(img)
    x, y = GUIDANCE_CENTRE

    def error(sec):
        return (
            0.21 * sin(1.54 * sec) + 0.062 * cos(3.2 * sec),
            0.16 * cos(1.82 * sec + 1) + 0.052 * sin(3.71 * sec),
        )

    yaw, pitch = error(t)
    for dx, name, value in [(1748, "Yaw", yaw), (2210, "Pitch", pitch)]:
        label(d, (dx, 1222), name, 32, DIM)
        label(d, (dx + 115, 1222), f"{value:+.2f}", 40)
    # A short fading history leads to the current pointing solution.
    for j in range(24, -1, -1):
        a, b = error(t - j / 24)
        u, v = x + a * 620, y - b * 620
        if j < 24:
            d.line([prev, (u, v)], (99, 195 - 5 * j, 247 - 5 * j), 5)
        prev = (u, v)
    d.line([(u, v - 22), (u + 22, v), (u, v + 22), (u - 22, v), (u, v - 22)], BLUE, 6)
    d.ellipse((u - 5, v - 5, u + 5, v + 5), TEXT)
    return img


@lru_cache(None)
def guidance_face():
    img = page()
    d = ImageDraw.Draw(img)
    nav(d, 0)
    d.line((0, 187, W, 187), LINE, 2)
    heading(d, 1748, "Attitude control")
    readout(d, 1748, "Auto", "")
    label(d, (2492, 116), "Inertial", 36, BLUE, True, "rm")
    label(d, (1748, 254), "Pointing error", 36, TEXT, True)
    label(d, (2492, 254), "mrad", 32, DIM, False, "rm")
    x, y = GUIDANCE_CENTRE
    for r in (155, 310, 383, 403):
        d.ellipse((x - r, y - r, x + r, y + r), outline="#547199", width=3)
    for i in range(0, 360, 3):
        a = radians(i)
        d.line(
            [
                (x + r * cos(a), y + r * sin(a))
                for r in (383, 356 if i % 15 == 0 else 373)
            ],
            DIM,
            3,
        )
    for sign in (-1, 1):
        for i in range(1, 6):
            offset = sign * i * 62
            d.line((x + offset, y - 9, x + offset, y + 9), DIM, 3)
            d.line((x - 9, y + offset, x + 9, y + offset), DIM, 3)
        d.line((x + sign * 16, y, x + sign * 354, y), DIM, 3)
        d.line((x, y + sign * 16, x, y + sign * 354), DIM, 3)
    d.ellipse((x - 32, y - 32, x + 32, y + 32), outline=TEXT, width=4)
    label(d, (x + 261, y - 36), "0.5", 27, DIM, False, "mm")
    return img


@lru_cache(None)
def power_face(margin, cold, pumps):
    img = page()
    d = ImageDraw.Draw(img)
    nav(d, 3)
    d.line((0, 187, W, 187), LINE, 2)
    heading(d, 65, "Systems")
    readout(d, 65, "Power", "")
    label(d, (1080, 116), "History    6 s", 34, DIM, False, "rm")
    for y, name, value in [
        (266, "Bus margin", f"{margin:.1f} kW"),
        (596, "Cold stage", f"{cold:.1f} W reserve"),
        (926, "Pumps", f"{pumps} active"),
    ]:
        label(d, (68, y), name, 36, DIM)
        label(d, (68, y + 80), value, 48)
        d.line((65, y + 258, 1080, y + 258), LINE, 2)
        if y < 900:
            for i in range(7):
                x = 68 + 166 * i
                d.line((x, y + 130, x, y + 232), LINE, 2)
            d.line((68, y + 181, 1064, y + 181), LINE, 2)
    label(d, (68, 1244), "Distribution", 34, DIM)
    label(d, (1064, 1244), "Bus A   /   Bus B", 34, BLUE, True, "rm")
    return img


def power(t, row):
    count = row["active_paths"]
    img = power_face(row["power_margin_kW"], row["cold_margin_W"], count).copy()
    d = ImageDraw.Draw(img)
    # Illustrative ripple below the precision of the mission readouts.
    for i, y in enumerate((447, 777)):

        def point(j):
            sec = t - j / 48
            phase = sec * (4.1 if i else 6.7)
            ripple = 23 * sin(phase) + 11 * cos(phase * 2.7) + 5 * sin(phase * 5.4)
            return (1064 - 996 * j / 288, y - ripple)

        trace = [point(j) for j in range(289)]
        colour = ("#73caff", "#7adbcd")[i]
        d.line(trace, colour, 5)
        x, v = trace[0]
        d.ellipse((x - 10, v - 10, x + 10, v + 10), colour)
    # Poll each active path without changing its on/off indication.
    for j in range(count):
        x = 68 + 996 * j / count
        end = x + 996 / count - 12
        d.rectangle((x, 1086, end, 1100), BLUE)
        label(d, (0.5 * (x + end), 1138), f"{j+1:02d}", 29, DIM, False, "mm")
        if j == int(t * 6) % count:
            d.rectangle((x, 1052, end, 1073), TEXT)
    return img


def encode(path, frame):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "3",
        "-crf",
        "13",
        "-movflags",
        "+faststart",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(480):
            encoder.stdin.write(frame(i).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg failed")


def main():
    data = json.loads((OUT / "telemetry.json").read_text())
    if "--centre" not in sys.argv:
        for name, draw in [
            ("guidance", guidance),
            ("systems", lambda t: power(t, data["sample"])),
        ]:
            draw(14).save(OUT / f"{name}.png")
            if "--still" not in sys.argv:
                encode(OUT / f"{name}.mp4", lambda i: draw(i / 24))
    if "--sides" in sys.argv:
        return
    bg = backdrop(data["sample"])
    rng = random.Random(222)
    dust = [(rng.uniform(-32, 32), rng.uniform(0, 195)) for _ in range(80)]
    tracks = [(phase, [pos(*p) for p in points]) for phase, points in data["ions"]]
    probe = (915, 410, 1110, 480)
    patch = bg.crop(probe)

    def frame(i):
        image = bg.copy()
        d = ImageDraw.Draw(image)
        seconds = i / 24
        readout(d, 1970, f"T−00:{20-seconds:05.2f}", "")
        for y, start in dust:
            x = (start + seconds * 45) % 195 - 44
            if x > 126 or x < -34 or (abs(y) < 9.75 and x > 0):
                continue
            xx, yy = pos(x, y)
            d.line((xx - 17, yy, xx, yy), "#a07e57", 2)
            d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), GOLD)
        for phase, path in tracks:
            index = int((phase * 300 + seconds * 45) * 4) % 1200
            if not 16 <= index < len(path):
                continue
            xx, yy = path[index]
            if not (78 < xx < 1800 and 342 < yy < 1120):
                continue
            for j, colour in enumerate(
                ("#a7eaff", "#65bfe9", "#4c8fbb", "#38658d", "#294569")
            ):
                end = index - 10 * j
                if end <= 0:
                    break
                tail = path[max(0, end - 10) : end + 1]
                if all(58 < x < 1810 and 330 < y < 1132 for x, y in tail):
                    d.line(tail, colour, 3 if j < 2 else 2)
            d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), "#c1f3ff")
        image.paste(patch, probe)
        return image

    # In the editable Blender console a linked model sits above the LCD.
    # The standalone video and fast preview need the orthographic render baked in.
    if "--still" not in sys.argv:
        encode(OUT / "instruments.mp4", frame)
    vehicle(bg)
    frame(336).save(OUT / "monitor.png")
    if "--still" in sys.argv:
        return
    encode(ROOT / "references/Orion-flight-display.mp4", frame)


if __name__ == "__main__":
    main()
