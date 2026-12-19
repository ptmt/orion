"""Conservative swept-box access checks on the saved H2 assembly."""
import bpy
import json
from pathlib import Path
import sys

deps = bpy.context.evaluated_depsgraph_get()
boxes = []
for obj in bpy.context.scene.objects:
    if obj.type not in ("MESH", "CURVE", "FONT"):
        continue
    mesh = obj.evaluated_get(deps)
    verts = [mesh.matrix_world @ v.co for v in mesh.to_mesh().vertices]
    mesh.to_mesh_clear()
    boxes.append((obj.name, [(min(axis),max(axis)) for axis in zip(*verts)]))


def sweep(a, b, size):
    bounds = [(min(x,y)-w/2, max(x,y)+w/2) for x,y,w in zip(a,b,size)]
    return sorted(name for name,box in boxes
                  if all(x < hi and lo < y for (x,y),(lo,hi) in zip(bounds,box)))


# The LATCHED lettering is a separate font object on the plug face.
removable = ("Gate proxy", "Closed plug", "Plug ", "LATCHED")
rows = []
for y in (-2.2, 2.2):
    for size in [(1.77,.80,1.00), (1.77,.95,1.00)]:
        centre = (30.9,y,0)
        closed = sweep(centre,(30.9,y,1.95),size)
        opened = [n for n in closed if not n.startswith(removable)]
        rows.append(dict(y_m=y, box_xyz_m=size,
                         shaft=sweep((21.9,y,0),(36.9,y,0),size),
                         d4_closed=closed, d4_gate_and_plug_removed=opened))
print(rows)
out = Path(sys.argv[sys.argv.index("--")+1])
(out/"access.json").write_text(json.dumps(rows,indent=2)+"\n")

if "--rooms" in sys.argv:
    # Check threshold translations only. The witness represents a carried box.
    checks = []
    for side in (-1, 1):
        for deck, offset, z in [(2, 2.2, 2.1), (2, 2.4, 2.1), (3, 2.2, 2.1), (4, 2.2, 1.95)]:
            x = 21.9 + (deck-1)*3
            hits = sweep((x, side*offset, 0), (x, side*offset, z), (1.77,.60,.45))
            remaining = [n for n in hits if not n.startswith(removable)]
            checks.append(dict(deck=deck, y_m=side*offset, end_z_m=z,
                               gate_and_plug_removed=remaining))
    print(checks)
    (out/"thresholds.json").write_text(json.dumps(checks,indent=2)+"\n")
