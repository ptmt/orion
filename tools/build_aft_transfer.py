"""Orion: aft cabin-transfer blockout. Run with Blender 4.3."""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Vector

src, dest = (Path(a).resolve() for a in sys.argv[sys.argv.index("--") + 1:])
dest.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
s = bpy.context.scene
s.name = "Orion | Aft transfer and services"
bpy.data.collections["OPTION B | lateral ties to candidate ring"].hide_render = True
bpy.data.collections["OPTION B | lateral ties to candidate ring"].hide_viewport = True
bpy.data.collections["REFERENCE | service volume is not cleared"].hide_render = True
bpy.data.collections["REFERENCE | service volume is not cleared"].hide_viewport = True
for ob in s.objects:
    if ob.name.startswith("Provisional load transfer adapter") and ob.location.x > 25:
        ob.hide_render = True
        ob.hide_set(True)

def collection(name):
    c = bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c

adapter = collection("TRANSFER | tapered aft adapter blockout")
service = collection("SERVICES | replacement envelopes, unallocated")
def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = .35
    p.inputs["Roughness"].default_value = .34
    return m

gold = bpy.data.materials["Review | candidate axial path"]
blue = mat("Review | service route envelopes", (.04, .46, .74))
def rod(label, start, end, radius, material, group):
    a, b = Vector(start), Vector(end)
    d = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=d.length,
                                       location=(a+b)/2)
    obj = bpy.context.object
    obj.name = label
    obj.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    group.objects.link(obj)
    obj.data.materials.append(material)

X0, X1, INNER, OUTER = 26.20, 27.25, .66, 1.54
def point(x, r, angle):
    return (x, r*math.cos(angle), r*math.sin(angle))

for i in range(4):
    a = math.pi/4 + i*math.pi/2
    inner, outer = point(X0, INNER, a), point(X1, OUTER, a)
    rod("Inclined adapter leg | concept", inner, outer, .095, gold, adapter)
    rod("Inboard clevis envelope", point(X0-.08, INNER, a), point(X0+.08, INNER, a),
        .13, gold, adapter)
    rod("Aft rail node envelope", point(X1-.09, OUTER, a), point(X1+.09, OUTER, a),
        .13, gold, adapter)
    rod("Candidate receiving cross-frame edge", outer, point(X1, OUTER, a+math.pi/2),
        .073, gold, adapter)
    direction = i*math.pi/2
    rod("Straight service-route envelope", point(23.4, .25, direction),
        point(28.1, .25, direction), .055, blue, service)

# Conservative radial checks for the simplified round envelope and clevis.
assert abs(.90-(INNER+.13)-.11) < 1e-10
assert abs((INNER-.13)-(.25+.055)-.225) < 1e-10
assert len(adapter.objects) == 16 and len(service.objects) == 4

s.camera.location = (31.7, -13.1, 5.2)
s.camera.rotation_euler = (Vector((22.35, 0, .14))-s.camera.location).to_track_quat("-Z","Y").to_euler()
s.camera.data.ortho_scale = 14.0
s.render.resolution_x = 1550
s.render.resolution_y = 840
s.cycles.samples = 40
s.render.filepath = str(dest / "aft-transfer.png")
bpy.ops.render.render(write_still=True)
s.render.filepath = "//Orion-Aft-Transfer.png"
s["Scope"] = "Aft joint and straight service envelopes only. No validated fasteners, pressure seal, receiving frame, or service bends."
bpy.ops.wm.save_as_mainfile(filepath=str(dest/"Orion-Aft-Transfer.blend"), compress=True)
