"""Fresh Cycles photography from the saved Orion sets. Frame numbers are inclusive."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/motion"))
from camera_path import curve, ease, shot

OUT = ROOT / "renders/voyage13"
OUT.mkdir(exist_ok=True, parents=True)
s = bpy.context.scene
r = s.render
r.engine = "CYCLES"
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 1440, 600
r.use_persistent_data = True
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.max_bounces = 3
r.image_settings.file_format = "PNG"
r.motion_blur_shutter = 0.36
s.cycles.samples = 5
args = sys.argv[sys.argv.index("--") + 1 :]
if "--cpu" not in args:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"
else:
    s.cycles.device = "CPU"
bpy.context.preferences.filepaths.save_version = 0
s.timeline_markers.clear()


def flight():
    # Match speed in the local tangent frame. The camera overtakes Orion
    # on the starboard side, briefly riding close to the forward ring.
    terrain = next(o for o in s.objects if o.name.startswith("Moon"))
    terrain.animation_data_clear()

    def pose(t):
        u = curve(t, 0, 0.103, 0.38, 0.84, 0.945, 1)
        p = curve(
            u,
            (139, -172, 51),
            (119, -134, 49),
            (103, -86, 32),
            (75, -48, 14),
            (7, -71, 8),
            (-34, -140, 34),
            (-70, -175, 54),
        )
        look = curve(
            t,
            (65, 0, -8),
            (68, 0, -4),
            (93, 0, 1),
            (57, 0, -1),
            (18, 0, 0),
            (29, 0, -4),
            (52, 0, -11),
        )
        return p, look, curve(t, 7, 9, 7, 3, -3, -1), None

    shot("Highlands", 1, 202, 36, 0, pose)
    # Scale the background about the entrance pupil, never the ship.
    # This preserves lunar parallax at 100 km despite the 1:100 terrain.
    for f in range(1, 203):
        p = Vector(pose((f - 1) / 201)[0])
        terrain.location = 0.99 * p + Vector((273.2 * (f - 1 + 24) / 24, 0, 0))
        terrain.keyframe_insert("location", frame=f)
    r.use_motion_blur = False
    s.view_settings.exposure += 0.4
    return 1, 202


def tank():
    sys.path[:0] = [str(ROOT / "film/motion"), str(ROOT / "film/assembly")]
    from fittings import dress

    dress(s)
    s.cycles.samples = 5
    r.use_motion_blur = True

    def approach(t):
        u = curve(t, 0, 0.23, 0.69, 0.94, 1)
        p = curve(
            u,
            (50, -21.5, 8.5),
            (53, -20, 7.8),
            (56.7, -15.1, 7.5),
            (59.2, -13, 4.2),
            (59.7, -12.1, 3.8),
        )
        look = curve(t, (69, -7.4, 1.3), (72, -7.65, 1.3), (68, -8.6, 2.52), (67.8, -8.52, 2.55))
        return (
            p,
            look,
            curve(t, 4, 4, 1, -3, -3),
            curve(t, (70, -8.2, 2), (66, -9.6, 2), (66, -8, 2)),
        )

    shot("Tandem approach", 1, 49, 34, 4, approach)

    def settle(t):
        u = curve(t, 0, 0.26, 0.81, 1)
        p = curve(
            u,
            (63.3, -11.65, 2.4),
            (63.65, -11.47, 2.31),
            (64.3, -11.04, 2.22),
            (64.58, -10.98, 1.82),
        )
        look = curve(t, (67.28, -8.32, 2.08), (67.2, -8.14, 1.97), (67.2, -7.94, 1.97))
        return p, look, curve(t, -3, -3, -1, 2), look

    shot("Tank mark", 50, 72, 48, 5, settle)
    from mathutils import Matrix
    from math import radians

    def point(p):
        return Matrix.Rotation(radians(165), 3, "X") @ (Vector(p) + Vector((0, 6.57, 0)))

    def dock(t):
        u = 0.15 * t + 0.85 * ease(t * 0.95 + 0.115)
        cam = point(
            curve(
                u,
                (63.59, -1.58, 1.06),
                (63.73, -1.56, 1.05),
                (63.99, -1.49, 0.97),
                (64.054, -1.48, 0.89),
                (64.07, -1.48, 0.845),
            )
        )
        target = point(
            curve(
                t,
                (64.57, -1.43, 0.63),
                (64.57, -1.44, 0.63),
                (64.57, -1.48, 0.65),
                (64.57, -1.49, 0.65),
            )
        )
        return cam, target, curve(t, 5, 4, 2, -1, -1), target

    shot("Inboard saddle", 73, 144, 43, 9, dock)
    for x in (64.81, 78.01):
        data = bpy.data.lights.new("Bay inspection", "AREA")
        data.energy = 12
        data.color = (0.64, 0.8, 1)
        data.size = 0.3
        ob = bpy.data.objects.new(data.name, data)
        s.collection.objects.link(ob)
        ob.location = point((x - 0.91, -1.88, 0.8))
        ob.rotation_euler = (
            (point((x, -1.58, 0.38)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        )
    return 1, 144


def grip():
    def follow(t):
        # The hand drops before the operator follows. Keep the end moving into the cut.
        u = curve(t, 0, 0.03, 0.12, 0.43, 0.81, 1)
        p = curve(
            u,
            (-2.797, -0.125, 2.035),
            (-2.771, -0.17, 2.00),
            (-2.694, -0.163, 1.869),
            (-2.661, -0.147, 1.641),
            (-2.68, -0.122, 1.532),
        )
        look = curve(
            t,
            (-2.49, -0.64, 1.902),
            (-2.49, -0.63, 1.863),
            (-2.495, -0.633, 1.83),
            (-2.49, -0.628, 1.68),
            (-2.49, -0.633, 1.48),
            (-2.495, -0.641, 1.385),
        )
        return p, look, curve(t, -4, -4, -2, 5, 4), look

    shot("Slip", 106, 135, 35, 5.6, follow)
    return 106, 135


def contact():
    # Keep one action and the existing shutter times across the cameras.
    r.resolution_x, r.resolution_y = 1200, 500
    s.cycles.samples = 4

    def reach(t):
        p = curve(
            t,
            (-1.925, 2.29, 1.24),
            (-1.972, 2.31, 1.243),
            (-2.074, 2.33, 1.197),
            (-2.124, 2.273, 1.155),
        )
        look = curve(
            t,
            (-2.356, 1.565, 1.246),
            (-2.386, 1.554, 1.249),
            (-2.462, 1.57, 1.187),
            (-2.485, 1.566, 1.182),
        )
        focus = curve(ease((t - 0.32) / 0.567), (-2.182, 1.536, 1.325), (-2.625, 1.45, 1.17))
        return p, look, curve(t, -3, -3, -0.25, 1), focus

    shot("Sight line", 1, 21, 46, 2, reach)

    def press(t):
        u = 0.15 * t + 0.85 * ease(t * 1.07 + 0.12)
        p = curve(
            u,
            (-2.826, 2.35, 1.118),
            (-2.801, 2.28, 1.145),
            (-2.748, 2.226, 1.22),
            (-2.647, 2.235, 1.207),
        )
        look = curve(
            t,
            (-2.59, 1.48, 1.098),
            (-2.603, 1.451, 1.107),
            (-2.624, 1.452, 1.173),
            (-2.624, 1.452, 1.162),
        )
        return p, look, curve(t, 3, 2, -1, -1), (-2.625, 1.47, 1.15)

    shot("Spring", 22, 55, 43, 6, press)

    def collapse(t):
        u = curve(t, 0, 0.015, 0.05, 0.6, 0.87, 1)
        p = curve(
            u,
            (-1.72, 2.745, 0.709),
            (-1.667, 2.713, 0.714),
            (-1.551, 2.63, 0.61),
            (-1.557, 2.57, 0.428),
            (-1.62, 2.545, 0.395),
        )
        look = curve(
            t,
            (-2.26, 1.74, 1.071),
            (-2.259, 1.744, 1.054),
            (-2.224, 1.773, 0.976),
            (-2.196, 1.855, 0.744),
            (-2.168, 1.947, 0.471),
        )
        return (
            p,
            look,
            curve(t, -1, -1, -2, 5, 7),
            curve(t, (-2.2, 1.87, 1.08), (-2.15, 1.91, 0.92), (-2.15, 2.12, 0.54)),
        )

    shot("Lose balance", 56, 82, 29, 4.5, collapse)

    def brace(t):
        u = 0.1 * t + 0.9 * ease(0.19 + 1.04 * t)
        p = curve(
            u,
            (-1.622, 2.42, 0.373),
            (-1.623, 2.426, 0.338),
            (-1.682, 2.46, 0.281),
            (-1.72, 2.459, 0.285),
        )
        look = curve(u, (-2.08, 1.99, 0.321), (-2.073, 2.058, 0.229), (-2.061, 2.094, 0.25))
        return p, look, curve(u, 4, 3, -0.9, 0), (-2.099, 2.16, 0.283)

    shot("Deck reaction", 83, 108, 26, 5, brace)

    def silence(t):
        # Let the track run down to a stop. A last change in focus picks up the message.
        u = 1 - (1 - t) ** 4
        p = curve(
            u,
            (-2.298, 2.358, 1.067),
            (-2.314, 2.361, 1.044),
            (-2.382, 2.33, 1.018),
            (-2.425, 2.29, 1.039),
        )
        look = curve(u, (-2.536, 1.45, 1.153), (-2.567, 1.45, 1.186), (-2.592, 1.45, 1.163))
        return (
            p,
            look,
            -0.8 + 0.8 * u,
            curve(ease((t - 0.1) / 0.48), (-2.625, 1.51, 1.14), (-2.625, 1.44, 1.055)),
        )

    shot("Left behind", 109, 146, 43, 3.8, silence)
    return 1, 146


def bedside():
    r.resolution_x, r.resolution_y = 1200, 500
    s.cycles.samples = 4

    def rail(t):
        u = curve(t, 0, 0.115, 0.56, 0.967, 1)
        p = curve(
            u,
            (-1.072, 2.229, 1.11),
            (-1.104, 2.122, 1.072),
            (-1.259, 2.004, 1.084),
            (-1.398, 2.018, 1.142),
            (-1.426, 2.044, 1.151),
        )
        look = curve(
            t,
            (-1.926, 2.881, 1.025),
            (-1.984, 2.91, 1.008),
            (-1.882, 2.724, 1.069),
            (-1.831, 2.664, 1.122),
            (-1.835, 2.65, 1.123),
        )
        return (
            p,
            look,
            curve(t, 2, 2, 0, -1, -1),
            curve(ease((t - 0.32) / 0.54), (-2.26, 3.02, 1.02), (-1.834, 2.54, 1.165)),
        )

    shot("Beyond the pump", 1, 39, 36, 3.2, rail)
    s.timeline_markers.new("Weeks", frame=40).camera = s.objects["Weeks"]

    def line(t):
        u = curve(t, 0, 0.23, 0.74, 0.98, 1)
        p = curve(
            u,
            (-2.415, 2.337, 1.198),
            (-2.383, 2.244, 1.154),
            (-2.275, 2.166, 1.032),
            (-2.091, 2.237, 1.015),
            (-2.066, 2.288, 1.04),
        )
        look = curve(
            t,
            (-2.035, 2.718, 0.933),
            (-2.011, 2.735, 0.928),
            (-1.962, 2.812, 0.891),
            (-1.938, 2.833, 0.901),
            (-1.937, 2.831, 0.903),
        )
        focus = curve(
            ease((t - 0.185) / 0.57),
            (-1.997, 2.573, 0.959),
            (-1.981, 2.689, 0.91),
            (-1.902, 2.818, 0.897),
        )
        return p, look, curve(t, 4, 3, 0, -2, -2), focus

    shot("Trace the line", 109, 165, 48, 4.1, line)
    s.timeline_markers.new("Mara sees light", frame=166).camera = s.objects["Mara sees light"]
    return 1, 211


name = args[0]
a, b = globals()[name]()
s.frame_start, s.frame_end = a, b
s.frame_set(a)
folder = OUT / name
folder.mkdir(exist_ok=True)
r.filepath = str(folder / "####")
if "--test" in args:
    r.resolution_percentage = 50
    s.cycles.samples = 1 if "--cpu" in args else 2
    for f in args[args.index("--test") + 1 :]:
        s.frame_set(int(f))
        r.filepath = str(OUT / f"{name}-{f}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    if "--save" not in args:
        start = int(args[args.index("--start") + 1]) if "--start" in args else a
        for first, last in {"bedside": [(1, 39), (109, 165)], "grip": [(111, 135)]}.get(
            name, [(a, b)]
        ):
            if last < start:
                continue
            s.frame_start, s.frame_end = max(start, first), last
            s.frame_set(s.frame_start)
            bpy.ops.render.render(animation=True)
