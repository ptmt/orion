"""Scout 02 passage replay. Fixed exposure, sun and two local inspection circuits."""

import json
import sys
from pathlib import Path
from math import radians, tan, cos, sin, pi
import bpy
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage19"
proof = "--proof" in sys.argv
bpy.ops.wm.open_mainfile(
    filepath=str(ROOT / "renders/voyage17/boom.blend"), load_ui=False, use_scripts=False
)
s = bpy.context.scene
s.timeline_markers.clear()
s.frame_set(1)
s.frame_end = 96
for ob in list(s.objects):
    if ob.type in ("LIGHT", "CAMERA"):
        bpy.data.objects.remove(ob, do_unlink=True)
    elif ob.animation_data and not ob.override_library:
        ob.animation_data_clear()
r = s.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1440, 600, 100
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.use_motion_blur = True
r.motion_blur_shutter = 0.085
r.use_persistent_data = True
s.cycles.samples = 4 if proof else 7
s.cycles.use_animated_seed = False
s.cycles.use_denoising = True
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0
bpy.context.preferences.filepaths.save_version = 0
s.cycles.device = "CPU"
if "--cpu" not in sys.argv:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"


def obj(name, data, pos=(0, 0, 0)):
    ob = bpy.data.objects.new(name, data)
    s.collection.objects.link(ob)
    ob.location = pos
    return ob


def aim(ob, direction, roll=0):
    ob.rotation_euler = (
        Vector(direction).to_track_quat("-Z", "Y").to_matrix()
        @ Matrix.Rotation(roll, 3, "Z")
    ).to_euler()


cam = s.camera = obj(
    "Scout 02", bpy.data.cameras.new("Passage replay"), (-27, -39, 8.2)
)
aim(cam, Vector((0, 0, 4.2)) - cam.location, -0.11)
cam.data.lens = cam.data.sensor_width / (2 * 2.4 * tan(radians(35) / 2))
cam.data.clip_end = 1800
sun = obj("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 3.6
sun.data.angle = radians(0.533)
sun.data.color = (1, 0.92, 0.82)
aim(sun, (0.645, -0.22, -0.84))

# Complete the opposite half of the rim detailing from the laser close-up.
for ob in list(s.objects):
    if ob.name.split(".")[0] == "Sector" and abs(ob.rotation_euler.x) < pi / 2 - 0.001:
        other = ob.copy()
        s.collection.objects.link(other)
        other.rotation_euler.x += pi
        for child in ob.children_recursive:
            if child.parent == ob:
                part = child.copy()
                s.collection.objects.link(part)
                part.parent = other
                for shoe in child.children:
                    panel = shoe.copy()
                    s.collection.objects.link(panel)
                    panel.parent = part


def surface(name, xyz, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(xyz, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    return obj(name, mesh)


mats = bpy.data.materials
palette = [
    mats[k]
    for k in (
        "Graphite",
        "Titanium",
        "Gasket",
        "Thermal gold",
        "Signal orange",
        "Ivory ceramic",
    )
]
for ob in s.objects:
    if ob.override_library:
        for slot in ob.material_slots:
            if slot.material and slot.material.name.startswith(
                ("Cell A", "Cell B", "Thermal faces", "Heat rejection")
            ):
                original = slot.material.name
                slot.link = "OBJECT"
                slot.material = (
                    palette[5] if original.startswith("Cell") else palette[0]
                )

basis = Matrix.Rotation(pi / 2, 3, "X")
for m, flip, points in json.loads((OUT / "berths.json").read_text()):
    xyz = np.array(points).reshape(-1, 3) @ np.array(basis).T
    tri = np.arange(len(xyz)).reshape(-1, 3)
    surface(
        "Open berth", xyz.tolist(), (tri[:, ::-1] if flip else tri).tolist(), palette[m]
    )


def stone_data(suffix, dtype="f"):
    return np.fromfile(OUT / ("stone." + suffix), dtype=dtype).reshape(-1, 3)


mat = bpy.data.materials.new("Basalt")
mat.use_nodes = True
nodes = mat.node_tree
attr = nodes.nodes.new("ShaderNodeVertexColor")
attr.layer_name = "Minerals"
bsdf = nodes.nodes.get("Principled BSDF")
bsdf.inputs["Roughness"].default_value = 0.89
nodes.links.new(attr.outputs[0], bsdf.inputs["Base Color"])
xyz = stone_data("xyz")
rock = surface("M-17", xyz.tolist(), stone_data("tri", "i").tolist(), mat)
color = rock.data.color_attributes.new(
    name="Minerals", type="FLOAT_COLOR", domain="POINT"
)
color.data.foreach_set(
    "color", np.column_stack((stone_data("rgb") * 1.6, np.ones(len(xyz), "f"))).ravel()
)
rock.scale = (0.67,) * 3
rock.rotation_mode = "QUATERNION"
radius = float(np.linalg.norm(xyz, axis=1).max() * 0.67)
# Bound over the entire path, including between frames.
clearance = (12.08**2 + 5.45**2) ** 0.5 - radius - 9.75
assert clearance > 2
print("M-17 radius bound, minimum clearance", radius, clearance, flush=True)
track = []
for i in range(96):
    t, u = i / 24, i / 95
    rock.location = (-38 + 83 * u, -5.45, 12.08 + 0.67 * u)
    rock.rotation_quaternion = (
        basis
        @ Matrix.Rotation(1.56 * t, 3, "X")
        @ Matrix.Rotation(0.86 * t, 3, "Y")
        @ Matrix.Rotation(0.31, 3, "Z")
    ).to_quaternion()
    if i:
        rock.rotation_quaternion.make_compatible(last)
    last = rock.rotation_quaternion.copy()
    for key in ("location", "rotation_quaternion"):
        rock.keyframe_insert(key, frame=i + 1)
    if i == 0:
        bpy.context.view_layer.update()
    x, y, z = world_to_camera_view(s, cam, rock.location)
    track.append([1440 * x, 600 * (1 - y)])
(OUT / "track.json").write_text(json.dumps(track))


def tube(name, start, end, radius, mat):
    a, b = Vector(start), Vector(end)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=radius, depth=(b - a).length, location=(a + b) / 2
    )
    piece = bpy.context.object
    piece.name = name
    piece.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    piece.data.materials.append(mat)
    return piece


def fixture(name, base, centre, target, start, power, angle):
    base, centre, target = map(Vector, (base, centre, target))
    axis = (target - centre).normalized()
    tube(name + " | bracket", base, centre, 0.072, palette[1])
    tube(
        name + " | hood", centre - axis * 0.17, centre + axis * 0.15, 0.202, palette[0]
    )
    tube(
        name + " | bezel", centre + axis * 0.11, centre + axis * 0.16, 0.21, palette[1]
    )
    face = centre + axis * 0.17
    lens = bpy.data.materials.new(name + " | diffuser")
    lens.use_nodes = True
    p = lens.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (0.05, 0.06, 0.085, 1)
    tint = (0.46, 0.74, 1)
    p.inputs["Emission Color"].default_value = (*tint, 1)
    strength = p.inputs["Emission Strength"]
    aperture = tube(name + " | aperture", face - axis * 0.01, face, 0.17, lens)
    aperture.visible_diffuse = aperture.visible_glossy = aperture.visible_shadow = False
    data = bpy.data.lights.new(name, "SPOT")
    lamp = obj(name, data, face + axis * 0.10)
    aim(lamp, axis)
    data.spot_size = radians(angle)
    data.spot_blend = 0.67
    data.shadow_soft_size = 0.09
    data.color = tint
    assert (cam.location - lamp.location).normalized().dot(axis) < cos(
        data.spot_size / 2
    )
    for f, k in ((1, 0), (start, 0), (start + 3, 1), (96, 1)):
        data.energy = power * k
        data.keyframe_insert("energy", frame=f)
        strength.default_value = 14 * k
        strength.keyframe_insert("default_value", frame=f)


# Hardware remains behind the shield. The first pair looks aft, away from Scout 02.
for sign in (-1, 1):
    fixture(
        "Bow " + str(sign),
        (0.21, sign * 5.85, -1.35),
        (0.7, sign * 5.85, -1.35),
        (6, sign * 1.26, 0.1),
        12,
        6200,
        57,
    )
    # Upper fittings light the habitat seams and the tank shoulders.
    for x in (18.21, 40.8):
        # Keep the forward bracket clear of the winding at 15 degrees.
        theta = radians(9 if x < 40 else 15)
        axis = Vector((0, sign * cos(theta), sin(theta)))
        ring = Vector((x, 0, 0))
        fixture(
            f"Seam {x} {sign}",
            ring + axis * 6.04,
            ring + axis * (8.36 if x > 40 else 7.72),
            ring + Vector((6, 0, 0)) + axis * (7.04 if x > 40 else 5.84),
            21,
            3150,
            48,
        )
    for x, d in ((18.21, 1), (40.8, -1)):
        radial = Vector((0, sign * 0.915, -0.403)).normalized()
        anchor = Vector((x, 0, 0))
        fixture(
            f"Rail {x} {sign}",
            anchor + radial * 6.04,
            anchor + radial * 7.37,
            anchor + Vector((d * 5, 0, 0)) + radial * 5.81,
            21,
            3300,
            25 if d < 0 and sign > 0 else 56,
        )
s.frame_set(1)
folder = OUT / ("proof" if proof else "raw")
folder.mkdir(exist_ok=True)
r.filepath = str(folder) + "/"
if not proof:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "inspection.blend"))
for f in ([1, 25] if proof else range(1, 97)):
    s.frame_set(f)
    r.filepath = str(folder / f"{f:04d}.png")
    bpy.ops.render.render(write_still=True)
