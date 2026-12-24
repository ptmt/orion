"""Longitudinal section through the 03 and 09 tank axes of models/current/Orion.blend."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector


def section_material(name, rgb):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Metallic"].default_value = 0.25
    shader.inputs["Roughness"].default_value = 0.42
    shader.inputs["Emission Color"].default_value = (*rgb, 1)
    shader.inputs["Emission Strength"].default_value = 0.22
    return material


def cut(obj, normal, material, loops):
    """Keep the back half of a closed mesh and outline each exposed face."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    # Collapse the 10 µm end rings of the revolved capsules to their poles.
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.00003)
    bmesh.ops.bisect_plane(
        bm, geom=[*bm.verts, *bm.edges, *bm.faces],
        plane_co=(0, 0, 0), plane_no=normal, clear_outer=True, dist=0.000002,
    )
    edges = [e for e in bm.edges if e.is_boundary]
    faces = bmesh.ops.holes_fill(bm, edges=edges)["faces"]
    assert len(faces) == loops, obj.name
    # Graphic rim on the section plane only. It does not specify wall thickness.
    mesh.materials.append(bpy.data.materials["Titanium"])
    mesh.materials.append(material)
    bmesh.ops.inset_individual(bm, faces=faces, thickness=0.065, depth=0)
    for f in bm.faces:
        if all(abs(v.co.dot(normal)) < 0.00001 for v in f.verts):
            f.smooth = False
            f.material_index = 2 if f in faces else 1
    assert all(e.is_manifold for e in bm.edges), obj.name
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


scene = bpy.context.scene
objects = bpy.data.objects
for c in bpy.data.collections:
    if c.name.startswith("Trial"):
        c.hide_viewport = c.hide_render = True

tanks = list(bpy.data.collections["04   Split tanks"].objects)
assert len(tanks) == 24
axis = Vector((1, 0, 0))
end = objects["Working fluid 03A"].bound_box
radial = (Vector(end[0]) + Vector(end[6])) / 2
radial.x = 0
radial.normalize()
normal = axis.cross(radial)
fluid = section_material("Working fluid section", (0.008, 0.46, 0.68))
gold = section_material("Cartridge allocation", (0.98, 0.33, 0.035))
violet = section_material("Partner allocation", (0.44, 0.245, 0.71))

for tank in tanks:
    center = (Vector(tank.bound_box[0]) + Vector(tank.bound_box[6])) / 2
    depth = center.dot(normal)
    if abs(depth) < 0.001:
        cut(tank, normal, fluid, 1)
    elif depth > 0:
        tank.hide_render = tank.hide_viewport = True
        saddle = objects["Saddle " + tank.name]
        saddle.hide_render = saddle.hide_viewport = True
        if tank.name.endswith("A"):
            slot = int(tank.name[-3:-1])
            for tag in ("Port", "Bypass", "Collect"):
                pipe = objects[f"{tag} {slot - 1}"]
                pipe.hide_render = pipe.hide_viewport = True
            for tag in ("Tap A", "Tap B", "Valve Tap A", "Valve Tap B"):
                pipe = objects[f"{tag} {slot}"]
                pipe.hide_render = pipe.hide_viewport = True
assert sum(t.hide_render for t in tanks) == 10
assert sum(len(t.data.materials) == 3 for t in tanks) == 4
cut(objects["Cartridges"], normal, gold, 2)
cut(objects["Partner"], normal, violet, 2)

# Use the cold radiator finish instead of the departure glow.
for i in range(8):
    for face in objects[f"Radiator fin {i+1}"].data.polygons:
        face.material_index = 0

# Keep the axial structure and source routes in the foreground for context.
cam = bpy.data.objects.new("Tank section", bpy.data.cameras.new("Tank section"))
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((61.1, 0, 0))
cam.location = target + normal * 100 - axis * 39 + radial * 22
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.rotate_axis("Z", -0.03)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 51
cam.data.clip_end = 300

root = Path(__file__).resolve().parents[1]
out = root / "docs/evidence/current/tank-section.png"
scene.render.resolution_x = 3200
scene.render.resolution_y = 1600
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.cycles.samples = 24
scene.cycles.adaptive_min_samples = 8
scene.cycles.max_bounces = 4
if "--save" in sys.argv:
    path = root / "models/current/Orion-section.blend"
    scene.render.filepath = "//../../docs/evidence/current/tank-section.png"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.shading.color_type = "MATERIAL"
            space.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
scene.render.filepath = str(out)
if "--draft" in sys.argv:
    scene.render.resolution_percentage = 35
    scene.cycles.samples = 3
    scene.cycles.adaptive_min_samples = 2
    scene.render.filepath = "/tmp/orion-tank-section.png"
bpy.ops.render.render(write_still=True)
