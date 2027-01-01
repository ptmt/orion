"""Evaluate Scout 02 with a separate narrow field of view at the same station."""

from pathlib import Path
import bpy
import sys
from mathutils import Vector

out = Path(__file__).resolve().parents[2] / "renders/voyage19"
bpy.ops.wm.open_mainfile(
    filepath=str(out / "inspection.blend"), load_ui=False, use_scripts=False
)
s = bpy.context.scene
wide = s.camera
cam = wide.copy()
cam.data = wide.data.copy()
cam.name = "Scout 02 | Inspection optic"
s.collection.objects.link(cam)
s.camera = cam
cam.data.lens = 165
cam.data.sensor_width = 36
cam.rotation_euler = (
    (Vector((21.8, -5.82, -0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
s.cycles.samples = 16
s.cycles.device = "CPU"
if "--cpu" not in sys.argv:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"

s.frame_set(25)
direction = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
hit, point, _, _, target, _ = s.ray_cast(
    bpy.context.evaluated_depsgraph_get(), cam.location, direction
)
assert hit
d = (point - cam.location).length
for lens in [wide.data, cam.data]:
    depth = -(wide.matrix_world.inverted() @ point).z if lens == wide.data else d
    print(
        target.name,
        lens.lens,
        "mm, depth",
        depth,
        "m, projected mm/pixel",
        1000 * depth * lens.sensor_width / (s.render.resolution_x * lens.lens),
    )
for frame in (10, 28):
    s.frame_set(frame)
    s.render.filepath = str(out / f"optic-{frame}.png")
    bpy.ops.render.render(write_still=True)
