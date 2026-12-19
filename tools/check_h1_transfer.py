"""Straight translation tests on the evaluated H1 set. Coordinates in ship metres."""

from itertools import product
from pathlib import Path
import json
import sys
import bpy
from math import pi
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene


def evaluated_meshes():
    deps = bpy.context.evaluated_depsgraph_get()
    meshes = []
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        ob = obj.evaluated_get(deps)
        verts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        meshes.append(
            (
                obj.name,
                verts,
                BVHTree.FromPolygons(verts, [p.vertices[:] for p in ob.data.polygons]),
            )
        )

    return meshes


meshes = evaluated_meshes()


def sweep(start, end, width=0.8, depth=1.0, height=1.77):
    # For pure single-axis translation, the swept volume is exactly a box.
    assert sum(a != b for a, b in zip(start, end)) <= 1
    half = Vector((height, width, depth)) * 0.5
    lo = Vector(map(min, start, end)) - half
    hi = Vector(map(max, start, end)) + half
    corners = list(product(*zip(lo, hi)))
    box = BVHTree.FromPolygons(
        corners,
        [
            (0, 1, 3, 2),
            (4, 6, 7, 5),
            (0, 4, 5, 1),
            (2, 3, 7, 6),
            (0, 2, 6, 4),
            (1, 5, 7, 3),
        ],
    )
    hits = set()
    for name, verts, mesh in meshes:
        if box.overlap(mesh) or any(
            all(lo[i] < v[i] < hi[i] for i in range(3)) for v in verts
        ):
            hits.add(name.split(".")[0])
    return sorted(hits)


top = (28.35, 2.2, 0)
bottom = (31.35, 2.2, 0)
cases = {
    "lower_from_above": sweep(top, bottom),
    "second_trunk_control": sweep((28.35, -2.2, 0), (31.35, -2.2, 0)),
    "inboard_staging": sweep((28.35, 1.18, 0), top),
    "inboard_rotated": sweep((28.35, 1.18, 0), top, 1.0, 0.8),
    "side_entry": sweep((28.35, 2.2, 1.65), top),
    "exit_to_medical": sweep(bottom, (31.35, 2.2, 2.0)),
}
# Alternative short-side loading gate, opened before staging cargo.
# Keep the original inboard bars in place. Only the end pose is evaluated.
hinge = Vector((0, 2.82, 0.75))
turn = (
    Matrix.Translation(hinge)
    @ Matrix.Rotation(-pi / 2, 4, "X")
    @ Matrix.Translation(-hinge)
)
bars = [
    o
    for o in scene.objects
    if o.name.startswith("Fixed fall guard")
    and abs(o.location.z - 0.75) < 0.001
    and abs(o.location.y - 2.2) < 0.001
]
assert len(bars) == 3
for bar in bars:
    bar.matrix_world = turn @ bar.matrix_world
    bar.name = "Trial open side guard"
bpy.context.view_layer.update()
meshes = evaluated_meshes()
cases["open_trial"] = [
    sweep((28.35, 2.2, 1.65), top),
    sweep(top, bottom),
    sweep(bottom, (31.35, 2.2, 2.0)),
]
assert cases["open_trial"] == [[], [], []], cases
print(cases)
assert not cases["lower_from_above"]
assert "Closed swing guard" in cases["inboard_staging"]
assert "Fixed fall guard" in cases["side_entry"]
assert any("transverse slab" in n for n in cases["second_trunk_control"])
Path(sys.argv[sys.argv.index("--") + 1]).write_text(json.dumps(cases, indent=2) + "\n")
if "--save-trial" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--save-trial") + 1]).resolve()
    assert not out.exists() or not out.samefile(bpy.data.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, copy=True)
