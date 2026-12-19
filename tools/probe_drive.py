"""Blender probe using the split-hull geometry and direct-sky sampler."""

import json
import sys
from pathlib import Path
from math import pi, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
import check_split_layout as layout
from drive_fit import reservations, exhaust
from mathutils import Vector


def sleeve(name, bounds, half=False, n=192):
    a, b, r, R = bounds
    # Start on +Z. The open view retains the far (+Y) half.
    count = n // 2 + 1 if half else n
    vertices = [
        Vector((x, radius * sin(2*pi*i/n), radius * cos(2*pi*i/n)))
        for i in range(count) for x, radius in [(a,r), (a,R), (b,R), (b,r)]
    ]
    faces = []
    for i in range(count - int(half)):
        j = (i + 1) % count
        for k in range(4):
            h = (k + 1) % 4
            faces.append((4*i+k, 4*j+k, 4*j+h, 4*i+h))
    if half:
        faces.extend([(3,2,1,0), tuple(range(len(vertices)-4, len(vertices)))])
    return name, vertices, faces


def probe(d):
    q = layout.shape(d, 115, 40, True, fin_inset=.001 if d > 17 else 0)
    members = layout.frame_members()
    gap = q["axis"] - q["rr"] - .05 - 1.92
    bays = reservations(gap)
    solids = [sleeve(name, bounds) for name, bounds in bays.items()]
    other = layout.tree([*members, *q["guarded"], *q["fins"], q["core"],
                         q["keepout"], q["nose"], q["aft"]])
    hits = [s[0] for s in solids if layout.tree([s]).overlap(other)]
    beam = sleeve("Exhaust", (114.6, 115.3, 2.25, 3.1))
    disk_hit = bool(layout.tree([beam]).overlap(layout.tree([q["aft"]])))
    assert disk_hit == exhaust(q["ar"])["blocked"]
    solid_sky = layout.sky(q, True, 18, 96, members + solids)
    aperture = 3.35
    q["aft"] = sleeve("Open disk", (115, 115.22, aperture, q["ar"]), n=96)
    guarded = sleeve("Guarded plume", (114.6, 115.3, 2.04,
                                       exhaust(q["ar"])["required_open_radius_m"]))
    open_hit = bool(layout.tree([guarded]).overlap(layout.tree([q["aft"], q["core"]])))
    assert aperture * cos(pi / 96) > exhaust(q["ar"])["required_open_radius_m"]
    return dict(diameter_m=d, bounds_m=bays, contacts=hits, disk_hit=disk_hit,
                solid_sky=solid_sky, aperture_m=aperture, open_hit=open_hit,
                sky=layout.sky(q, True, 18, 96, members + solids))


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--") + 1])
    out.mkdir(parents=True, exist_ok=True)
    rows = [probe(d) for d in (17, 19, 19.5)]
    (out / "probe.json").write_text(json.dumps(rows, indent=2) + "\n")
