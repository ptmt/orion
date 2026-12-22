"""Blender 5.2. Trace incremental thermal power through the mission envelopes."""

import json
from collections import Counter
from math import cos, sin, pi, sqrt, radians
from pathlib import Path
from random import Random
import sys

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_mission import X, basis, build, layout
from probe_magnetic_shield import windings, LAYOUTS
from probe_fore_drive import HOUSING, DEPTH, AZIMUTHS
from fore_pickups import node

OFFSET = 0.0002
LIMIT = 512
PAIR = AZIMUTHS[::2]
AREA = len(PAIR) * pi * HOUSING * (2 * DEPTH + HOUSING)


def diffuse(n, rand):
    u = n.orthogonal().normalized()
    v = n.cross(u)
    r, a = rand(), 2 * pi * rand()
    return sqrt(1 - r) * n + sqrt(r) * (cos(a) * u + sin(a) * v)


def feed(rand):
    # Two source and two fluid corridors inside the warm sleeve.
    radial, tangent = basis(PAIR[int(rand() * len(PAIR))])
    sign = 1 if rand() < 0.5 else -1
    a = 2 * pi * rand()
    n = cos(a) * radial + sin(a) * tangent
    p = (21 + 15 * rand()) * X + 6.55 * radial + sign * 0.45 * tangent
    return p + 0.10 / cos(pi / 48) * n, n


def housing(rand):
    # The first opposing pair, side and closed back only. Exclude the jet aperture.
    radial, tangent = basis(PAIR[int(rand() * len(PAIR))])
    angle = radians(20)
    axis = -cos(angle) * X + sin(angle) * radial
    x, radius = node(19.5)
    rear = x * X + radius * radial
    a = 2 * pi * rand()
    n = cos(a) * (sin(angle) * X + cos(angle) * radial) + sin(a) * tangent
    if rand() < HOUSING / (2 * DEPTH + HOUSING):
        return rear + HOUSING * sqrt(rand()) * n, -axis
    return rear + DEPTH * rand() * axis + HOUSING * n, n


def fin(q, active, rand):
    # Rejection sampling for dA*T^4, same profile and taper as layout.sky.
    start = q["xf"]
    while True:
        f = rand()
        x = start + f * (q["end"] - start)
        width = q["R"](x) - 2
        if rand() * (q["R"](start) - 2) < width * (1 - 50 * f / 1300) ** 4:
            break
    i = active[int(rand() * len(active))]
    u, n = basis(35 + 45 * i)
    if rand() < 0.5:
        n = -n
    return x * X + (2 + width * rand()) * u + 0.023 * n, n


def redistribute(cell, rand):
    # Isothermal individual capsule. Sample cylinder or hemispheres by area.
    left, right, y, z, radius = cell
    a = 2 * pi * rand()
    u = Vector((0, cos(a), sin(a)))
    if rand() * (right - left + 2 * radius) < 2 * radius:
        c = 2 * rand() - 1
        n = c * X + sqrt(1 - c * c) * u
        x = left if c < 0 else right
    else:
        n = u
        x = left + (right - left) * rand()
    return Vector((x, y, z)) + radius * n, n


def scene(q, parts, wrap):
    coils = [p for zone in LAYOUTS["wrap"] for p in windings(zone)] if wrap else []
    objects = [
        q["nose"],
        q["keepout"],
        q["core"],
        *q["guarded"],
        *q["fins"],
        *parts,
        *coils,
    ]
    names = [name for name, _, faces in objects for _ in faces]
    cells = {}
    for name, vertices, _ in q["guarded"]:
        a, b = vertices[0], vertices[-1]
        radius = q["rr"] + 0.05
        cells[name] = (a.x + radius, b.x - radius, a.y, a.z, radius)
    return layout.tree(objects), names, cells, {part[0] for part in coils}


def trace(geometry, q, source, active, mixed, count, seed):
    tree, names, cells, coils = geometry
    rand = Random(seed).random
    terminal, first, via = Counter(), Counter(), Counter()
    hot = {q["fins"][j][0] for j in active}
    housings = {f"Housing {az}" for az in PAIR}
    feeds = {f"{kind} {az} 3" for az in PAIR for kind in ("Fluid", "Source")}
    for _ in range(count):
        if source == "fore":
            p, n = housing(rand)
        elif source == "feed":
            p, n = feed(rand)
        else:
            p, n = fin(q, active, rand)
        for depth in range(LIMIT):
            d = diffuse(n, rand)
            p, normal, face, _ = tree.ray_cast(p + OFFSET * n, d, 10000.0)
            name = names[face] if face is not None else "sky"
            target = None
            if name == "sky":
                target = "sky"
            elif name in hot:
                target = "hot"
            elif source == "fore" and name in housings:
                target = "housing"
            elif source == "feed" and name in feeds and 21 <= p.x <= 36:
                target = "feed"
            elif name in coils:
                target = "winding"
            elif name.startswith("Warm"):
                target = "panel"
            elif name == q["keepout"][0] or name.startswith(
                ("Rail tie", "H1 rail", "Feedthrough")
            ):
                target = "shell"
            if depth == 0:
                initial = target or ("cell" if name in cells else "other")
                first[initial] += 1
            if target:
                terminal[target] += 1
                if target in ("panel", "shell", "winding"):
                    via[f"{target}_{initial if depth else 'direct'}"] += 1
                break
            if mixed and name in cells:
                p, n = redistribute(cells[name], rand)
            else:
                n = normal if d.dot(normal) < 0 else -normal
        else:
            terminal["unresolved"] += 1
    return dict(n=count, first=first, terminal=terminal, via=via)


def probe(count):
    report, q, parts = build(19.5)
    sky = report["sky"]["sky"]
    # Reproduce the weakest damaged bank in the mission model.
    banks = [list(range(i, 8, 2)) for i in range(2)]
    survivors = [sorted(bank, key=sky.__getitem__)[:-1] for bank in banks]
    damaged = min(survivors, key=lambda bank: sum(sky[i] for i in bank))
    result = dict(
        feed_area_m2=len(PAIR) * 2 * 15 * 2 * pi * 0.10,
        housing_area_m2=AREA,
        active_pair=PAIR,
        three_fins_zero_based=damaged,
        max_bounces=LIMIT,
        cases={},
    )
    for wrap in (False, True):
        geometry = scene(q, parts, wrap)
        for source, active in (
            ("aft", list(range(8))),
            ("fore", list(range(8))),
            ("damaged", damaged),
            ("feed", list(range(8))),
        ):
            for mixed in (False, True):
                if (mixed and (wrap or source in ("fore", "feed"))) or (
                    wrap and source == "feed"
                ):
                    continue
                key = "_".join(
                    ("wrap" if wrap else "base", source, "mixed" if mixed else "local")
                )
                row = trace(
                    geometry,
                    q,
                    source,
                    active,
                    mixed,
                    count if source in ("aft", "damaged") else count // 5,
                    20261222 + len(result["cases"]),
                )
                print(key, row, flush=True)
                result["cases"][key] = row
    return result


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    result = probe(int(args[0]))
    Path(args[1]).write_text(json.dumps(result, indent=2) + "\n")
