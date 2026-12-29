"""Export smoothed MPFB head, hair, hands and garments for the 15-link motion rig."""

from pathlib import Path
import json
import sys
import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "performance"))
from mara import Mara

bpy.ops.wm.read_factory_settings(use_empty=True)
m = Mara(Matrix.Identity(4))
graph = bpy.context.evaluated_depsgraph_get()
data = dict(joints={n: list(v) for n, v in m.joints.items()}, parts={})
for ob in m.col.objects:
    key = ob.name.split(".")[0]
    if key in ["Comb", "Brow", "Coil"]:
        data.setdefault(key, []).extend(
            [[list(p.co[:3]) for p in path.points] for path in ob.data.splines]
        )
        continue
    if key not in ("body", "helper-tights", "Pulled back", "Bun"):
        continue
    if key == "helper-tights":
        ob.modifiers["Smooth"].levels = 1
        ob.modifiers["Jacket thickness"].show_viewport = False
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(graph)
    mesh = ev.data
    mesh.calc_loop_triangles()
    tint = mesh.color_attributes.get("Tint")
    part = dict(xyz=[], tris=[], weights=[], color=[])
    for v in mesh.vertices:
        p = ev.matrix_world @ v.co
        part["xyz"].extend(round(x, 6) for x in p)
        if tint:
            part["color"].extend(round(x, 4) for x in tint.data[v.index].color[:3])
        if ob.vertex_groups:
            part["weights"].append(
                {
                    ob.vertex_groups[g.group].name: round(g.weight, 5)
                    for g in v.groups
                    if g.weight > 0.0001
                }
            )
    for f in mesh.loop_triangles:
        # Keep the upper neck and hands. Cuffs and boots cover both ends of the suit.
        x, y, z = f.center
        if key == "body" and z < 0.52 and abs(x) < 0.366:
            continue
        if key == "helper-tights" and (z > 0.558 or z < -0.749):
            continue
        part["tris"].extend(reversed(f.vertices[:]))
    data["parts"][key] = part
    print(
        key, len(part["xyz"]) // 3, len(part["tris"]) // 3, min(part["xyz"][2::3]), max(part["xyz"][2::3])
    )
out = HERE.parents[1] / "renders/voyage5"
out.mkdir(parents=True, exist_ok=True)
(out / "crew.json").write_text(json.dumps(data, separators=(",", ":")))
