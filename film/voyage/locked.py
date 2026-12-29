"""Reshoot the saved sets. Each lens is fixed in the coordinate system of its set."""

from pathlib import Path
import bpy, sys
from mathutils import Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "renders/voyage4"
OUT.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1 :]
stage = Path(bpy.data.filepath).stem
if stage == "moon" and "--wide" in args:
    OUT = HERE.parents[1] / "renders/voyage6"
    OUT.mkdir(exist_ok=True, parents=True)
preview = "--test" in args
s = scene.render
s.use_persistent_data = True
s.resolution_x, s.resolution_y = (720, 300) if preview else (1152, 480)
s.resolution_percentage = 100
s.image_settings.file_format = "PNG"
scene.cycles.samples = 3 if preview else 6
if "--metal" in args:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    scene.cycles.device = "GPU"
else:
    scene.cycles.device = "CPU"
views = []


def fix(name, first, n, old=None, ref=1, eye=None, target=None, mm=38, stop=None):
    if old:
        scene.frame_set(ref)
        base = bpy.data.objects[old]
        lens = base.data.copy()
        lens.animation_data_clear()
        transform = base.matrix_world.copy()
    else:
        lens = bpy.data.cameras.new(name)
        lens.lens = mm
        lens.clip_start = 0.016
        lens.clip_end = 5e6
    cam = bpy.data.objects.new(name + "_stand", lens)
    scene.collection.objects.link(cam)
    if old:
        cam.matrix_world = transform
    else:
        cam.location = eye
        ray = Vector(target) - Vector(eye)
        cam.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
        if stop:
            lens.dof.use_dof = True
            lens.dof.focus_distance = ray.length
            lens.dof.aperture_fstop = stop
    views.append((name, cam, first, n))


if stage == "factory":
    fix("bolt", 8, 62, "socket", 35)
    fix("wave", 142, 52, eye=(-10.8, -1.23, 1.31), target=(-6.2, 0.42, 1.484), mm=50, stop=3.2)
elif stage == "orbit":
    fix("clamp", 51, 62, "tender", 75)
elif stage == "moon":
    fix("pass", 28, 84, "limb", 54)
    if "--wide" in args:
        # Back the co-moving observer away from the hull, maintaining the
        # original axis, roll and angle of view over the lunar surface.
        stand = views[-1][1]
        center = Vector((50, 0, -3))
        stand.location = center + 1.24 * (stand.location - center)
elif stage == "transfer":
    fix("valve", 1, 42, "line", 118)
    # The latches illuminate in sequence from the tanker to the ship.
    for j, y in enumerate((-19.51, -17, -10, -7.13)):
        z = -4 + 0.068 * (y + 19.51)
        lamp = bpy.data.lights.new("Latch", "POINT")
        lamp.color = (0.11, 0.75, 1)
        lamp.shadow_soft_size = 0.28
        obj = bpy.data.objects.new("Manifold", lamp)
        scene.collection.objects.link(obj)
        obj.location = (66.5, y, z + 1.08)
        for t, power in [(0, 2), (4, 360), (9, 14)]:
            lamp.energy = power
            lamp.keyframe_insert("energy", frame=1 + j * 9 + t)
elif stage == "cruise":
    if not preview:
        scene.cycles.samples = 4
    # A stationary observer in a nearby coasting frame. Keep the sky fixed;
    # after cutoff Orion recedes relative to the observer at 110 m/s.
    anchor = bpy.data.objects.new("Coasting ship", None)
    for obj in list(scene.objects):
        if not obj.parent and obj.type != "CAMERA" and not obj.name.startswith("Stars"):
            obj.parent = anchor
    scene.collection.objects.link(anchor)
    fix("depart", 1, 132, eye=(178, -76, 16), target=(18, 2, -5), mm=32)
    for i in range(132):
        anchor.location.x = -110 * i / 24
        anchor.keyframe_insert("location", frame=i + 1)
for name, cam, first, count in views:
    if name not in args and "--all" not in args:
        continue
    scene.camera = cam
    scene.frame_set(first)
    scene.frame_start = first
    scene.frame_end = first + count - 1
    if not preview:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    loc = OUT / ("test" if preview else "frames") / name
    loc.mkdir(exist_ok=True, parents=True)
    for f in ([first, first + count // 2, first + count - 1] if preview else range(first, first + count)):
        path = loc / f"{f:04d}.png"
        if path.exists() and not preview and "--refresh" not in args:
            continue
        scene.frame_set(f)
        s.filepath = str(path)
        bpy.ops.render.render(write_still=True)
