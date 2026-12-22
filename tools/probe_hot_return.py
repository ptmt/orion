"""Blender 5.2 clearance screen for paired brake coolant lines."""

import json, sys
from pathlib import Path
from math import hypot

sys.path.insert(0, str(Path(__file__).parent))
from probe_mission import build, layout, OUT, X, basis, tube
from probe_magnetic_shield import windings, LAYOUTS
from probe_fore_drive import AZIMUTHS, nozzle

R = 0.14
GUARD = 0.02


def route(az, side):
    u, v = basis(az)
    bank = AZIMUTHS.index(az) % 2
    station = (108.4, 109.3)[bank]
    a, b = basis(az + 30)
    return [
        6.10 * X + 8.96 * u + 0.17 * side * v,
        6.10 * X + 8.46 * u + 0.41 * side * v,
        6.10 * X + 6.6 * u + 0.41 * side * v,
        6.4 * X + 0.46 * u + 0.17 * side * v,
        103 * X + 0.46 * u + 0.17 * side * v,
        station * X + 0.46 * a + 0.17 * side * b,
        station * X + 2.4 * a + 0.17 * side * b,
    ]


def probe():
    _, q, parts = build(19.5)
    objects = [
        q["nose"],
        *q["guarded"],
        *q["fins"],
        *parts,
        *(p for zone in LAYOUTS["wrap"] for p in windings(zone)),
        *(nozzle(9.75, 6, 20, az)[1] for az in AZIMUTHS),
    ]
    # Core and habitat keepout are filled envelopes. Substitute explicit bore check.
    tree = layout.tree(objects)
    names = [name for name, _, faces in objects for _ in faces]
    clashes = set()
    lines = []
    contacts = {}
    for az in AZIMUTHS:
        for side in (-1, 1):
            tag = f"{az}/{side}"
            path = route(az, side)
            length = 0
            segments = []
            allowed = {f"Housing {az}", f"Hot header {AZIMUTHS.index(az)%2}"}
            touch = set()
            for i, (p, end) in enumerate(zip(path, path[1:])):
                axis = (end - p).normalized()
                length += (end - p).length
                seg = tube(tag, p - GUARD * axis, end + GUARD * axis, R + GUARD)
                segments.append(seg)
            mesh = layout.tree(segments)
            for _, idx in mesh.overlap(tree):
                touch.add(names[idx])
            actual = layout.tree(
                [tube(tag, p, end, R) for p, end in zip(path, path[1:])]
            )
            connected = {names[idx] for _, idx in actual.overlap(tree)}
            for prev in lines:
                if mesh.overlap(prev):
                    clashes.add((tag, "other pipe"))
            lines.append(mesh)
            for name in touch - allowed:
                clashes.add((tag, name))
            contacts[tag] = dict(
                length_m=length,
                missing=sorted(allowed - connected),
                points=[list(p) for p in path],
            )
    print("clashes", sorted(clashes), flush=True)
    print(
        "missing",
        [(k, v["missing"]) for k, v in contacts.items() if v["missing"]],
        flush=True,
    )
    # All lines are straight through the narrow part of the stepped tube.
    bore_clearance = (
        0.75
        - 0.01
        - max(hypot(*v["points"][3][1:]) for v in contacts.values())
        - R
        - GUARD
    )
    if clashes or any(v["missing"] for v in contacts.values()) or bore_clearance <= 0:
        raise ValueError("unconnected or obstructed route")
    return dict(
        bore_clearance_m=bore_clearance,
        lines=contacts,
        clashes=sorted(clashes),
        jacket_radius_m=R,
        guard_m=GUARD,
    )


if __name__ == "__main__":
    data = probe()
    (OUT / "hot-return-fit.json").write_text(json.dumps(data, indent=2) + "\n")
