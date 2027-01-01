"""Measure the saved cameras, alignment, signal and point of focus."""

from pathlib import Path
import math
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parents[2] / "renders/voyage17"
# Each range excludes the end. The inherited time lapse and blink have their
# own cameras in the same file and retain their original edit.
ranges = {
    "tank": [(1, 50), (50, 73), (73, 145)],
    "flight": [(1, 88), (88, 137), (137, 203)],
    "boom": [(1, 44), (44, 102), (102, 169), (169, 192), (192, 265)],
    "grip": [(111, 136)],
    "contact": [(1, 22), (22, 56), (56, 83), (83, 109), (109, 147)],
    "bedside": [(1, 40), (109, 166)],
}


def inspect(name):
    bpy.ops.wm.open_mainfile(
        filepath=str(OUT / (name + ".blend")), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    assert (s.render.fps, s.render.fps_base) == (24, 1)
    assert all(o.data.body.isascii() for o in s.objects if o.type == "FONT" and not o.hide_render)
    cameras = set()
    for first, end in ranges[name]:
        s.frame_set(first)
        camera = s.camera
        assert camera not in cameras and camera.animation_data is None
        cameras.add(camera)
        matrix = camera.matrix_world.copy()
        lens = camera.data.lens
        for f in range(first, end):
            s.frame_set(f)
            assert (
                camera == s.camera and matrix == camera.matrix_world and lens == camera.data.lens
            ), f
        print(name, first, end - 1, camera.name, lens, "mm", flush=True)
    if name == "tank":
        q = Matrix.Rotation(math.radians(-165), 3, "X")
        sensor = (
            bpy.data.materials["Seat sensor"]
            .node_tree.nodes["Principled BSDF"]
            .inputs["Emission Color"]
        )
        for f in range(1, 145):
            s.frame_set(f)
            d = 0.026 * max(0, 4.8 - (f - 1) / 24) ** 2
            p = q @ s.objects["Tank path"].location
            assert (p - Vector((0.05 * d, d, 0))).length < 2e-5
            for key in ["Tug", "Tug.001"]:
                assert ((q @ s.objects[key].location) - p - Vector((0, 6.57, 0))).length < 2e-5
            assert (sensor.default_value[1] > sensor.default_value[0]) == (f >= 120)
            if f >= 73:
                c = q @ s.camera.location - p - Vector((0, 6.57, 0))
                assert math.hypot(c.y, c.z) > 1.65 and c.x < 64.45
    if name == "flight":
        moon = next(o for o in s.objects if o.name.startswith("Moon"))
        nose = s.objects["Forward geometric screen"]
        spine = s.objects["Axial structure envelope"]
        for f in range(1, 203):
            s.frame_set(f)
            cam = s.camera.matrix_world.translation
            shift = 14 * (101.5 - f) / 24
            assert abs(nose.matrix_world.translation.x - shift) < 1e-4
            assert abs(spine.matrix_world.translation.x - shift) < 1e-4
            ground = (moon.location - 0.99 * cam) * 100 - nose.matrix_world.translation
            assert (ground - Vector((27320 * (1 + (f - 1) / 24), 0, 0))).length < 0.2
            assert math.hypot(cam.y, cam.z) > 40
    if name == "grip":
        post = s.objects["D4Marigold"]
        tree = BVHTree.FromObject(post, bpy.context.evaluated_depsgraph_get())
        gap = tree.find_nearest(post.matrix_world.inverted() @ s.camera.matrix_world.translation)[
            -1
        ]
        print("Rail clearance", gap, "m")
        assert gap > 0.045
    if name == "contact":
        for f in range(1, 147):
            s.frame_set(f)
            assert s.objects["SENT"].hide_render == (f < 44)
            assert s.camera.location.z > 0.26
    if name == "bedside":
        end = s.objects["Sealed delivery line"].data.splines[0].points[-1].co.xyz
        offset = s.camera.matrix_world.inverted() @ end
        assert abs(s.camera.data.dof.focus_distance + offset.z) < 0.001


selected = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ranges
for key in selected:
    inspect(key)
print("Verified", sum(len(ranges[k]) for k in selected), "fixed setups")
