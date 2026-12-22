"""Build a character shot in the existing Orion-D2-D4 scene, in ship coordinates."""

import argparse
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import galley
import jump
from cutlist import FPS, LENGTHS

parser = argparse.ArgumentParser()
parser.add_argument("shot", choices=("galley", "jump"))
parser.add_argument("--out", type=Path)
parser.add_argument("--frames", nargs="+", type=int)
parser.add_argument("--width", type=int, default=960)
parser.add_argument("--samples", type=int, default=6)
parser.add_argument("--metal", action="store_true")
parser.add_argument("--save", action="store_true")
parser.add_argument("--movie", action="store_true")
parser.add_argument("--tracking", action="store_true", help="shoot the jump in one take")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
if args.tracking and args.shot != "jump":
    parser.error("--tracking requires jump")
take = "tracking" if args.tracking else args.shot
out = (args.out or Path("renders/performance") / take).resolve()
shot = galley if args.shot == "galley" else jump
out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
sc.view_settings.exposure = -1.52
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = LENGTHS[args.shot]
basis = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
origin = (29.3, 0, 0) if shot == galley else (38.3, 2.2, 0)
deck = Matrix.Translation(origin) @ basis.to_4x4()


def place(p):
    return deck @ Vector(p)


def light(name, origin, target, power, size, rgb):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.energy, lamp.size, lamp.color = power, size, rgb
    ob = bpy.data.objects.new(name, lamp)
    sc.collection.objects.link(ob)
    ob.location = place(origin)
    ob.rotation_euler = (place(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
    return ob


mara = shot.setup(sc, deck, light)
if args.tracking:
    jump.tracking_lights(light)
cam = sc.camera
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 5.6
cam.rotation_mode = "QUATERNION"


def camera(frame, t):
    eye, target, focus, lens = jump.tracking(t) if args.tracking else shot.view(t)
    cam.location = place(eye)
    look = (place(target) - cam.location).normalized()
    right = look.cross(Vector((-1, 0, 0))).normalized()
    cam.rotation_quaternion = Matrix((right, right.cross(look), -look)).transposed().to_quaternion()
    cam.data.lens = lens
    cam.data.dof.focus_distance = (place(focus) - cam.location).length
    for prop in ("location", "rotation_quaternion"):
        cam.keyframe_insert(prop, frame=frame)
    cam.data.keyframe_insert("lens", frame=frame)
    cam.data.dof.keyframe_insert("focus_distance", frame=frame)


for f, name in ([(1, "Shaft")] if args.tracking else shot.CUTS):
    sc.timeline_markers.new(name, frame=f)
for frame in range(1, sc.frame_end + 1):
    t = (frame - 1) / FPS
    shot.pose(mara, frame, t)
    camera(frame, t)
sc.render.engine = "CYCLES"
if args.metal:
    devices = bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type = "METAL"
    devices.refresh_devices()
    for device in devices.devices:
        device.use = device.type == "METAL"
    sc.cycles.device = "GPU"
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.use_persistent_data = True
sc.render.resolution_x = args.width
sc.render.resolution_y = round(args.width / 2.4)
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.filepath = str(out / "frames") + "/"
sc.frame_set(1)
if args.save:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / ("Mara-" + take + ".blend")), compress=True)
if args.movie:
    bpy.ops.render.render(animation=True)
for f in args.frames or []:
    sc.frame_set(f)
    sc.render.filepath = str(out / f"look-{f:03}.png")
    bpy.ops.render.render(write_still=True)
