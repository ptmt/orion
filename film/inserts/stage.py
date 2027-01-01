"""Small-scale photography in metres, Blender 5.2 / Cycles."""

import argparse
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage7"
OUT.mkdir(exist_ok=True, parents=True)
parser = argparse.ArgumentParser()
parser.add_argument("--save-only", action="store_true")
parser.add_argument("--metal", action="store_true")
parser.add_argument("--keep", action="store_true")
parser.add_argument("--proof", nargs="+", type=int)
parser.add_argument("--samples", type=int)
parser.add_argument("--start", type=int, default=1)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
if not args.keep:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Void")
scene.world.color = (0.001, 0.001, 0.002)
scene.render.engine = "CYCLES"
scene.render.fps = 24
scene.render.resolution_x, scene.render.resolution_y = 1440, 600
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.use_persistent_data = True
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.48
scene.view_settings.look = "AgX - Medium High Contrast"
cy = scene.cycles
cy.samples = args.samples or (4 if args.proof else 10)
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 3, 1, 2
cy.use_denoising = True
cy.sample_clamp_indirect = 4
if args.metal:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    cy.device = "GPU"


def paint(name, rgb, metal=0, rough=0.42, grain=0, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = rough
    if glow:
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = glow
    if grain:
        tex = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 4
        link(tex.outputs["Object"], noise.inputs[0])
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs[3].default_value = max(0.08, rough - 0.26)
        ramp.inputs[4].default_value = rough + 0.24
        link(noise.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], bs.inputs["Roughness"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.24
        bump.inputs["Distance"].default_value = 0.00055
        link(noise.outputs[0], bump.inputs["Height"])
        link(bump.outputs[0], bs.inputs["Normal"])
        for n, pos in [
            (tex, (-960, 70)),
            (noise, (-740, 70)),
            (bump, (-390, -160)),
            (ramp, (-390, 200)),
        ]:
            n.location = pos
    return m


def obj(name, data, p, parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = parent, p, rot
    if data is None:
        o.empty_display_size = 0.08
    return o


meshes = {}


def solid(parent, mat, p, size, bevel=0, rot=(0, 0, 0), sides=0):
    key = mat, size, bevel, sides
    if key not in meshes:
        mesh = bpy.data.meshes.new(mat.name)
        bm = bmesh.new()
        if sides:
            r, h = size
            bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r, depth=h)
            for f in bm.faces:
                f.smooth = sides > 10 and abs(f.normal.z) < 0.5
        else:
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, verts=bm.verts[:], vec=size)
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.verts[:] + bm.edges[:], offset=bevel, segments=4, affect="EDGES")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        meshes[key] = mesh
    return obj(mat.name, meshes[key], p, parent, rot)


X, Y = (0, math.pi / 2, 0), (math.pi / 2, 0, 0)


def tube(parent, mat, p, r, h, rot=(0, 0, 0), n=48, bevel=0):
    return solid(parent, mat, p, (r, h), bevel, rot, n)


def wire(parent, mat, paths, radius):
    cu = bpy.data.curves.new(mat.name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", radius, 1
    cu.resolution_u = 4
    for path in paths:
        sp = cu.splines.new("NURBS")
        sp.points.add(len(path) - 1)
        for v, p in zip(sp.points, path):
            v.co = (*p, 1)
        sp.order_u, sp.use_endpoint_u = min(3, len(path)), True
    cu.materials.append(mat)
    return obj(mat.name, cu, (0, 0, 0), parent)


def text(parent, mat, p, value, height, rot=Y):
    cu = bpy.data.curves.new(value, "FONT")
    cu.body, cu.size, cu.space_character = value, height, 1.15
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(mat)
    return obj(value, cu, p, parent, rot)


def aim(o, at):
    ray = Vector(at) - o.location
    o.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
    return ray.length


def light(name, p, at, power, color, size, width=None, parent=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.color, data.size = power, color, size
    if width:
        data.shape, data.size_y = "RECTANGLE", width
    o = obj(name, data, p, parent)
    aim(o, at)
    return o


def camera(frame, name, p, at, lens, aperture, parent=None):
    data = bpy.data.cameras.new(name)
    cam = obj(name, data, p, parent)
    data.lens, data.clip_start = lens, 0.01
    data.dof.use_dof, data.dof.aperture_fstop = True, aperture
    data.dof.aperture_blades = 8
    data.dof.focus_distance = aim(cam, at)
    scene.timeline_markers.new(name, frame=frame).camera = cam
    if frame == 1:
        scene.camera = cam
    return cam


def key(o, frame, **props):
    for prop, value in props.items():
        setattr(o, prop, value)
        o.keyframe_insert(data_path=prop, frame=frame)


def render(name, length):
    scene.frame_start, scene.frame_end = 1, length
    scene.frame_set(1)
    folder = OUT / name
    folder.mkdir(exist_ok=True)
    scene.render.filepath = str(folder / "####")
    if args.proof:
        scene.render.resolution_percentage = 70
        for f in args.proof:
            scene.frame_set(f)
            scene.render.filepath = str(OUT / f"{name}-{f}.png")
            bpy.ops.render.render(write_still=True)
    else:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
        if args.save_only:
            return
        scene.frame_start = args.start
        bpy.ops.render.render(animation=True)
