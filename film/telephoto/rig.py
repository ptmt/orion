"""Save and verify the selected prime in the original hull coordinate system."""

from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).parent))
from lens import W, H, LENS, SENSOR, STOP, COUNT, SHUTTER, FPS, OUT, shot, LENGTH

s = bpy.context.scene
cam = s.camera
s.timeline_markers.clear()
cam.name = "Lunar tripod"
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.rotation_mode = "QUATERNION"
cam.data.type = "PERSP"
cam.data.sensor_fit = "HORIZONTAL"
cam.data.lens = LENS
cam.data.sensor_width = SENSOR
cam.data.clip_start, cam.data.clip_end = 1, 300000
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = STOP
cam.data.dof.aperture_blades = 9
s.timeline_markers.new(f"{LENS:g} mm", frame=1).camera = cam
s.frame_start, s.frame_end = 1, COUNT
s.render.fps = FPS
s.render.motion_blur_shutter = SHUTTER * FPS
s.render.resolution_x, s.render.resolution_y = W, H
s.render.resolution_percentage = 100
s.render.filepath = str(OUT / "sensor/####")
prev = None
for i in range(1, COUNT + 1):
    p = shot(i)
    location = np.array([57.5, 0, 0]) - p["metres"] * (p["body"] @ p["ray"])
    rotation = Matrix(p["body"] @ p["view"].T).to_quaternion()
    if prev is not None and prev.dot(rotation) < 0:
        rotation.negate()
    prev = rotation.copy()
    cam.location = location
    cam.rotation_quaternion = rotation
    cam.data.dof.focus_distance = p["focus"]
    cam.keyframe_insert("location", frame=i)
    cam.keyframe_insert("rotation_quaternion", frame=i)
    cam.data.dof.keyframe_insert("focus_distance", frame=i)

error = 0.0
for i in range(1, COUNT + 1):
    s.frame_set(i)
    assert cam.matrix_world.to_3x3().determinant() > 0.999
    assert cam.data.lens == LENS and cam.data.sensor_width == SENSOR
    p = shot(i)
    for name, x in [("bow", 0), ("centre", 57.5), ("engine", LENGTH * 1000)]:
        q = world_to_camera_view(s, cam, Vector((x, 0, 0)))
        error = max(error, np.linalg.norm(p[name] - np.array([W * q.x, H * (1 - q.y)])))
print("Maximum error in sensor pixels", error)
assert error < 0.04
s.frame_set(144)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "prime.blend"), compress=True)
