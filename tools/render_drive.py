"""Orthographic split-hull sections using the saved drive probe."""
import sys
from pathlib import Path
from math import pi

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from probe_drive import sleeve, layout
from ship_model import load, ROOT

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.world = bpy.data.worlds.new("Slate")
scene.world.color = (.009, .017, .032)
sh = scene.display.shading
sh.background_type = 'WORLD'
sh.light = 'FLAT'
sh.color_type = 'OBJECT'
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = 2000
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
camera = bpy.data.cameras.new("Section")
cam = bpy.data.objects.new("Section", camera)
scene.collection.objects.link(cam)
cam.location = (80, -110, 0)
cam.rotation_euler = (pi/2, 0, 0)
camera.type = 'ORTHO'
camera.ortho_scale = 90
scene.camera = cam
white = (.86, .92, 1)
muted = (.39, .55, .71)
teal = (.06, .81, .70)
blue = (.14, .43, .96)
gold = (1, .61, .09)
red = (1, .19, .12)
steel = (.14, .23, .34)


def place(name, data, color, x, y, z):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.color = (*color, 1)
    return obj


def label(text, x, z, size, color=white):
    data = bpy.data.curves.new(text, 'FONT')
    data.body = text
    data.size = size
    data.align_y = 'CENTER'
    obj = place(text, data, color, x, -12, z)
    obj.rotation_euler.x = pi/2


def draw(row, z, color):
    name, v, f = row
    if name in (*row_names, "Aperture", "Jet"):
        f = f[-2:]  # Only the cut faces in the axial plane.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], f)
    mesh.update()
    place(name, mesh, color, 0, 0, z)


row = next(r for r in load(ROOT / "docs/evidence/drive-fit/probe.json") if r["diameter_m"] == 19)
row_names = tuple(row["bounds_m"])
q = layout.shape(19, 115, 40, True, fin_inset=.001)
label("ORION    /    19 m screen    +    115 m hull", 38, 19.7, 1.65)
label("DRIVE STUDY     /     longitudinal section", 91, 19.7, 1.25, muted)
label("Cartridges", 45.2, 16, 1.45, teal)
label("Ordinary partner", 63.1, 16, 1.45, blue)
label("Spine", 92, 16, 1.45, muted)
label("Mount + drive", 105, 16, 1.45, gold)
for z, aperture in [(8.9, 0), (-11.1, row["aperture_m"])]:
    draw(q["core"], z, steel)
    for (name, bounds), color in zip(row["bounds_m"].items(), [teal, blue, white, gold]):
        draw(sleeve(name, bounds, True), z, color)
    disk = sleeve("Aperture", (115,115.22,aperture,q["ar"]), True) if aperture else q["aft"]
    draw(disk, z, muted)
    draw(sleeve("Jet", (114.6,121 if aperture else 115,2.25,3.10), True), z, teal if aperture else red)
    label("OPEN   /   3.35 m radius" if aperture else "SOLID   /   blocked", 38, z-6.7, 1.4, teal if aperture else red)
    label("45.2 m", 45.2, z+6.1, 1.05, muted)
    label("80.6 m", 77, z+6.1, 1.05, muted)
    label("110.4 m", 106, z+6.1, 1.05, muted)
label("Source and drive envelopes only     /     working cells, fins and frame hidden     /     nominal jet width", 38, -20.6, 1.15, muted)
scene.render.filepath = str(Path(sys.argv[sys.argv.index("--")+1]).resolve() / "section.png")
bpy.ops.render.render(write_still=True)
