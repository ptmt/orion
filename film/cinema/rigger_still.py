"""One still in the orbital yard. Run in Blender with --factory-startup."""

import argparse
import sys
from math import cos, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / "assembly", HERE.parent / "draft", HERE.parent / "performance"):
    sys.path.insert(0, str(folder))

from closeup import Build, boom, finishes, handler, label
from detail import weather
from people import Rigger
from eva import dress
from space import footing, stance
from yard import Yard, bearing, seat

OUT = HERE.parents[1] / "renders/cinema/rigger-still"


def suit(body, k):
    """Fittings in the suit's bind pose, in metres."""
    f = finishes(k)
    shell, rubber, metal, tape, foil = (Build() for _ in range(5))
    # Outer sunshade bearing, locking pins and work light shrouds.
    for side in (-1, 1):

        def axle(y, z, start, end, radius, part, sides=32):
            part.rod((side * start, y, z), (side * end, y, z), radius, sides)

        axle(-0.02, 0.665, 0.132, 0.161, 0.040, rubber)
        axle(-0.02, 0.665, 0.161, 0.164, 0.038, metal)
        axle(-0.02, 0.665, 0.164, 0.169, 0.035, shell)
        axle(-0.02, 0.665, 0.169, 0.172, 0.019, rubber)
        axle(-0.02, 0.665, 0.172, 0.174, 0.016, metal)
        axle(-0.02, 0.665, 0.174, 0.176, 0.008, rubber, 6)
        for i in range(8):
            a = i * tau / 8
            axle(-0.02 + 0.028 * cos(a), 0.665 + 0.028 * sin(a), 0.169, 0.171, 0.0025, rubber, 8)
        x = 0.145 * side
        shell.box((x, -0.02, 0.753), (0.046, 0.066, 0.056))
        # Lamp bracket and strain relief on the power lead.
        rubber.box((0.145 * side, -0.02, 0.721), (0.042, 0.07, 0.012))
        for y in (-0.045, 0.005):
            for z in (0.734, 0.772):
                axle(y, z, 0.168, 0.17, 0.0023, metal, 8)
        metal.rod((x, 0.123, 0.566), (x, 0.134, 0.566), 0.013, 10)
        rubber.rod((x, 0.114, 0.566), (x, 0.123, 0.566), 0.009)
        for i in range(6):
            rubber.box((side * 0.168, -0.035 + i * 0.006, 0.754), (0.002, 0.003, 0.025))
        metal.lathe(
            (x, -0.053, 0.75), (x, -0.07, 0.75), ((0, 0.022), (0.95, 0.022), (1, 0.020), (1, 0.016), (0, 0.016)), 32
        )
        rubber.cable(
            [(x, 0.012, 0.748), (x, 0.062, 0.733), (x, 0.081, 0.636), (x, 0.1, 0.566), (x, 0.145, 0.566)], 0.006
        )
        # Life support service panels, latches, labels and recessed vents.
        for z, h in ((0.219, 0.118), (0.397, 0.207), (0.56, 0.084)):
            rubber.box((0.18 * side, 0.225, z), (0.008, 0.149, h))
            shell.box((0.186 * side, 0.225, z), (0.008, 0.144, h - 0.006))
            for y in (0.166, 0.283):
                for dz in (-1, 1):
                    axle(y, z + dz * (h / 2 - 0.015), 0.188, 0.191, 0.004, metal, 8)
        tape.box((0.191 * side, 0.225, 0.553), (0.003, 0.142, 0.024))
        foil.box((0.191 * side, 0.197, 0.44), (0.004, 0.048, 0.067))
        for j in range(10):
            rubber.box((0.191 * side, 0.201, 0.322 + j * 0.007), (0.004, 0.066, 0.004))
        for j in range(2):
            z = 0.196 + 0.05 * j
            axle(0.2, z, 0.186, 0.198, 0.021, metal, 8)
            axle(0.2, z, 0.198, 0.21, 0.016, rubber)
            rubber.cable(
                [
                    (0.21 * side, 0.2, z),
                    (0.245 * side, 0.151, z - 0.03),
                    (0.211 * side, 0.012, z - 0.067),
                    (0.16 * side, -0.087, z - 0.03),
                ],
                0.011,
            )
        for z in (0.21, 0.46, 0.566):
            metal.box((0.2 * side, 0.25, z), (0.022, 0.032, 0.021))
    # Chest console and harness.
    for side in (-1, 1):
        x = side * 0.093
        rubber.cable([(x, -0.166, 0.364), (x, -0.148, 0.394), (x, -0.13, 0.451), (x, -0.08, 0.511)], 0.015)
        metal.box((x, -0.151, 0.406), (0.036, 0.016, 0.023))
        tape.box((x, -0.16, 0.406), (0.026, 0.003, 0.012))
        for z in (0.285, 0.375):
            metal.rod((x, -0.21, z), (x, -0.216, z), 0.004, 8)
    rubber.box((0, -0.149, 0.447), (0.14, 0.016, 0.053))
    shell.box((0, -0.16, 0.447), (0.134, 0.009, 0.047))
    rubber.box((0, -0.214, 0.352), (0.177, 0.008, 0.043))
    for j in range(4):
        x = -0.07 + 0.045 * j
        metal.rod((x, -0.215, 0.35), (x, -0.219, 0.35), 0.015, 24)
        (tape if j == 0 else shell).box((x, -0.227, 0.354), (0.003, 0.003, 0.011))
    indicators = Build()
    for j in range(8):
        (indicators if j < 5 else metal).box((-0.052 + j * 0.014, -0.22, 0.30), (0.010, 0.003, 0.004))
    body.part(indicators, "Oxygen bar", k.mat((0.08, 0.85, 0.72), glow=3.0), "spine01")
    for j in range(6):
        rubber.box((-0.106, -0.18, 0.335 + 0.006 * j), (0.003, 0.033, 0.003))
    for name, pos, size in (("ORION", (0, -0.166, 0.447), 0.031), ("EVA   02", (0.04, -0.216, 0.322), 0.010)):
        text = bpy.data.curves.new(name, "FONT")
        text.body, text.size, text.align_x, text.align_y = name, size, "CENTER", "CENTER"
        text.materials.append(f["rubber"])
        ob = body.add(name, text)
        ob.location, ob.rotation_euler.x = pos, radians(90)
        body.bind(ob, "spine01")
    # Collar and rubber pressure seals.
    for z, r in ((0.511, 0.145), (0.526, 0.144), (0.556, 0.144)):
        rubber.rod((0, -0.04, z), (0, -0.04, z + 0.006), r, 72)
    for i in range(24):
        d = Vector((cos(i * tau / 24), sin(i * tau / 24), 0))
        p = Vector((0, -0.04, 0.542))
        metal.rod(p + d * 0.137, p + d * 0.146, 0.005, 8)
    for b, m in ((shell, "shell"), (rubber, "rubber"), (metal, "alloy"), (tape, "mark"), (foil, "foil")):
        body.part(b, "EVA " + m, f[m], "spine01", 0.0015 if b is shell else 0)

    # Retain the gesture from the original close-up.
    joints = body.joints
    d = joints["finger3-1.L"] - joints["wrist.L"]
    normal = d.cross(joints["finger5-1.L"] - joints["finger2-1.L"]).normalized()
    for i, angle in enumerate((-0.25, -0.038, 0.14, 0.37), 2):
        bone = body.rig.pose.bones[f"finger{i}-1.L"]
        bone.rotation_quaternion = bone.rotation_quaternion @ Matrix.Rotation(angle, 3, normal).to_quaternion()


def build():
    k = Yard((1, -0.54, -0.04))
    k.dock()
    fill = k.sun((-0.38, -0.65, 0.80), 1.6, 1.45)
    fill.data.color = (0.23, 0.56, 1.0)
    fill.visible_glossy = False
    bpy.data.objects["Sun.001"].data.energy = 0.55
    bpy.data.objects["Sun.001"].data.color = (0.25, 0.54, 1.0)
    bpy.data.objects["Sun"].data.energy = 8.0
    k.cradles(set(range(1, 13)) - {6})
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    carrier = k.group("Tank 06B lift")
    k.tanks[6].parent = carrier
    weather(k)
    boom(k)
    label(k, 6, "B", 66.5, 0.14, 0.42)
    delta = Vector((0, cos(bearing(6)), sin(bearing(6)))) * 0.68
    carrier.location = delta
    for x in (65.25, 68.3):
        tug = k.group("Tug", seat(6) + delta)
        tug.rotation_euler.x = bearing(6)
        handler(k, k.group("Tug body", (x, 4.64, 0), tug))

    body = Rigger()
    p, up = footing(5, 63.75, 163, 0.13)
    along = Vector((1, 0, 0))
    right = along.cross(up)
    turn = stance(up, right - 0.93 * along)
    body.act(
        1,
        spine=0.11,
        twist=-0.08,
        legs=((0.18, 0.34), (0.05, 0.22)),
        wrists=[(0.16, -0.355, 0.16), (-0.13, -0.11, -0.38)],
        poles=[(1, 0.4, -0.6), (-1, 0.3, -0.75)],
        aims=[((-0.2, -0.35, 1), (0.25, 0.97, 0)), ((0, -0.50, -1), (0, 1, 0))],
        curl=0.12,
    )
    # The shared pose solver keys its result. Keep the pose and discard its action.
    body.rig.animation_data_clear()
    suit(body, k)
    body.rig.location = p + up * body.rig.location.z
    body.rig.rotation_euler = turn.to_euler()
    bpy.context.view_layer.update()
    center = next(o.matrix_world.translation for o in body.col.objects if o.name == "Crew Visor")
    dress(body, k)
    # Keep the boots on the tank even when inspecting the scene outside the crop.
    anchor = Build()
    anchor.box(p - 0.02 * up, (0.62, 0.04, 0.57), Matrix.Rotation(radians(163), 3, "X"))
    for side in (-1, 1):
        a = p + along * (0.22 * side)
        anchor.rod(a - 0.2 * up, a, 0.032, 16)
    anchor.make(k, "Boot platform", k.finish["alloy"], bevel=0.005)

    # Dock work light.
    light = bpy.data.lights.new("Dock strip", "AREA")
    light.shape = "RECTANGLE"
    light.size, light.size_y = 0.85, 0.14
    light.energy, light.color = 54, (1.0, 0.92, 0.83)
    strip = k.add(bpy.data.objects.new(light.name, light))
    strip.location = center + up * 1.5 + right * 1.1 - along * 0.3
    strip.rotation_euler = (strip.location - center).to_track_quat("Z", "Y").to_euler()
    return k, center, up, right


def camera(k, center, up, right, dist, offset, height, roll):
    eye = center + Vector((-dist, 0, 0)) + offset * right + height * up
    aim = center + dist * (0.10 * right - 0.032 * up)
    back = (eye - aim).normalized()
    x = up.cross(back).normalized()
    k.cam.matrix_world = Matrix((x, back.cross(x), back)).transposed().to_4x4() @ Matrix.Rotation(radians(roll), 4, "Z")
    k.cam.location = eye
    k.lens(65)
    k.cam.data.dof.aperture_blades = 9
    dof = k.cam.data.dof
    dof.use_dof, dof.aperture_fstop = True, 2.45
    dof.focus_distance = (eye - center).dot(back) - 0.04
    bpy.context.view_layer.update()
    post = Build()
    post.rod((-0.48, -0.32, -1.05), (-0.19, 0.29, -1.05), 0.062, 32)
    post.rod((-0.40, -0.32, -1.05), (-0.11, 0.29, -1.05), 0.018, 24)
    post.rod((-0.28, -0.17, -1.05), (0.4, -0.101, -1.05), 0.026, 32)
    rail = post.make(k, "Service rail", k.finish["frame"])
    rail.matrix_world = k.cam.matrix_world.copy()
    rail.visible_shadow = False


def optics(scene):
    tree = bpy.data.node_groups.new("EVA optics", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    source = tree.nodes.new("CompositorNodeRLayers")
    source.location.x = -320
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.inputs["Type"].default_value = "Fog Glow"
    glow.inputs["Quality"].default_value = "High"
    glow.inputs["Threshold"].default_value = 0.8
    glow.inputs["Strength"].default_value = 0.26
    glow.inputs["Size"].default_value = 0.36
    output = tree.nodes.new("NodeGroupOutput")
    output.location.x = 320
    tree.links.new(source.outputs["Image"], glow.inputs["Image"])
    tree.links.new(glow.outputs["Image"], output.inputs["Image"])


def render():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="Write preview.png only")
    parser.add_argument("--width", type=int, default=2880)
    parser.add_argument("--samples", type=int, default=128)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    OUT.mkdir(exist_ok=True, parents=True)
    k, center, up, right = build()
    s, r = k.s, k.s.render
    s.frame_start = s.frame_end = 1
    r.engine = "CYCLES"
    if sys.platform == "darwin":
        devices = bpy.context.preferences.addons["cycles"].preferences
        devices.compute_device_type = "METAL"
        devices.get_devices()
        for d in devices.devices:
            d.use = d.type == "METAL"
        if any(d.use for d in devices.devices):
            s.cycles.device = "GPU"
    s.cycles.samples, s.cycles.use_denoising = args.samples, True
    s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 6, 24
    s.cycles.sample_clamp_indirect = 8
    r.use_motion_blur = False
    r.resolution_x, r.resolution_y = args.width, round(args.width / 2.4)
    r.resolution_percentage = 100
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s.view_settings.exposure = -1.22
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    optics(s)
    camera(k, center, up, right, 3.9, -0.67, -0.10, -6)
    r.filepath = str(OUT / "Orion-rigger.png")
    if args.preview:
        r.filepath = str(OUT / "preview.png")
        bpy.ops.render.render(write_still=True)
        return
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = k.cam
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.region_3d.view_perspective = "CAMERA"
            view.region_3d.view_camera_zoom = 16
            view.shading.color_type = "MATERIAL"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Orion-rigger.blend"), compress=True)
    bpy.ops.render.render(write_still=True)
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_depth = "16"
    r.image_settings.exr_codec = "ZIP"
    bpy.data.images["Render Result"].save_render(str(OUT / "Orion-rigger.exr"), scene=s)


if __name__ == "__main__":
    render()
