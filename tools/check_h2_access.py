"""Conservative swept-box access checks on the saved H2 assembly."""
import bpy
import json
from pathlib import Path
import sys

deps = bpy.context.evaluated_depsgraph_get()
boxes = []
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    mesh = obj.evaluated_get(deps)
    verts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    boxes.append((obj.name, [(min(axis),max(axis)) for axis in zip(*verts)]))


def sweep(a, b, size):
    bounds = [(min(x,y)-w/2, max(x,y)+w/2) for x,y,w in zip(a,b,size)]
    return sorted(name for name,box in boxes
                  if all(x < hi and lo < y for (x,y),(lo,hi) in zip(bounds,box)))


rows = []
for y in (-2.2, 2.2):
    for size in [(1.77,.80,1.00), (1.77,.95,1.00)]:
        centre = (30.9,y,0)
        closed = sweep(centre,(30.9,y,1.95),size)
        opened = [n for n in closed if not n.startswith(("Gate proxy","Closed plug","Plug "))]
        rows.append(dict(y_m=y, box_xyz_m=size,
                         shaft=sweep((21.9,y,0),(36.9,y,0),size),
                         d4_closed=closed, d4_gate_and_plug_removed=opened))
print(rows)
out = Path(sys.argv[sys.argv.index("--")+1])
(out/"access.json").write_text(json.dumps(rows,indent=2)+"\n")
