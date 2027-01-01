"""Render two exterior plates and the moving foreground of the observation port."""

from math import sin, cos, tan, radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "inserts")]
from framing import APRON, RIDGE, FIELD, WINDOW, eye
import stage
from stage import scene, args
from port import build_port

assert args.keep and "Ridge and regolith" in scene.objects
out = HERE.parents[1] / "renders/voyage14"
(out / "rim").mkdir(exist_ok=True, parents=True)
cam = scene.camera
r = scene.render
scene.timeline_markers.clear()
scene.cycles.use_animated_seed = False
scene.cycles.device = "GPU" if args.metal else "CPU"
r.film_transparent = True
r.use_motion_blur = False
r.image_settings.color_mode = "RGBA"
cam.data.clip_start = 0.01
cam.data.dof.use_dof = False


def point(pos, pitch, field, shift=0):
    cam.location = pos
    cam.rotation_euler = (radians(90 + pitch), 0, 0)
    cam.data.lens = 18 / tan(radians(field / 2))
    cam.data.shift_x = shift


def still(name, pos, framing):
    point(pos, *framing)
    r.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)


r.resolution_x, r.resolution_y = 3072, 1728
origin = Vector((-1.85, 21, 5.8))
if args.start == 1 and not args.proof:
    still("court", (0, -9, 2.15), APRON)
    still("ridge", origin, RIDGE)

# Keep the lunar set in the saved file. Only the port is visible in the
# foreground pass. The exterior plates and sky are combined in observe.py.
for ob in scene.objects:
    if ob != cam:
        ob.hide_render = True
        ob.hide_set(True)

angle = radians(19)
axis = Vector((0, cos(angle), sin(angle)))
build_port(origin, angle, axis, 0.50, 0.035)
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 120
cam.data.dof.aperture_fstop = 5.6
cam.name = "Observation deck"
scene.timeline_markers.new(cam.name, frame=1).camera = cam
scene.frame_start, scene.frame_end = 1, WINDOW
for i in range(WINDOW):
    pitch, shift, lean = eye(i)
    pos = origin + Vector((0.026 * (1 - lean), 0, 0.009 * lean)) + axis * (0.054 * lean)
    point(pos, pitch, FIELD, shift)
    for prop in ["location", "rotation_euler"]:
        cam.keyframe_insert(data_path=prop, frame=i + 1)
    cam.data.keyframe_insert(data_path="shift_x", frame=i + 1)

r.resolution_x, r.resolution_y = 864, 360
scene.cycles.samples = 4
scene.cycles.use_denoising = False
r.filepath = str(out / "rim/####")
scene.frame_set(1)
if args.proof:
    for frame in args.proof:
        scene.frame_set(frame)
        r.filepath = str(out / f"rim/{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "window.blend"), compress=True)
    scene.frame_start = args.start
    bpy.ops.render.render(animation=True)
