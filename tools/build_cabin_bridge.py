"""Blender 4.3: two local cabin-bridge hypotheses from the saved Orion exterior."""
import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("exterior", type=Path)
cli.add_argument("output", type=Path)
args = cli.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(args.exterior.resolve()))
s = bpy.context.scene
s.name = "Orion | Cabin bridge concepts"
s.timeline_markers.clear()

def group(name):
    c = bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c

base = group("CUTAWAY | clipped reference hull")
bridge = group("BRIDGE | inboard load-path hypothesis")
ties = group("OPTION B | lateral ties to candidate ring")
rig = group("REVIEW | camera")
service = group("REFERENCE | service volume is not cleared")

ring_source = None
ring_clipped = None
for ob in list(s.objects):
    if ob.type == "LIGHT":
        continue
    ob.hide_render = True
    ob.hide_set(True)
    if not ob.name.startswith(("Protected volume envelope", "Protected module rib", "Longeron")):
        continue
    # Copy reference meshes into this review only. Remove the camera-side half
    # of the hull and ribs; trim the baseline rails to the framing window.
    m = ob.data.copy()
    o = ob.copy()
    o.data = m
    base.objects.link(o)
    o.hide_render = False
    o.hide_set(False)
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.transform(ob.matrix_world)
    planes = [((16.8, 0, 0), (1, 0, 0)), ((27.9, 0, 0), (-1, 0, 0))]
    if ob.name.startswith("Protected module rib") and abs(ob.location.x - 23.95) < .001:
        ring_source, ring_clipped = ob, o
    if not ob.name.startswith("Longeron"):
        planes.append(((0, 0, 0), (0, 1, 0)))
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces],
                              dist=.00001, plane_co=co, plane_no=no, clear_inner=True)
    if bm.faces:
        bm.transform(ob.matrix_world.inverted())
        bm.to_mesh(m)
        m.update()
    else:
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(m)
    bm.free()

def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = .38
    p.inputs["Metallic"].default_value = .45
    return m

gold = material("Review | candidate axial path", (.83, .31, .035))
cyan = material("Review | candidate lateral restraint", (.028, .52, .66))
violet = material("Review | existing service envelope", (.50, .26, .79))
assert ring_source and ring_clipped
receiver = ring_source.copy()
receiver.name = "Candidate receiving ring | stiffness unverified"
receiver.data = ring_source.data.copy()
receiver.data.materials.clear()
receiver.data.materials.append(cyan)
ties.objects.link(receiver)
receiver.hide_render = False

def rod(name, start, end, radius, mat, collection):
    p, q = Vector(start), Vector(end)
    d = q - p
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=d.length,
                                       location=(p+q)/2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection.objects.link(o)
    o.data.materials.append(mat)
    return o

x0, x1, xr = 18.5, 26.2, 23.95
def p(x, radius, angle):
    return (x, radius*math.cos(angle), radius*math.sin(angle))

for i in range(4):
    angle = math.pi/4 + i*math.pi/2
    # Central corridor is a hypothesis; end connections are just witness joins.
    rod("Candidate inboard axial member", p(x0, .66, angle), p(x1, .66, angle),
        .095, gold, bridge)
    for x, r in [(x0, 1.42), (x1, 1.54)]:
        rod("Provisional load transfer adapter", p(x, r, angle), p(x, .66, angle),
            .12, gold, bridge)
    rod("Lateral pickup | stiffness not established", p(xr, .66, angle),
        p(xr, 3.01, angle), .061, cyan, ties)

# A dashed witness at the aft neck marks the existing service envelope:
# it overlaps the inboard bridge and would need to be rerouted or integrated.
for i in range(24):
    start = i*math.tau/24
    rod("Aft service envelope | interference reference", p(26.2, .797, start),
        p(26.2, .797, start+.165), .030, violet, service)

camdata = bpy.data.cameras.new("Cabin review camera")
cam = bpy.data.objects.new(camdata.name, camdata)
rig.objects.link(cam)
cam.location = (26.4, -15.0, 5.3)
cam.rotation_euler = (Vector((22.35, 0, .15))-cam.location).to_track_quat("-Z","Y").to_euler()
camdata.type = "ORTHO"
camdata.ortho_scale = 13.7
s.camera = cam
s.render.film_transparent = True
s.render.resolution_x = 1400
s.render.resolution_y = 760
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA"
s.cycles.samples = 40
s.cycles.use_denoising = False
for layer in s.view_layers:
    layer.cycles.use_denoising = False
assert len(base.objects) == 13, [o.name for o in base.objects]
assert len(bridge.objects) == 12 and len(ties.objects) == 5
for name, show in [("a-inboard",False), ("b-ring-pickups",True)]:
    ties.hide_render = not show
    ring_clipped.hide_render = show
    ring_clipped.hide_set(show)
    for o in ties.objects:
        o.hide_set(not show)
    s.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
s.render.filepath = "//Orion-Cabin-Bridge.png"
s["Scope"] = "Geometry hypotheses only. Adapters, stiffness, and cabin clearances are not validated."
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D" and area.spaces.active.region_3d:
            area.spaces.active.region_3d.view_perspective = "CAMERA"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"Orion-Cabin-Bridge.blend"), compress=True)
