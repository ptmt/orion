"""Reduce a snapshot of the current ship to nine grey parts and measure them.

blender -b SNAPSHOT.blend -P film/draft/ship.py -- OUT.blend OUT.json
"""

import json
import sys
import bpy
from mathutils import Vector

# Part: (collection prefix, object name prefixes or None for everything, grey)
# Trial collections (windings, camera heads) and crew decks stay out of the film ship.
PARTS = {
    "shield": ("01", ("Forward geometric screen",), 0.16),
    "frame": ("01", None, 0.30),
    "brake": ("02", None, 0.42),
    "habitat": ("03", None, 0.72),
    "tanks_a": ("04", ("*A",), 0.55),
    "tanks_b": ("04", ("*B",), 0.44),
    "systems": ("05", None, 0.30),
    "radiators": ("06", None, 0.12),
    "drive": ("07", None, 0.22),
}


def matches(name, patterns):
    return any(
        name.endswith(p[1:]) if p[0] == "*" else name.startswith(p) for p in patterns
    )


out_blend, out_json = sys.argv[sys.argv.index("--") + 1 :]
taken, made, measured = set(), set(), {}
for part, (prefix, patterns, grey) in PARTS.items():
    source = [
        o
        for c in bpy.data.collections
        if c.name.startswith(prefix)
        for o in c.objects
        if o.type == "MESH"
        and o.name not in taken
        and (patterns is None or matches(o.name, patterns))
    ]
    if not source:
        sys.exit(
            f"No meshes for '{part}' (collection {prefix}*, names {patterns}). "
            "The ship file was reorganised. Update PARTS in film/draft/ship.py."
        )
    verts, faces, smooth = [], [], []
    for o in source:
        taken.add(o.name)
        base = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        faces += [[base + i for i in p.vertices] for p in o.data.polygons]
        smooth += [p.use_smooth for p in o.data.polygons]
    mesh = bpy.data.meshes.new(part)
    mesh.from_pydata(verts, [], faces)
    mesh.polygons.foreach_set("use_smooth", smooth)
    mesh.set_sharp_from_angle(angle=0.58)
    m = bpy.data.materials.new("Draft " + part)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (grey, grey, grey, 1)
    shader.inputs["Roughness"].default_value = 0.6
    mesh.materials.append(m)
    made.add(bpy.data.objects.new("ship_" + part, mesh))
    measured[part] = {
        "min": [round(min(v[i] for v in verts), 3) for i in range(3)],
        "max": [round(max(v[i] for v in verts), 3) for i in range(3)],
        "faces": len(faces),
    }

outlets = []
for o in bpy.data.objects:
    if o.name.startswith("Housing"):
        box = [o.matrix_world @ Vector(p) for p in o.bound_box]
        outlets.append([round(v, 3) for v in sum(box, Vector()) / 8])
if not outlets:
    sys.exit("No brake 'Housing' objects found. Braking plumes need their positions.")
json.dump(
    {
        "length_m": round(
            max(p["max"][0] for p in measured.values())
            - min(p["min"][0] for p in measured.values()),
            2,
        ),
        "shield_diameter_m": round(
            measured["shield"]["max"][1] - measured["shield"]["min"][1], 2
        ),
        "brake_outlets": sorted(outlets),
        "parts": measured,
    },
    open(out_json, "w"),
    indent=1,
)
bpy.data.libraries.write(out_blend, made, fake_user=True, compress=True)
