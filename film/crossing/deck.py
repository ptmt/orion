"""Photograph the outpost, the distant horizon and the near side of the glass."""

from math import radians, tan, sin, cos
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "inserts"), str(HERE.parent / "window")]
from cameras import PANORAMA, LOOKOUT, FIELD, WINDOW, eye
from stage import scene, args, light
from port import build_port

out = HERE.parents[1] / "renders/voyage16"
(out / "rim").mkdir(exist_ok=True, parents=True)
assert args.keep and "Ridge and regolith" in scene.objects
r = scene.render
cam = scene.camera
scene.timeline_markers.clear()
scene.cycles.use_animated_seed = False
scene.cycles.device = "GPU" if args.metal else "CPU"
r.film_transparent = True
r.use_motion_blur = False
r.image_settings.color_mode = "RGBA"
cam.data.clip_start = 0.01
cam.data.dof.use_dof = False
cam.data.shift_x = 0


def point(pos, pitch, field, pan=0):
    cam.location = pos
    cam.rotation_euler = (radians(90 + pitch), 0, -radians(pan))
    cam.data.lens = 18 / tan(radians(field / 2))


def still(name, pos, framing):
    point(pos, *framing)
    r.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


origin = Vector((-1.85, 21, 5.8))
if args.start == 1:
    r.resolution_x, r.resolution_y = 2880, 1200
    if args.proof:
        r.resolution_percentage = 50
    light("Highland rim", (105, 163, 36), (-31, 211, 0), 59000, (0.56, 0.74, 1), 2.6)
    light("Apron edge", (-8, 30, 8), (2, 15, 0.3), 2900, (0.58, 0.78, 1), 0.7)
    still("outpost", (-14, -51, 5.85), PANORAMA)
    still("horizon", origin, LOOKOUT)

for ob in scene.objects:
    if ob != cam:
        ob.hide_render = True
        ob.hide_set(True)
angle = radians(8.5)
axis = Vector((0, cos(angle), sin(angle)))
build_port(origin, angle, axis, 0.89, 0.048)
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = 1008, 420
scene.cycles.samples = 6
scene.cycles.use_denoising = False
cam.name = "Observation deck"
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 120
cam.data.dof.aperture_fstop = 8
scene.timeline_markers.new(cam.name, frame=1).camera = cam
scene.frame_start, scene.frame_end = 1, WINDOW
for i in range(WINDOW):
    pitch, pan, lean = eye(i)
    p = origin + Vector((-0.006 + 0.016 * lean, 0, 0.023 - 0.014 * lean)) + axis * (0.067 * lean)
    point(p, pitch, FIELD, pan)
    for prop in ["location", "rotation_euler"]:
        cam.keyframe_insert(data_path=prop, frame=i + 1)

r.filepath = str(out / "rim/####")
scene.frame_set(1)
if args.proof:
    for frame in args.proof:
        scene.frame_set(frame)
        r.filepath = str(out / f"rim/{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "deck.blend"), compress=True)
    scene.frame_start = args.start
    bpy.ops.render.render(animation=True)
