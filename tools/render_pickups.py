"""Blender oblique cutaway of the Ø19.5 fore pickups and forward headers."""
import sys
from pathlib import Path
from mathutils import Vector
import bpy

sys.path.insert(0, str(Path(__file__).parent))
from probe_headers import layout, network

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.world = bpy.data.worlds.new("Slate")
scene.world.color = (.009, .017, .032)
sh = scene.display.shading
sh.background_type = 'WORLD'
sh.light = 'STUDIO'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.color_type = 'OBJECT'
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = 2000
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
camera = bpy.data.cameras.new("Forward assembly")
cam = bpy.data.objects.new("Camera", camera)
scene.collection.objects.link(cam)
cam.location = (70, -120, 45)
cam.rotation_euler = (Vector((24,0,0)) - cam.location).to_track_quat('-Z','Y').to_euler()
camera.type = 'ORTHO'
camera.ortho_scale = 56
camera.clip_end = 300
scene.camera = cam
white = (.86, .92, 1)
steel = (.19,.27,.39)
gold = (1,.45,.05)
green = (.06,.89,.69)
pink = (.97,.21,.42)
blue = (.19,.56,1)


def draw(row, color):
    name,v,f = row
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v, [], f)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.color = (*color,1)


def label(text, x, y, size, color=white):
    data = bpy.data.curves.new(text, 'FONT')
    data.body = text
    data.size = size
    obj = bpy.data.objects.new(text, data)
    scene.collection.objects.link(obj)
    obj.color = (*color,1)
    obj.parent = cam
    obj.location = (x,y,-10)


q = layout.shape(19.5, 115, 40, True, fin_inset=.001)
arms, feeds, engines, _, _, headers, _ = network(q, 19.5)
draw(q["nose"], steel)
draw(q["shell"], (.28,.36,.48))
draw(layout.lathe("Forward spine", [(.24,1.28),(18.21,1.28)]),steel)
for member in layout.frame_members():
    draw(member, steel)
for item in engines + arms:
    draw(item, gold)
for item in feeds:
    key, az, _ = item[0].split()
    draw(item, blue if key == "Source" else green if az in ("30","210") else pink)
for item in headers:
    draw(item, green if item[0].split()[1] == "A" else pink)
for name, vertices, faces in q["tanks"]:
    if name.endswith("A"):
        # Cut the cylinders at the same axial plane for visibility.
        draw((name, [(min(v.x,44),v.y,v.z) for v in vertices], faces), steel)
label("ORION    /    Fore brake supports and twin headers", -26, 12.6, 1.26)
label("19.5 m shield    /    tanks cut at 44 m", 9.5, 12.75, .83)
for x, text, color in [(-26,"Brake + pickups", gold), (-13,"Source routes", blue),
                       (-1,"Pair A + header", green), (12,"Pair B + header", pink)]:
    label(text, x, -13.6, 1, color)
scene.render.filepath = str((Path(sys.argv[sys.argv.index("--")+1])/"assembly.png").resolve())
bpy.ops.render.render(write_still=True)
