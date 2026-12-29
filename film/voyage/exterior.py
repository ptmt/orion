"""Additional synchronized coverage on the existing, animated Blender sets."""

import argparse
import sys
from pathlib import Path
from math import cos, sin, tau

import bpy
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "renders/voyage"
sys.path[:0] = [str(HERE), str(HERE.parent / "assembly")]
from closeup import Build, paint
from yard import Yard, ease


def torque(k):
    """The socket runs down a sector bolt, then backs off along its own axis."""
    y, z = 3.13, 11.35
    angle = -tau / 4 + 0.16 / y
    axis = Vector((5.889, y * cos(angle), z + y * sin(angle)))
    tool = k.group("Torque carriage", axis)
    shaft = k.group("Drive", parent=tool)
    head = k.group("Fastener", axis)
    steel = paint(k, (0.38, 0.39, 0.41), 0.89, 0.26, 0.24, 8)
    navy = paint(k, (0.025, 0.035, 0.045), 0.48, 0.42, 0.4, 9)
    gold = paint(k, (0.81, 0.24, 0.017), 0.36, 0.34, 0.27, 8)
    light = k.mat((0.29, 0.72, 1), glow=5)
    alloy, boot, shell, stripe, nut, socket = [Build() for _ in range(6)]

    def turn(b, a, end, r, sides=48):
        b.rod((a, 0, 0), (end, 0, 0), r, sides)

    turn(nut, -0.017, 0, 0.026, 6)
    turn(socket, -0.14, -0.016, 0.031, 12)
    turn(socket, -0.054, -0.008, 0.038, 12)
    turn(socket, -0.12, -0.109, 0.035)
    stripe.box((-0.078, 0, 0.031), (0.043, 0.008, 0.002))
    turn(boot, -0.195, -0.131, 0.056)
    turn(alloy, -0.22, -0.18, 0.075)
    turn(shell, -0.47, -0.216, 0.081)
    turn(boot, -0.58, -0.46, 0.085)
    for i in range(7):
        x = -0.445 + i * 0.011
        turn(boot, x, x + 0.005, 0.083)
    for i in range(12):
        a = i * tau / 12
        pos = (cos(a) * 0.065, sin(a) * 0.065)
        alloy.rod((-0.18, *pos), (-0.173, *pos), 0.005, 6)
    for s in (-1, 1):
        boot.cable(
            [
                (-0.42, 0, 0.064 * s),
                (-0.48, 0.013, 0.126 * s),
                (-0.65, 0.03, 0.13 * s),
                (-0.98, 0.1, 0.23 * s),
            ],
            0.013,
        )
        alloy.rod((-0.64, 0, 0.138 * s), (-1.35, 0, 0.138 * s), 0.026)
    shell.box((-0.618, 0, 0), (0.077, 0.16, 0.34))
    for part, name, mat, parent in [
        (nut, "Hex head", steel, head),
        (socket, "Socket", steel, shaft),
        (stripe, "Rotation index", gold, shaft),
        (alloy, "Guide rods", steel, tool),
        (shell, "Motor housing", gold, tool),
        (boot, "Boot and hoses", navy, tool),
    ]:
        part.make(k, name, mat, parent, 0.0009)
    ring = Build()
    turn(ring, -0.164, -0.159, 0.057)
    ring.make(k, "Work LED", light, tool)
    for f in range(1, 73):
        head.rotation_euler.x = shaft.rotation_euler.x = 6.8 * ease((f - 5) / 35)
        tool.location = axis - Vector((0.006 * (1 - ease(f / 12)) + 0.235 * ease((f - 44) / 25), 0, 0))
        for obj in (head, shaft):
            obj.keyframe_insert("rotation_euler", frame=f)
        tool.keyframe_insert("location", frame=f)
    for loc, power, color in [
        ((-0.2, -0.25, 0.36), 8, (0.56, 0.74, 1)),
        ((-0.12, 0.31, 0.14), 4, (1, 0.68, 0.39)),
    ]:
        lamp = bpy.data.lights.new("Task light", "AREA")
        lamp.energy, lamp.color, lamp.size = power, color, 0.24
        ob = k.add(bpy.data.objects.new(lamp.name, lamp))
        ob.location = axis + Vector(loc)
        ob.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return axis


def camera(k, name, start, length, mm, eye, finish, aim, target, roll=0, stop=None):
    data = bpy.data.cameras.new(name)
    cam = k.add(bpy.data.objects.new(name, data))
    data.lens, data.clip_start, data.clip_end = mm, 0.018, 5e6
    if stop:
        data.dof.use_dof, data.dof.aperture_fstop = True, stop
    cam.rotation_mode = "QUATERNION"
    for i in range(length):
        f = start + i
        u = i / (length - 1)
        cam.location = Vector(eye).lerp(finish, u)
        direction = Vector(aim).lerp(target, u) - cam.location
        cam.rotation_quaternion = direction.to_track_quat("-Z", "Y")
        cam.rotation_quaternion @= Quaternion((0, 0, 1), roll)
        for key in ("location", "rotation_quaternion"):
            cam.keyframe_insert(key, frame=f)
        if stop:
            data.dof.focus_distance = direction.length
            data.dof.keyframe_insert("focus_distance", frame=f)
    return cam, range(start, start + length)


def factory(k):
    a = torque(k)

    def p(x, y, z):
        return a + Vector((x, y, z))

    return [
        camera(
            k,
            "socket",
            1,
            72,
            52,
            p(-0.49, -0.53, 0.145),
            p(-0.36, -0.61, 0.045),
            p(-0.129, 0, 0),
            p(-0.14, 0, 0),
            -0.13,
            11,
        ),
        camera(
            k,
            "gantry",
            1,
            72,
            35,
            p(-0.81, 0.92, 0.6),
            p(-0.72, 0.79, 0.78),
            p(-0.31, 0, 0),
            p(-0.21, 0, 0),
            0.24,
        ),
    ]


def orbit(k):
    return [
        camera(
            k,
            "saddle",
            1,
            120,
            38,
            (63, -11.7, 3.8),
            (63.6, -11.4, 3.25),
            (67.8, -8.25, 2.38),
            (68.5, -8.05, 1.95),
            0.12,
        ),
        camera(
            k,
            "tender",
            1,
            120,
            32,
            (82, -15, 6),
            (79, -14.5, 4.7),
            (71, -7.7, 2.15),
            (70, -7.7, 2),
            -0.17,
        ),
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["factory", "orbit", "moon", "cruise", "transfer", "station"])
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--samples", type=int, default=6)
    parser.add_argument("--span", type=int, nargs=2)
    parser.add_argument("--frames", type=int, nargs="+")
    parser.add_argument("--cameras", nargs="+")
    parser.add_argument("--metal", action="store_true")
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    k = Yard.__new__(Yard)
    k.s = scene
    global OUT
    if args.stage in ("transfer", "station"):
        OUT = ROOT / "renders/voyage2"
        import importlib

        k, views = importlib.import_module(args.stage).make(camera)
        scene = k.s
        scene.render.fps = 24
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    elif args.stage in ("factory", "orbit"):
        views = (factory if args.stage == "factory" else orbit)(k)
    else:
        from flight import cameras

        views = cameras(k, camera, args.stage)
    r = scene.render
    r.engine = "CYCLES"
    r.use_motion_blur = False
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = args.width, round(args.width / 4.8) * 2, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    r.image_settings.compression = 12
    c = scene.cycles
    c.samples, c.max_bounces, c.use_denoising = args.samples, 3, True
    c.use_animated_seed = False
    c.device = "CPU"
    if args.metal:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        c.device = "GPU"
    scene.camera = views[0][0]
    scene.frame_start, scene.frame_end = views[0][1].start, views[0][1].stop - 1
    scene.frame_set(scene.frame_start)
    OUT.mkdir(exist_ok=True, parents=True)
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (args.stage + ".blend")), compress=True)
    for cam, frames in views:
        if args.cameras and cam.name not in args.cameras:
            continue
        scene.camera = cam
        dest = OUT / ("proofs" if args.frames else "frames") / cam.name
        dest.mkdir(exist_ok=True, parents=True)
        for f in args.frames or frames:
            if args.span and not args.span[0] <= f <= args.span[1]:
                continue
            path = dest / f"{f:04d}.png"
            if not args.frames and not args.refresh and path.exists():
                continue
            scene.frame_set(f)
            r.filepath = str(path)
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
