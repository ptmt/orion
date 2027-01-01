"""Check actual Blender geometry in gravity.blend, including subframe impacts."""

from itertools import combinations
from math import floor
from pathlib import Path
import sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drop import PROPS, PAD, FPS, START, LENGTH, G, travel

scene = bpy.context.scene
assert scene.render.fps == FPS and scene.frame_end == LENGTH
assert abs(travel(2) - 7 * G / 6) < 1e-10
assert not any(travel(-i / FPS) for i in range(START + 1))


def vertices(o):
    mesh = o.to_mesh()
    points = np.array([(*v.co, 1) for v in mesh.vertices])
    o.to_mesh_clear()
    return points


def bounds(parts):
    xyz = np.concatenate([pts @ np.array(o.matrix_world).T for o, pts in parts])[:, :3]
    return xyz.min(axis=0), xyz.max(axis=0)


pad = scene.objects["Writing pad.001"]
pad_lo, pad_hi = bounds([(pad, vertices(pad))])
assert abs(pad_hi[2] - PAD) < 1e-5
conflicts = ["Notebook.001", "Wired dock.001", "Personal computer.001", "Seal.004"]
fixed = {n: bounds([(scene.objects[n], vertices(scene.objects[n]))]) for n in conflicts}
groups = {}
times = {float(f) for f in range(1, LENGTH + 1)}
contacts = {}
for part in PROPS:
    root = scene.objects[part.name + " | D1"]
    groups[part.name] = [(o, vertices(o)) for o in root.children]
    contacts[part.name] = [START + 1 + t * FPS for t, _ in part.hits()]
    times.update(contacts[part.name])
    print(part.name, "contact frames", contacts[part.name])

min_gap = 1
tolerance = 0.0001  # Faceted, bevelled grips and tape rim.
for f in sorted(times):
    scene.frame_set(floor(f), subframe=f - floor(f))
    boxes = {k: bounds(parts) for k, parts in groups.items()}
    for name, (lo, hi) in boxes.items():
        gap = lo[2] - pad_hi[2]
        assert gap >= -tolerance, (name, f, gap)
        if f in contacts[name] or f >= contacts[name][-1]:
            assert abs(gap) <= tolerance, (name, f, gap)
            assert all(lo[:2] >= pad_lo[:2]) and all(hi[:2] <= pad_hi[:2]), (name, f, lo, hi)
        for corner in [lo, hi, [hi[0], hi[1], lo[2]], [lo[0], hi[1], hi[2]]]:
            u, v, d = world_to_camera_view(scene, scene.camera, Vector(corner))
            assert 0 < u < 1 and 0 < v < 1 and d > 0, (f, name, u, v)
    for (a, (lo, hi)), (b, (l, h)) in combinations({**boxes, **fixed}.items(), 2):
        if a in fixed and b in fixed:
            continue
        gap = max(max(l - hi), max(lo - h))
        assert gap > 0, (a, b, f, gap)
        min_gap = min(gap, min_gap)
    active = [
        o.data.body
        for o in scene.objects
        if o.type == "FONT" and o.data.body.endswith(" g") and o.scale.x > 0.5 and not o.hide_render
    ]
    assert len(active) == 1, (f, active)
    if f <= START + 1:
        assert active == ["0.00 g"]
    if f >= START + 1 + FPS:
        assert active == ["0.10 g"]

print(f"Verified {len(times)} samples, {min_gap*1000:.2f} mm minimum AABB separation")
