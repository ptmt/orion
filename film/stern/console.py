"""Three flight displays with a recessed backup switch panel below the glass."""

import json
from math import pi, sin, cos, radians
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/draft"))
sys.path.insert(0, str(ROOT / "film/stern"))
from common import Shot
from mesh import export_mesh
from ship_library import link_ship

OUT = ROOT / "renders/stern/long"
k = Shot(ambient=0.022)
s = k.s
k.cam.data.clip_start = 0.01
k.cam.data.clip_end = 30
k.lens(37.5)
k.look((-0.32, -1.20, -0.128), (0, 0, -0.048))
k.cam.rotation_euler.rotate_axis("Z", radians(-1.2))


def finish(colour, metal=0, rough=0.4):
    m = k.mat(colour)
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    noise = t.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 720
    noise.inputs["Detail"].default_value = 4
    t.links.new(
        t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"]
    )
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.00023
    t.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    t.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


alloy = finish((0.44, 0.48, 0.53), 0.72, 0.26)
case = finish((0.061, 0.068, 0.081), 0.42, 0.39)
rubber = finish((0.009, 0.013, 0.017))
key = finish((0.04, 0.051, 0.058), 0.32)
glass = finish((0.002, 0.003, 0.006), 0.12, 0.16)
orange = finish((0.72, 0.123, 0.02), 0.26)
ink = k.mat((0.86, 0.89, 0.92), 0.14)
blue = k.mat((0.27, 0.71, 1), 2.3)


def box(m, p, size, r=0.003):
    ob = k.box(m, p, size)
    # Bake scale into the mesh so bevel widths are in metres.
    for v in ob.data.vertices:
        v.co = Vector([a * b for a, b in zip(v.co, size)])
    ob.scale = (1, 1, 1)
    if r:
        bevel = ob.modifiers.new("Edge radius", "BEVEL")
        bevel.width = r
        bevel.segments = 4
        bevel.harden_normals = True
    return ob


def stud(m, p, r, d, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=r, depth=d, location=p, rotation=(pi / 2, 0, 0)
    )
    ob = bpy.context.object
    ob.data.materials.append(m)
    mod = ob.modifiers.new("Turned edge", "BEVEL")
    mod.width = min(d * 0.2, r * 0.07)
    mod.segments = 3
    return ob


def text(x, y, z, body, size, material=ink):
    font = bpy.data.curves.new(body, "FONT")
    font.body = body
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = size
    font.materials.append(material)
    obj = k.add(bpy.data.objects.new(body, font))
    obj.location = (x, y, z)
    obj.rotation_euler.x = pi / 2


def screw(x, z, y):
    stud(key, (x, y, z), 0.0032, 0.001)
    stud(rubber, (x, y - 0.00055, z), 0.00145, 0.00015, 6)


def light(name, position, target, power, colour, size):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.energy, lamp.color, lamp.size = power, colour, size
    ob = k.add(bpy.data.objects.new(name, lamp))
    ob.location = position
    ob.rotation_euler = (
        (Vector(position) - Vector(target)).to_track_quat("Z", "Y").to_euler()
    )


def display(name, source, side=0):
    # All three laminated faces are flush, with the two outer units toed in.
    wing = k.add(bpy.data.objects.new(name, None))
    angle = radians(12) * side
    wing.rotation_euler.z = -angle
    wing.location = (side * 0.310 * (1 + cos(angle)), -0.310 * abs(sin(angle)), 0)

    def mount(obj):
        obj.parent = wing
        return obj

    mount(box(case, (0, 0.037, -0.004), (0.619, 0.071, 0.392), 0.006))
    mount(box(rubber, (0, 0.001, 0), (0.594, 0.007, 0.342), 0.004))
    mount(box(glass, (0, -0.002, 0), (0.588, 0.003, 0.336), 0.002))
    corners = [
        (-0.288, -0.0036, 0.162),
        (0.288, -0.0036, 0.162),
        (-0.288, -0.0036, -0.162),
        (0.288, -0.0036, -0.162),
    ]
    panel = bpy.data.meshes.new(name)
    panel.from_pydata(corners, [], [(2, 3, 1, 0)])
    uv = panel.uv_layers.new()
    for loop in panel.loops:
        uv.data[loop.index].uv = [(0, 1), (1, 1), (0, 0), (1, 0)][loop.vertex_index]
    mount(k.add(bpy.data.objects.new(name + " LCD", panel)))
    m = k.mat((0.001, 0.0015, 0.003))
    panel.materials.append(m)
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.18
    bs.inputs["Specular IOR Level"].default_value = 0.2
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(source))
    tex.image_user.frame_duration = 480
    tex.image_user.use_auto_refresh = True
    t.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.68 if side else 1.3
    for i in (-1, 1):
        for z in (-0.175, 0.175):
            mount(stud(key, (0.301 * i, -0.0001, z), 0.0026, 0.0014))
            mount(stud(rubber, (0.301 * i, -0.0009, z), 0.0011, 0.0004, 6))
    # Shallow glare shield above the displays.
    mount(box(key, (0, -0.012, 0.186), (0.619, 0.042, 0.008), 0.003))
    mount(box(rubber, (0, -0.013, 0.181), (0.616, 0.036, 0.003), 0.001))
    return wing, corners, bs


def rail(x, z):
    # Rounded stainless guards protect against side loads from a glove.
    data = bpy.data.curves.new("Guard", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = 0.00165
    data.bevel_resolution = 4
    path = data.splines.new("POLY")
    pts = [(x, -0.021, z - 0.019)]
    for sign in (-1, 1):
        for i in range(10):
            a = pi * 0.5 * i / 9
            if sign > 0:
                a = pi / 2 - a
            pts.append(
                (x, -0.039 - 0.006 * sin(a), z + sign * (0.013 + 0.006 * cos(a)))
            )
    pts.append((x, -0.021, z + 0.019))
    path.points.add(len(pts) - 1)
    for vertex, p in zip(path.points, pts):
        vertex.co = (*p, 1)
    data.materials.append(alloy)
    k.add(bpy.data.objects.new("Switch guard", data))


def switch(x, legend):
    z = -0.230
    stud(rubber, (x, -0.023, z), 0.009, 0.004)
    stud(alloy, (x, -0.025, z), 0.007, 0.003, 6)
    stud(rubber, (x, -0.027, z), 0.0045, 0.003)
    a = Vector((x, -0.028, z))
    b = Vector((x, -0.045, z + 0.006))
    k.cone(alloy, a, b, 0.002, 0.003)
    k.ball(alloy, b, 0.003, 16)
    text(x, -0.0225, z + 0.021, legend, 0.006, ink)
    for sign in (-1, 1):
        rail(x + 0.016 * sign, z)


screens = [
    display("DU 1", OUT / "guidance.mp4", -1),
    display("DU 2", OUT / "instruments.mp4"),
    display("DU 3", OUT / "systems.mp4", 1),
]
box(rubber, (0, 0.103, -0.022), (2, 0.065, 0.75))
box(case, (0, -0.002, -0.238), (0.618, 0.032, 0.093), 0.004)
box(rubber, (0, -0.02, -0.233), (0.596, 0.003, 0.069), 0.002)
for x, width in [(-0.22, 0.147), (-0.046, 0.185), (0.132, 0.157), (0.256, 0.078)]:
    box(key, (x, -0.021, -0.233), (width, 0.002, 0.064), 0.001)
    for sign in (-1, 1):
        screw(x + sign * (width / 2 - 0.006), -0.208, -0.0225)
for i, caption in enumerate(("BUS A", "BUS B", "TIE")):
    switch(-0.266 + i * 0.046, caption)
for i, legend in enumerate(("ACK", "RESET", "LAMP TEST")):
    x = -0.099 + i * 0.053
    box(rubber, (x, -0.025, -0.23), (0.047, 0.01, 0.031), 0.002)
    box(case, (x, -0.03, -0.23), (0.041, 0.009, 0.025), 0.002)
    text(x, -0.035, -0.23, legend, 0.006)
text(-0.047, -0.0225, -0.207, "CAUTION / WARNING", 0.006)
# A recessed, separately guarded manual cutoff and two circuit indicators.
for x in (0.094, 0.157):
    box(rubber, (x, -0.024, -0.23), (0.049, 0.009, 0.029), 0.001)
    box(orange, (x, -0.029, -0.23), (0.04, 0.005, 0.021), 0.002)
    text(x, -0.032, -0.23, "CUTOFF" if x < 0.11 else "INHIBIT", 0.006)
    for sign in (-1, 1):
        box(case, (x + sign * 0.025, -0.034, -0.23), (0.004, 0.027, 0.039), 0.001)
    box(case, (x, -0.033, -0.210), (0.054, 0.025, 0.004), 0.001)
for i in (-1, 1):
    x = 0.256 + i * 0.016
    stud(rubber, (x, -0.024, -0.228), 0.005, 0.004)
    stud(blue, (x, -0.026, -0.228), 0.002, 0.002)
    text(x, -0.0225, -0.211, "A" if i < 0 else "B", 0.006)
for sign in (-1, 1):
    box(
        key, (sign * 0.58, -0.06, -0.244), (0.545, 0.067, 0.11), 0.009
    ).rotation_euler.z = -sign * radians(12)
    box(
        rubber, (sign * 0.58, -0.091, -0.216), (0.536, 0.006, 0.02), 0.002
    ).rotation_euler.z = -sign * radians(12)
# Low cabin illumination and out-of-frame light strips reflected by the glass.
light("Hatch", (-0.73, -0.37, 0.39), (0, 0, -0.16), 5.4, (0.85, 0.92, 1), 0.29)
light(
    "Panel light", (-0.23, -0.27, -0.12), (-0.15, 0, -0.24), 0.32, (0.86, 0.92, 1), 0.26
)
light("Instrument wash", (0.4, -0.23, -0.15), (0, 0, -0.22), 0.55, (0.4, 0.61, 1), 0.4)
light("Cabin bounce", (0.65, -0.44, 0.6), (0, 0, 0), 1.7, (1, 0.89, 0.75), 0.5)
for i in range(2):
    strip = box(
        k.mat((0.65, 0.78, 1), 0.78),
        (0.66 + i * 0.04, -0.54, 0.21),
        (0.022, 0.007, 0.65),
        0.002,
    )
    strip.rotation_euler.y = 0.52
    strip.visible_camera = False
    strip.visible_shadow = False
    strip.visible_diffuse = False

s.render.engine = "CYCLES"
s.cycles.samples = 16
s.cycles.max_bounces = 3
s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 2400, 1000
s.render.resolution_percentage = 100
s.render.fps = 24
s.frame_start, s.frame_end = 1, 480
s.frame_set(1)
s.view_settings.look = "AgX - Medium High Contrast"
s.render.filepath = str(OUT / "console.png")
bpy.context.view_layer.update()


def handheld(t):
    # The operator keeps the centre screen framed while leaning in near cutoff.
    breath = sin(1.48 * t + 0.26 * sin(0.74 * t))
    lean = 0.5 + 0.5 * sin(0.81 * t - 1.36)
    eye = (
        -0.32 + 0.014 * sin(1.05 * t) + 0.003 * cos(2.53 * t),
        -1.212 + 0.026 * lean + 0.004 * breath,
        -0.128 + 0.006 * breath + 0.002 * cos(2.8 * t),
    )
    # Small, irregular corrections lag the body motion. No frame noise.
    aim_x = 0.008 * sin(1.05 * t - 0.7) + 0.003 * cos(2.53 * t) + 0.00055 * sin(9.3 * t)
    aim_z = -0.046 + 0.004 * breath + 0.0016 * cos(3.41 * t) + 0.00042 * cos(11.6 * t)
    roll = (
        -1.2 + 0.28 * sin(1.12 * t + 1.3) + 0.08 * sin(2.67 * t) + 0.016 * sin(8.7 * t)
    )
    k.look(eye, (aim_x, 0, aim_z))
    k.cam.rotation_euler.rotate_axis("Z", radians(roll))


def pose():
    bpy.context.view_layer.update()
    return [list(v) for v in k.cam.matrix_world.inverted()]


base = pose()
panels = [
    [list(wing.matrix_world @ Vector(p)) for p in corners[:3]]
    for wing, corners, _ in screens
]
poses = []
for frame in range(1, s.frame_end + 1):
    handheld((frame - 1) / s.render.fps)
    k.cam.keyframe_insert("location", frame=frame)
    k.cam.keyframe_insert("rotation_euler", frame=frame)
    poses.append(pose())
s.frame_set(1)
(OUT / "panel.json").write_text(
    json.dumps(
        dict(
            base=base,
            poses=poses,
            panels=panels,
            focal=k.cam.data.lens * s.render.resolution_x / k.cam.data.sensor_width,
        )
    )
)
export_mesh(s, OUT / "console.bin", ("MESH", "CURVE", "FONT"))


def plan_layer():
    # Pixel coordinates match monitor.pos(). Keep the relief within 0.6 mm
    # of the panel so the oblique camera sees an almost orthographic plan.
    model = k.add(bpy.data.objects.new("Orion / live plan", None))
    model.parent = screens[1][0]
    pixel = 0.576 / 2560
    model.location = ((441 - 1280) * pixel, -0.00393, (720 - 726) * pixel)
    model.rotation_euler.x = pi / 2
    model.scale = (10.8 * pixel, 10.8 * pixel, 0.000024)

    # Reconstruct the uncompressed normals for an emissive inspection view.
    mat = k.mat(0)
    tree = mat.node_tree
    normal = tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"]
    stretch = tree.nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (1, model.scale.z / model.scale.x, 1)
    tree.links.new(normal, stretch.inputs[0])
    unit = tree.nodes.new("ShaderNodeVectorMath")
    unit.operation = "NORMALIZE"
    tree.links.new(stretch.outputs[0], unit.inputs[0])
    sun = tree.nodes.new("ShaderNodeVectorMath")
    sun.operation = "DOT_PRODUCT"
    sun.inputs[1].default_value = (-0.22, -0.70, 0.66)
    tree.links.new(unit.outputs[0], sun.inputs[0])
    tint = tree.nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (0.055, 0.10, 0.22, 1)
    tint.color_ramp.elements[1].color = (0.76, 0.87, 1.0, 1)
    tree.links.new(sun.outputs["Value"], tint.inputs[0])
    emission = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(tint.outputs[0], emission.inputs[0])
    tree.links.new(emission.outputs[0], tree.nodes["Material Output"].inputs[0])
    for group in link_ship(s).values():
        for obj in group.objects:
            obj.parent = model
            obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False
            for slot in obj.material_slots:
                slot.link = "OBJECT"
                slot.material = mat
    return model


plan = plan_layer()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Orion-console.blend"), compress=True)
# The fast preview uses its own baked plan in the centre video.
for obj in plan.children:
    obj.hide_render = True

# Render glass and hardware with a margin for the moving camera. Restore
# the reference pose only for this pass, after saving the animated scene.
k.cam.animation_data_clear()
k.look((-0.32, -1.20, -0.128), (0, 0, -0.048))
k.cam.rotation_euler.rotate_axis("Z", radians(-1.2))
s.render.resolution_x, s.render.resolution_y = 2688, 1120
k.cam.data.lens *= 2400 / 2688
for _, _, bs in screens:
    bs.inputs["Emission Strength"].default_value = 0
bpy.ops.render.render(write_still=True)
