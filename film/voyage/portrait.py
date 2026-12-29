"""Bake the skin's short-range occlusion and find the lip and eyelid contours.
Run inside Blender after tailor.py. Measurements below are in millimetres.
"""

import json
from pathlib import Path
from math import sin, cos, sqrt, pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[2] / "renders"
crew = json.loads((root / "voyage5/crew.json").read_text())
body = crew["parts"]["body"]
vertices = [Vector(p) * 1000 for p in zip(*[iter(body["xyz"])] * 3)]
faces = [tuple(reversed(f)) for f in zip(*[iter(body["tris"])] * 3)]
surface = BVHTree.FromPolygons(vertices, faces, all_triangles=True)
normals = [Vector() for p in vertices]
adj = [set() for p in vertices]
for tri in faces:
    a, b, c = (vertices[j] for j in tri)
    n = (b - a).cross(c - a)
    for j in tri:
        normals[j] += n
        adj[j].update(tri)
samples = []
for k in range(96):
    a = k * pi * (3 - sqrt(5))
    z = (k + 0.5) / 48 - 1
    r = sqrt(1 - z * z)
    samples.append(Vector((r * cos(a), r * sin(a), z)))
ao = []
for p, n in zip(vertices, normals):
    if p.z < 540 or not n.length_squared:
        ao.append(0)
        continue
    n.normalize()
    shade = 0
    for ray in samples:
        w = n.dot(ray)
        if w <= 0:
            continue
        dist = surface.ray_cast(p + n * 0.12, ray, 26)[3]
        if dist is not None:
            shade += w * (1 - dist / 26)
    ao.append(shade / 24)
ao = [round(0.6 * v + 0.4 * sum(ao[k] for k in nb) / max(1, len(nb)), 4) for v, nb in zip(ao, adj)]
# The lips overlap in projection. Propagate labels along connected edges.
marks = {}
for i, (x, y, z) in enumerate(vertices):
    if abs(x) < 20 and y < -118 and 601 < z < 637:
        if z < 615:
            marks[i] = 1
        if z > 624:
            marks[i] = 0
front = list(marks)
while front:
    queue = []
    for i in front:
        for j in adj[i]:
            x, y, z = vertices[j]
            if j not in marks and abs(x) < 20 and y < -118 and 601 < z < 637:
                marks[j] = marks[i]
                queue.append(j)
    front = queue
# Scan the true opening from the front to place the waterline and lash roots.
rim = []
for i in range(117):
    x = 14 + i / 4
    gap = []
    for j in range(135):
        z = 672 + j * 0.1
        hit = surface.ray_cast(Vector((x, -165, z)), Vector((0, 1, 0)), 48)[0]
        if hit is None:
            gap.append(z)
    if len(gap) < 3:
        continue
    line = [x]
    for z in (gap[0] - 0.12, gap[-1] + 0.12):
        y = surface.ray_cast(Vector((x, -165, z)), Vector((0, 1, 0)), 48)[0]
        if y is None:
            break
        line.extend((round(z, 3), round(y.y, 3)))
    if len(line) == 5:
        rim.append(line)
print("Lid profile", rim[::14], "jaw", len(marks), "AO", max(ao))
out = root / "voyage5"
out.mkdir(exist_ok=True)
(out / "portrait.json").write_text(json.dumps(dict(ao=ao, lower=marks, rim=rim), separators=(",", ":")))
