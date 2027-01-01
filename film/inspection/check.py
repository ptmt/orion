"""Reopen the delivered set and inspect its optics, mounting and replay timing."""

import bpy
import json
from pathlib import Path
from math import hypot, radians, tan, cos, pi
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

out = Path(__file__).resolve().parents[2] / "renders/voyage19"
bpy.ops.wm.open_mainfile(
    filepath=str(out / "inspection.blend"), load_ui=False, use_scripts=False
)
s = bpy.context.scene
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 96, 24)
s.frame_set(1)
camera = s.camera
fixed = camera.matrix_world.copy(), camera.data.lens, s.view_settings.exposure
lights = [o for o in s.objects if o.type == "LIGHT"]
spots = [o for o in lights if o.data.type == "SPOT"]
assert len(spots) == 10 and len(lights) == 11
sun = next(o for o in lights if o.data.type == "SUN")
assert s.world.node_tree.nodes["Background"].inputs[1].default_value == 0
power = sun.data.energy
rock = s.objects["M-17"]
path = json.loads((out / "track.json").read_text())
assert len(path) == 96
stored = s.objects["L01 | Lift"].matrix_world.copy()
for i, (px, py) in enumerate(path):
    s.frame_set(i + 1)
    assert (camera.matrix_world, camera.data.lens, s.view_settings.exposure) == fixed
    assert s.objects["L01 | Lift"].matrix_world == stored
    assert sun.data.energy == power
    x, y, z = world_to_camera_view(s, camera, rock.matrix_world.translation)
    assert abs(px - 1440 * x) < 0.01 and abs(py - 600 * (1 - y)) < 0.01 and z > 0
    for lamp in spots:
        first = 12 if lamp.name.startswith("Bow") else 21
        assert (lamp.data.energy > 0) == (i >= first)
graph = bpy.context.evaluated_depsgraph_get()
minimum = 10
for lamp in spots:
    direction = lamp.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    to_camera = (camera.location - lamp.location).normalized()
    assert direction.dot(to_camera) < cos(lamp.data.spot_size / 2)
    for label in ("bracket", "hood", "bezel", "aperture"):
        piece = s.objects[lamp.name + " | " + label]
        for vertex in piece.data.vertices:
            x, y, z = piece.matrix_world @ vertex.co
            assert x > 0
            minimum = min(
                minimum, 9.75 * cos(pi / 96) - hypot(y, z) - x * tan(radians(1))
            )
    hit, point, _, _, target, _ = s.ray_cast(
        graph, lamp.location, direction, distance=18
    )
    print(
        lamp.name,
        "central ray",
        target.name if hit else "open",
        round((point - lamp.location).length, 2),
    )
    assert hit and (point - lamp.location).length > 0.25
print("Minimum radial margin, m", minimum)
assert minimum > 0
print("96 frames verified")

# Check the actual contact of each bracket and reject other surface intersections.
from mathutils.bvhtree import BVHTree


def tree(o):
    return BVHTree.FromPolygons(
        [o.matrix_world @ v.co for v in o.data.vertices],
        [tuple(f.vertices) for f in o.data.polygons],
    )


parts = {
    lamp.name + " | " + label
    for lamp in spots
    for label in ("bracket", "hood", "bezel", "aperture")
}
surfaces = {name: tree(s.objects[name]) for name in parts}
contacts = set()
for item in s.objects:
    if item.type != "MESH" or item.name in parts or item.name in ("M-17", "Sky"):
        continue
    mesh = tree(item)
    for name, obj in surfaces.items():
        if mesh.overlap(obj):
            contacts.add((name, item.name))
expected = {
    (
        lamp.name + " | bracket",
        (
            "Forward geometric screen"
            if lamp.name.startswith("Bow")
            else "Rail tie " + lamp.name.split()[1]
        ),
    )
    for lamp in spots
}
assert contacts == expected, contacts ^ expected
print("Ten intended bracket contacts verified")
