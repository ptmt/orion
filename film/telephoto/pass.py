"""Reshoot the lunar exterior from the positive-Y side of the linked ship."""

from math import pi
from pathlib import Path
import sys
import argparse
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/motion"))
from camera_path import shot, curve

out = ROOT / "renders/voyage18"
(out / "flight").mkdir(exist_ok=True, parents=True)
parser = argparse.ArgumentParser()
parser.add_argument("--proof", nargs="+", type=int)
parser.add_argument("--start", type=int, default=1)
parser.add_argument("--cpu", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
s = bpy.context.scene
s.timeline_markers.clear()
terrain = next(o for o in s.objects if o.name.startswith("Moon"))
terrain.animation_data_clear()
# The mesh extends farther on the north side. Turn that long edge into
# the new view with a proper rotation. Leave the sun and the ship in place.
terrain.rotation_euler.z += pi
assert min(terrain.scale) > 0
assert s.objects["Forward geometric screen"].matrix_world.translation.length < 1


def pose(t):
    # Start aft, pass abeam and clear the bow. Stay on the port side.
    u = curve(t, 0, 0.115, 0.39, 0.82, 0.94, 1)
    pos = curve(
        u,
        (159, 190, 57),
        (128, 143, 45),
        (104, 91, 29),
        (73, 54, 13),
        (17, 76, 15),
        (-44, 139, 39),
        (-88, 181, 58),
    )
    target = curve(
        t,
        (52, 0, -13),
        (65, 0, -7),
        (88, 0, -2),
        (61, 0, -1),
        (16, 0, 1),
        (29, 0, -4),
        (58, 0, -10),
    )
    return pos, target, curve(t, -3, -5, -3, 1, 3, 2), None


cam = shot("Port pass", 1, 202, 38, 0, pose)
fill = bpy.data.lights.new("Highland bounce", "AREA")
fill.energy, fill.size, fill.color = 6800, 38, (0.63, 0.76, 1)
lamp = bpy.data.objects.new(fill.name, fill)
s.collection.objects.link(lamp)
lamp.location = (47, 42, -14)
lamp.rotation_euler = (Vector((53, 0, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
for o in list(s.objects):
    if o.type == "CAMERA" and o != cam:
        bpy.data.objects.remove(o, do_unlink=True)
s.frame_start, s.frame_end = 1, 202
for f in range(1, 203):
    s.frame_set(f)
    p = cam.matrix_world.translation
    right = cam.matrix_world.to_3x3().col[0]
    assert p.y > 0 and right.x < -0.45 and cam.matrix_world.to_3x3().determinant() > 0.999
    terrain.location = 0.99 * p + Vector((273.2 * (f + 23) / 24, 0, 0))
    terrain.keyframe_insert("location", frame=f)
s.frame_set(1)
r = s.render
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 1200, 500
r.image_settings.file_format = "PNG"
r.use_motion_blur = False
r.use_persistent_data = True
s.cycles.samples = 3
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.device = "CPU"
if not args.cpu:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"

r.filepath = str(out / "flight/####")
if args.proof:
    r.resolution_percentage = 60
    s.cycles.samples = 2
    for f in args.proof:
        s.frame_set(f)
        r.filepath = str(out / f"pass-{f}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "flight.blend"), compress=True)
    s.frame_start = args.start
    bpy.ops.render.render(animation=True)
