"""Measure D1 and D6 sightlines and register the AR cue to the test cartridge."""

import json
from math import hypot, dist
from pathlib import Path
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from timing import STARTS, FRAMES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage22"
s = bpy.context.scene
assert s.frame_end == FRAMES
shots = sorted(s.timeline_markers, key=lambda marker: marker.frame)
assert [m.frame for m in shots] == list(STARTS.values())
for marker in shots:
    camera = marker.camera
    assert not camera.animation_data and not camera.data.animation_data
    x, y, z = camera.location
    assert hypot(x, y) < 5.5 and (0 < z < 2.8 or -15 < z < -12.2)
    print(camera.name, marker.frame, camera.data.lens, "mm")
labels = sorted({o.data.body for o in s.objects if o.type == "FONT" and not o.hide_render})
print("Visible lettering", labels)
assert all(label.replace("•", "").isascii() for label in labels)
panels = [s.objects[n + " | Earth"] for n in ("D1", "D6")]
assert panels[0].active_material == panels[1].active_material
tree = panels[0].active_material.node_tree
maps = [n.image for n in tree.nodes if n.type == "TEX_IMAGE"]
assert len(maps) == 2 and all(im.packed_file for im in maps)


# The central meridian of both screens must sample the same source pixels.
def column(mesh):
    return [
        tuple(mesh.uv_layers.active.data[l.index].uv)
        for l in mesh.loops
        if l.vertex_index // 97 == 128
    ]


assert column(panels[0].data) and column(panels[0].data) == column(panels[1].data)
seats = [s.objects[f"Station {i:02}"] for i in range(1, 5)]
actors = [s.objects[n] for n in ("Li Yan", "Ilya", "Mara", "Crew 04")]
assert sorted(round(seat.location.x, 2) for seat in seats if seat.location.z == 0) == [-1.9, 0, 1.9]
assert seats[2].location.z == -15
assert all(abs(seat.rotation_euler.z) < 1e-6 for seat in seats)
for frame in (56, STARTS["lens22"], FRAMES):
    s.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    for i, actor in enumerate(actors):
        rig = actor.evaluated_get(dg)
        eye = rig.matrix_world @ (
            (rig.pose.bones["eye.L"].head + rig.pose.bones["eye.R"].head) * 0.5
        )
        is_d6 = i == 2
        panel = panels[int(is_d6)]
        # Sample a horizontal strip near the horizon above each work surface.
        hits = 0
        for j in range(-5, 6):
            target = Vector(
                (0.82 + 0.086 * j, -2.25, -15 + 1.736)
                if is_d6
                else (seats[i].location.x + 0.151 * j, -4.075, 1.893)
            )
            direction = (target - eye).normalized()
            result = s.ray_cast(dg, eye + 0.08 * direction, direction, distance=4)
            hits += int(result[4] == panel)
        print(frame, actor.name, "screen hits", hits, "of 11")
        assert hits >= 9
        if is_d6 and frame == STARTS["lens22"]:
            print("POV offset from eye centre, m", dist(eye, s.camera.location))
            assert dist(eye, s.camera.location) < 0.06
            # A fixed camera and a fixed article have a single screen-space registration.
            corner = Vector((0.502, -1.785, -15 + 1.24))
            uv = world_to_camera_view(s, s.camera, corner)
            assert 0 < uv.x < 1 and 0 < uv.y < 1 and uv.z > 0
            anchor = [round(1440 * uv.x), round(600 * (1 - uv.y))]
            print("AR anchor", anchor)
(OUT / "anchor.json").write_text(json.dumps(anchor) + "\n")
