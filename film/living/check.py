"""Sightline and translation witnesses for the saved departure study."""

import json
from pathlib import Path
import bpy
from mathutils import Vector

s = bpy.context.scene
out = Path(bpy.data.filepath).parent
assert out.name == "living"
report = {}
labels = sorted(
    {o.data.body for o in s.objects if o.type == "FONT" and not o.hide_render}
)
report["labels"] = labels
assert all(t.replace("•", "").isascii() for t in labels)
panels = [s.objects[d + " | Earth"] for d in ("D1", "D6")]
assert panels[0].active_material == panels[1].active_material
report["horizon_hits"] = {}
for frame in (56, 217, 336):
    s.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    hits = {}
    for i, name in enumerate(("Li Yan", "Ilya", "Mara", "Crew 04"), 1):
        rig = s.objects[name].evaluated_get(dg)
        eye = rig.matrix_world @ (
            (rig.pose.bones["eye.L"].head + rig.pose.bones["eye.R"].head) * 0.5
        )
        x = s.objects[f"Station {i:02}"].location.x
        hits[name] = 0
        for j in range(-5, 6):
            point = (
                (0.82 + 0.086 * j, -2.25, -13.264)
                if i == 3
                else (x + 0.151 * j, -4.075, 1.893)
            )
            ray = (Vector(point) - eye).normalized()
            assert (
                s.ray_cast(dg, eye + 0.08 * ray, ray, distance=4)[4]
                == panels[int(i == 3)]
            ), (frame, name, j)
            hits[name] += 1
    report["horizon_hits"][frame] = hits

# World-aligned bounds as in tools/check_h2_access.py. Check only the open route.
boxes = {}
for o in s.objects:
    if (
        o.hide_render
        or o.type not in ("MESH", "CURVE", "FONT")
        or o.name.startswith(("Gate proxy", "Closed plug", "Plug ", "LATCHED"))
    ):
        continue
    e = o.evaluated_get(dg)
    if o.type == "CURVE":
        mesh = e.to_mesh()
        axes = zip(*(e.matrix_world @ v.co for v in mesh.vertices))
        e.to_mesh_clear()
    else:
        axes = zip(*(e.matrix_world @ Vector(v) for v in e.bound_box))
    boxes[o.name] = [(min(a), max(a)) for a in axes]


def sweep(x, y, z, w, d, h):
    return [
        name
        for name, box in boxes.items()
        if all(
            lo < c + span / 2 and hi > c - span / 2
            for (lo, hi), c, span in zip(box, (x, y, z), (w, d, h))
        )
    ]


paths = {}
for sx in (-1, 1):
    paths[f"trunk {sx}"] = sweep(2.2 * sx, 0, -6.1, 0.8, 1, 16.77)
    paths[f"D4 {sx}"] = sweep(2.2 * sx, -0.975, -7.6, 0.8, 2.95, 1.77)
    paths[f"D2 {sx} direct"] = sweep(2.4 * sx, -1.05, -1.6, 0.6, 2.55, 1.77)
    paths[f"D2 {sx} outside post"] = sweep(3.21 * sx, 0.54, -1.6, 0.60, 1.53, 1.77)
    paths[f"D2 {sx} behind ladder"] = sweep(2.805 * sx, 1.08, -1.6, 1.41, 0.45, 1.77)
    paths[f"D2 {sx} inset entry"] = sweep(2.4 * sx, 1.59, -1.6, 0.60, 1.47, 1.77)
    paths[f"D3 {sx}"] = sweep(2.2 * sx, -1.05, -4.6, 0.60, 2.55, 1.77)
print("Open path overlaps", paths)
assert not any(paths.values())
report["open_path_overlaps"] = paths

# Close the four leaves, then test direct views from the landing to each pillow.
leaves = [o for o in s.objects if "closed_x" in o]
assert len(leaves) == 4
for leaf in leaves:
    leaf.location.x = leaf["closed_x"]
bpy.context.view_layer.update()
for leaf in leaves:
    sx = 1 if leaf.location.x > 0 else -1
    sy = 1 if leaf.location.y > 0 else -1
    for height in (0.98, 1.56, 1.9):
        eye = Vector((sx * 2.4, sy * 0.93, height - 3))
        ray = Vector((sx * 2.59, sy * 3.55, -1.89)) - eye
        hit = s.ray_cast(dg, eye, ray.normalized(), distance=ray.length)[4]
        assert hit == leaf, (leaf, hit)
report["privacy_rays_blocked"] = len(leaves) * 3
print(report)
(out / "checks.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n"
)
