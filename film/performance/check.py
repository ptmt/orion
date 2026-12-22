"""Check the evaluated (subdivided and posed) meshes in one baked Blender file."""

import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix

sc = bpy.context.scene
jump = sc.timeline_markers.get("Shaft") is not None
tracking = jump and sc.timeline_markers.get("D6") is None
assert sc.render.fps == 24 and sc.frame_start == 1
assert sc.frame_end == (144 if jump else 216)
actor = next(o for o in sc.objects if o.type == "ARMATURE" and o.name.startswith("Mara"))
assert len(actor.pose.bones) >= 60
origin = (38.3, 2.2, 0) if jump else (29.3, 0, 0)
deck = (
    Matrix.Translation(origin) @ Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()
).inverted()
group = actor.users_collection[0]
deps = bpy.context.evaluated_depsgraph_get()


def points(name):
    obj = group.objects[name].evaluated_get(deps)
    mesh = obj.data
    xyz = np.empty(3 * len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get("co", xyz)
    m = np.asarray(deck @ obj.matrix_world)
    return xyz.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


metrics = []
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    body = points("body")
    if tracking:
        # Each slab extends 200 mm below the landing. Allow 50 mm around the camera.
        cx, cy, cz = (deck @ sc.camera.matrix_world).translation
        if (cz + 0.25) % 3 <= 0.30:
            assert abs(cx) < 0.57 and abs(cy) < 0.70, (f, cx, cy, cz)
    if jump:
        xyz = np.concatenate([body, points("helper-tights")])
        x, y, z = xyz.T
        # The 25 mm uprights run along local Z, the 23 mm rungs along X.
        # Treat both uprights as continuous even in the inter-deck gaps.
        clearance = np.hypot(abs(x) - 0.29, y + 0.68) - 0.025
        level = z % 3
        nearest = 0.14 + 0.28 * np.clip(np.rint((level - 0.14) / 0.28), 0, 9)
        rung = np.hypot(y + 0.68, level - nearest) - 0.023
        metrics.append(
            [
                z.min(),
                clearance.min(),
                rung.min(),
                0.62 - abs(x).max(),
                (deck @ actor.matrix_world).translation.z,
            ]
        )
    else:
        hands = body[body[:, 2] < 1.05]
        x, y, z = hands.T
        # Bound the grip ridges, steel rings and flared lid.
        height = z - 0.831
        radius = np.where(height >= 0.130, 0.049, 0.0466)
        radial = np.hypot(x - 0.97, y - 2.77) - radius
        on_tray = (abs(x - 0.75) < 0.30) & (abs(y - 2.77) < 0.185)
        metrics.append([z.min() - 0.8065, radial.min(), (z[on_tray] - 0.8305).min(initial=1)])

mm = np.array(metrics) * 1000
assert np.isfinite(mm).all()
if jump:
    stats = dict(
        stance_max_error=abs(mm[:22, 0]).max(),
        rail=mm[:, 1].min(),
        rung=mm[:, 2].min(),
        side=mm[:, 3].min(),
        rise=mm[-1, 4] - mm[21, 4],
    )
    assert stats["stance_max_error"] < 4 and abs(stats["rise"] - 9000) < 0.1
    assert -1 < stats["rail"] < 2 and stats["rung"] > 0 and stats["side"] > 0
else:
    stats = dict(table=mm[:, 0].min(), cup=mm[:, 1].min(), tray=mm[:, 2].min())
    assert -1 < stats["cup"] < 2 and min(stats["tray"], stats["table"]) >= 0
print(
    "CHECK",
    sc.frame_end,
    "frames",
    json.dumps({k: round(float(v), 3) for k, v in stats.items()}),
    "mm",
)
sc.frame_set(1)
if "--publish" in sys.argv:
    shot = "tracking" if tracking else ("jump" if jump else "galley")
    sc.render.filepath = "//../../renders/performance/" + shot + "/frames/"
    sc.cycles.device = "CPU"
    bpy.context.preferences.filepaths.save_version = 0
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.region_3d.view_perspective = "CAMERA"
            view.overlay.show_overlays = False
            view.shading.color_type = "MATERIAL"
    dest = Path(__file__).resolve().parents[2] / "models/performance"
    dest.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dest / f"Mara-{shot}.blend"), compress=True, relative_remap=False
    )
