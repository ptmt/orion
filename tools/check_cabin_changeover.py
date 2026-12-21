"""Measure the saved D2 demonstration with Blender. Coordinates are cabin-local."""

from pathlib import Path
import json
from math import hypot, pi

import bpy
from mathutils import Vector

sc = bpy.context.scene
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidence/deck-briefs/d2-changeover.json"
height = json.loads((ROOT / "mission_design.json").read_text())["interior"][
    "clear_height_m"
]
bed, desk, head, spindle = [
    sc.objects[name]
    for name in ("Restrained bunk", "Desk", "Lift carriage", "Telescoping spindle")
]


def corners(obj):
    return [obj.matrix_world @ Vector(v) for v in obj.bound_box]


def bounds(points):
    return [(min(axis), max(axis)) for axis in zip(*points)]


def overlap(a, b):
    return all(lo < v - 1e-5 and hi > u + 1e-5 for (lo, hi), (u, v) in zip(a, b))


def parts(module):
    return [p for child in module.children for p in corners(child)]


fixed = {
    o.name: bounds(corners(o)) for o in sc.objects if o.type == "MESH" and not o.parent
}
fixed["Exit"] = [(1.72, 2.62), (0, 1.45), (0, height)]
fixed["Screen plane"] = [(0, 3.39), (-0.05, 0), (0, height)]
rows = []
for module, other, start in [(bed, desk, 14), (desk, bed, 136)]:
    sc.frame_set(start)
    initial = bounds(parts(module))
    blockers = {**fixed, other.name: bounds(parts(other))}
    y = module.location.y
    radius = max(hypot(p.y - y, p.z - module.location.z) for p in parts(module))
    turn = [
        initial[0],
        (y - radius, y + radius),
        (height / 2 - radius, height / 2 + radius),
    ]
    regions = {"turn": turn}
    for label, a, b in [("lift", 0, 22), ("lower", 58, 80)]:
        sc.frame_set(start + a)
        points = parts(module)
        sc.frame_set(start + b)
        regions[label] = bounds(points + parts(module))
    hits = {
        label: sorted(n for n, box in blockers.items() if overlap(region, box))
        for label, region in regions.items()
    }
    offsets = []
    for frame in range(start, start + 81):
        sc.frame_set(frame)
        tip = spindle.matrix_world @ Vector((0.02, 0, 0))
        offsets.append((tip - module.location).length)
        if 22 <= frame - start <= 58:
            assert abs(module.location.z - height / 2) < 1e-5
        else:
            assert (
                abs(module.rotation_euler.x - (pi if frame - start > 58 else 0)) < 1e-5
            )
    final = bounds(parts(module))
    rows.append(
        dict(
            module=module.name,
            radius_m=radius,
            front_margin_m=y - radius,
            initial_m=initial,
            final_m=final,
            max_tip_error_m=max(offsets),
            hits=hits,
        )
    )

# The spindle makes intentional face contact. Check the robot against stationary
# fittings and the carried parts, including its return trip.
collisions = set()
robot = [*head.children, *sc.objects["Shuttle"].children]
for frame in range(1, sc.frame_end + 1):
    sc.frame_set(frame)
    blockers = {**fixed, bed.name: bounds(parts(bed)), desk.name: bounds(parts(desk))}
    for o in robot:
        box = bounds(corners(o))
        collisions.update((o.name, n) for n, b in blockers.items() if overlap(box, b))
report = dict(modules=rows, frames=sc.frame_end, robot_hits=sorted(collisions))
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(report)
