"""Fixed camera setups on the original sets. All frames are inclusive."""

from pathlib import Path
import sys
import argparse
import bpy
from mathutils import Vector, Matrix
from math import radians

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage17"
sys.path.insert(0, str(ROOT / "film"))
p = argparse.ArgumentParser()
p.add_argument("scene")
p.add_argument("--proof", nargs="+", type=int)
p.add_argument("--start", type=int)
p.add_argument("--end", type=int)
p.add_argument("--save", action="store_true")
p.add_argument("--cpu", action="store_true")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
name = args.scene
source = "voyage15" if name == "boom" else "voyage13"
bpy.ops.wm.open_mainfile(
    filepath=str(ROOT / "renders" / source / (name + ".blend")), load_ui=False, use_scripts=False
)
s = bpy.context.scene
s.timeline_markers.clear()
r = s.render
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 1200, 500
r.use_persistent_data = True
r.use_motion_blur = name in ("contact", "grip", "boom")
r.motion_blur_shutter = 0.36
s.cycles.samples = 4 if name in ("contact", "grip", "bedside") else 3
s.cycles.use_animated_seed = False
s.cycles.use_denoising = True
s.cycles.device = "CPU"
if not args.cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"
bpy.context.preferences.filepaths.save_version = 0


def setup(first, title, pos, aim, lens, stop=0, focus=None):
    data = bpy.data.cameras.new(title)
    cam = bpy.data.objects.new(title, data)
    s.collection.objects.link(cam)
    cam.location = pos
    ray = (Vector(aim) - Vector(pos)).normalized()
    cam.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
    data.clip_start, data.clip_end = 0.009, 35000
    data.lens = lens
    data.dof.use_dof = bool(stop)
    data.dof.aperture_fstop = stop or 11
    data.dof.aperture_blades = 8

    def focus_on(target):
        data.dof.focus_distance = ray.dot(Vector(target) - cam.location)

    focus_on(aim)
    if focus:
        for f, subject in focus:
            focus_on(subject)
            data.dof.keyframe_insert("focus_distance", frame=f)
    s.timeline_markers.new(title, frame=first).camera = cam
    if len(s.timeline_markers) == 1:
        s.camera = cam
    return cam


def boom():
    from ship_library import link_ship

    link_ship(s, ("04", "05", "06", "07"))
    for o in s.objects:
        if not o.override_library:
            continue
        for slot in o.material_slots:
            if slot.material and slot.material.name.split(".")[0] in ("Copper", "Coolant blue"):
                slot.link = "OBJECT"
                slot.material = bpy.data.materials["Graphite"]
    sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.data.energy = 3.0
    sun.rotation_euler = Vector((0.56, -0.56, -0.79)).to_track_quat("-Z", "Y").to_euler()
    bounce = bpy.data.lights.new("Hull return", "AREA")
    bounce.energy, bounce.size, bounce.color = 4800, 26, (0.58, 0.73, 1)
    fill = bpy.data.objects.new(bounce.name, bounce)
    s.collection.objects.link(fill)
    fill.location = (35, -24, 8)
    fill.rotation_euler = Vector((0, 24, -8)).to_track_quat("-Z", "Y").to_euler()
    glint = s.objects["Window glint"]
    glint.location = (-1.3, 2.98, 10.7)
    glint.rotation_euler = (
        (Vector((3.57, 0, 11.68)) - glint.location).to_track_quat("-Z", "Y").to_euler()
    )
    # The screen stays on the left. The head crosses its top edge by itself.
    setup(1, "Bow and spine", (-32, -64, 12), (12, 0, 1.4), 40)
    setup(44, "Clear the lip", (-7.3, -9.6, 10.52), (3.4, 0, 11.02), 47, 3.8)
    setup(
        102,
        "Cover travel",
        (0.8, -1.7, 12.24),
        (3.46, -0.08, 11.67),
        64,
        4,
        [(102, (3.49, 0, 11.68)), (143, (3.49, 0, 11.68)), (156, (3.58, 0, 11.68))],
    )
    setup(169, "The catch", (-1.9, -1.4, 11.96), (3.39, -0.06, 11.65), 70, 4.5)
    setup(192, "Behind the screen", (-21, -5.1, 10.9), (0.7, 0, 10.66), 76, 5.6)
    return [(1, 264)]


def tank():
    setup(1, "Receiving bay", (52, -24.3, 7.25), (70, -6.57, 1.15), 34, 5)
    setup(50, "Serial plate", (64.26, -11.1, 2.26), (67.2, -8.07, 1.99), 52, 6)
    q = Matrix.Rotation(radians(165), 3, "X")

    def cradle(x, y, z):
        return q @ Vector((x, 6.57 + y, z))

    setup(73, "Witness mark", cradle(64.014, -1.517, 0.905), cradle(64.57, -1.473, 0.654), 47, 8)
    return [(1, 144)]


def grip():
    setup(106, "Hand on the rail", (-2.763, -0.142, 1.946), (-2.49, -0.633, 1.811), 26, 6.3)
    return [(111, 135)]


def contact():
    setup(
        1,
        "The distance to the switch",
        (-1.889, 2.424, 1.224),
        (-2.396, 1.559, 1.246),
        29,
        4,
        [(1, (-2.182, 1.536, 1.325))],
    )
    setup(22, "Call switch", (-2.755, 2.27, 1.193), (-2.623, 1.46, 1.153), 47, 6.3)
    setup(56, "Collapse", (-1.691, 2.716, 0.682), (-2.216, 1.78, 0.861), 19, 5.6)
    setup(83, "Deck", (-1.714, 2.495, 0.29), (-2.076, 2.07, 0.27), 26, 5)
    setup(
        109,
        "Signal",
        (-2.425, 2.29, 1.039),
        (-2.592, 1.45, 1.163),
        43,
        4,
        [(109, (-2.625, 1.51, 1.14)), (116, (-2.625, 1.51, 1.14)), (129, (-2.625, 1.44, 1.055))],
    )
    return [(1, 146)]


def bedside():
    setup(
        1,
        "B1 across the pump",
        (-1.512, 1.984, 1.177),
        (-2.01, 2.731, 1.079),
        29,
        3.8,
        [(1, (-2.26, 3.02, 1.02)), (15, (-2.26, 3.02, 1.02)), (32, (-1.834, 2.54, 1.165))],
    )
    s.timeline_markers.new("Weeks", frame=40).camera = s.objects["Weeks"]
    end = s.objects["Sealed delivery line"].data.splines[0].points[-1].co.xyz
    setup(
        109,
        "At the sleeve",
        (-2.192, 2.267, 1.067),
        (-1.937, 2.809, 0.903),
        47,
        4.5,
        [(109, (-1.981, 2.689, 0.91)), (130, (-1.981, 2.689, 0.91)), (152, end)],
    )
    s.timeline_markers.new("Mara sees light", frame=166).camera = s.objects["Mara sees light"]
    return [(1, 39), (109, 165)]


def flight():
    # In the sequence's coasting frame the hull passes at 14 m/s. Its
    # speed relative to the terrain remains 27.32 km/s throughout.
    terrain = next(o for o in s.objects if o.name.startswith("Moon"))
    terrain.animation_data_clear()
    # Face the long side of the terrain patch towards the new camera bank.
    terrain.rotation_euler.z += radians(180)
    light = bpy.data.lights.new("Regolith return", "AREA")
    light.energy, light.size, light.color = 10200, 48, (0.69, 0.79, 1)
    fill = bpy.data.objects.new(light.name, light)
    s.collection.objects.link(fill)
    fill.location = (52, 36, -19)
    fill.rotation_euler = Vector((0, -36, 19)).to_track_quat("-Z", "Y").to_euler()
    moving = [
        o
        for o in s.objects
        if o.parent is None and o.type not in ("CAMERA", "LIGHT") and o != terrain
    ]
    moving.append(fill)
    assert s.objects["Forward geometric screen"] in moving
    for o in moving:
        for f in (1, 202):
            o.delta_location.x = 14 * (101.5 - f) / 24
            o.keyframe_insert("delta_location", index=0, frame=f)
        for ch in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if ch.data_path == "delta_location":
                for k in ch.keyframe_points:
                    k.interpolation = "LINEAR"
    setup(1, "Above the limb", (119, 228, 63), (85, 0, -15), 39)
    setup(88, "Across the tanks", (24, 74, 26), (56, 0, -2), 46)
    setup(137, "On course", (-79, 180, 55), (1, 0, -10), 40)
    for f in range(1, 203):
        s.frame_set(f)
        shift = 14 * (101.5 - f) / 24
        terrain.location = 0.99 * s.camera.location + Vector(
            (273.2 * (f + 23) / 24 + 0.01 * shift, 0, 0)
        )
        terrain.keyframe_insert("location", frame=f)
    return [(1, 202)]


sets = {
    "boom": boom,
    "tank": tank,
    "grip": grip,
    "contact": contact,
    "bedside": bedside,
    "flight": flight,
}
ranges = sets[name]()
for ob in list(s.objects):
    if ob.type == "CAMERA" and ob not in {m.camera for m in s.timeline_markers}:
        bpy.data.objects.remove(ob, do_unlink=True)
out = OUT / name
out.mkdir(exist_ok=True, parents=True)
s.frame_set(s.frame_start)
if args.proof:
    r.resolution_percentage = 60
    s.cycles.samples = 2
    for f in args.proof:
        s.frame_set(f)
        r.filepath = str(OUT / f"{name}-{f}.png")
        bpy.ops.render.render(write_still=True)
else:
    r.filepath = str(out / "####")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    if not args.save:
        for a, b in ranges:
            start = max(a, args.start or a)
            end = min(b, args.end or b)
            if start <= end:
                s.frame_start, s.frame_end = start, end
                s.frame_set(start)
                bpy.ops.render.render(animation=True)
