"""Measure optical centres and orientations at the actual exposure frames."""

import bpy
import numpy as np
from pathlib import Path
import math, csv
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage13"
# Title, shot in the new edit, set, first and last exposed Blender frames.
rows = [
    ("Tank 06B", "tandem", "tank", 1, 49),
    ("Lunar pursuit", "flight13", "flight", 1, 202),
    ("Losing grip", "grip13", "grip", 111, 135),
    ("At the switch", "send13", "contact", 22, 55),
    ("Loss of balance", "fall13", "contact", 56, 82),
    ("Stored call", "sent13", "contact", 109, 146),
    ("At the rail", "rail13", "bedside", 1, 39),
    ("Infusion line", "arm13", "bedside", 109, 165),
]
with (OUT / "edit.csv").open() as fp:
    times = {row["reel"]: int(row["timeline_in"]) for row in csv.DictReader(fp)}
samples = defaultdict(list)
previous = dict(tank=("voyage4/clamp", 51, 108), flight=("voyage8/orbit", 1, 84))
for version in (12, 13):
    last = None
    for label, key, scene, a, b in rows:
        path = f"voyage{version}/{scene}"
        if version == 12 and scene in previous:
            path, a, b = previous[scene]
        if path != last:
            bpy.ops.wm.open_mainfile(
                filepath=str(ROOT / "renders" / (path + ".blend")), use_scripts=False, load_ui=False
            )
            last = path
        s = bpy.context.scene
        pos = []
        turn = []
        focus = []
        for i in range(a, b + 1):
            s.frame_set(i)
            c = s.camera
            m = c.matrix_world
            pos.append(tuple(m.translation))
            quat = np.array(m.to_quaternion(), float)
            quat /= np.linalg.norm(quat)
            if i > a:
                turn.append(48 * math.degrees(math.acos(min(1, abs(quat @ q)))))
            q = quat
            focus.append(c.data.dof.focus_distance if c.data.dof.use_dof else 0)
        speed = np.linalg.norm(np.diff(pos, axis=0), axis=1) * 24
        samples[key].append((speed, np.array(turn), np.array(focus)))

w, h = 1400, 1156
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#0c141f"/>'
]


def line(x, y, x1, y1, color="#263442"):
    svg.append(f'<path d="M{x} {y}L{x1} {y1}" stroke="{color}" fill="none"/>')


def text(x, y, s, size=16, color="#dfeaf1", weight=400, anchor="start"):
    svg.append(
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica,Arial,sans-serif" fill="{color}" font-weight="{weight}" font-size="{size}">{s}</text>'
    )


def draw(points, x, y, width, height, limit, color, dashed):
    style = 'stroke-dasharray="6 4"' if dashed else ""
    d = " ".join(
        f"{x+width*i/(len(points)-1):.1f},{y-height*v/limit:.1f}" for i, v in enumerate(points)
    )
    svg.append(
        f'<polyline points="{d}" stroke="{color}" stroke-width="2.7" fill="none" stroke-linejoin="round" {style}/>'
    )


teal, gold, muted = "#57e1d3", "#ffbd72", "#9aaec3"
text(42, 43, "O R I O N     /     C A M E R A    S T U D Y", 15, gold, 600)
text(42, 91, "Movement through the cut", 38, "#f1f5f8", 600)
for i, (color, name) in enumerate(((gold, "Cut 12"), (teal, "Cut 13"))):
    x = 1035 + 172 * i
    draw([0, 0], x, 78, 56, 1, 1, color, i == 0)
    text(x + 69, 84, name, 19, color, 600)
text(42, 138, "SHOT  /  CUT 13", 15, muted, 600)
columns = [(315, "TRAVEL  /  m/s"), (680, "TURN  /  °/s"), (1045, "FOCUS  /  m")]
for x, title in columns:
    text(x, 138, title, 15, muted, 600)
for i, (label, key, scene, a, b) in enumerate(rows):
    y = 157 + i * 112
    line(42, y, 1358, y)
    text(42, y + 43, label, 22, "#eff6fa", 600)
    t = times[key]
    text(42, y + 73, f"{t//1440:02}:{t//24%60:02}:{t%24:02}    /    {b-a+1} frames", 16, muted)
    for j, (x, _) in enumerate(columns):
        before, after = [d[j] for d in samples[key]]
        if scene in previous and j == 2:
            text(x, y + 64, "Deep focus" if scene == "flight" else "Different setups", 16, muted)
            continue
        top = max(max(before), max(after))
        for fraction in (0, 0.5, 1):
            z = y + 87 - 53 * fraction
            line(x, z, x + 308, z, "#1c2a38" if fraction else "#3a4958")
        for k, (v, col) in enumerate(((before, gold), (after, teal))):
            draw(v, x, y + 87, 308, 53, top or 1, col, k == 0)
        text(x + 308, y + 23, f"{top:.2f}", 14, muted, 400, "end")
line(42, 1053, 1358, 1053)
text(
    42,
    1091,
    "Each shot runs from left to right on its own time scale. Each graph starts at zero and shows its shared maximum at upper right.",
    17,
)
text(
    42,
    1124,
    "Timecodes use minutes, seconds and frames at 24 fps. Travel is relative to the set. The lunar camera moves relative to Orion.",
    17,
    muted,
)
svg.append("</svg>")
(OUT / "motion.svg").write_text("\n".join(svg))
