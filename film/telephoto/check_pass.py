"""Verify the stored port camera, ship orientation and ground motion in Blender."""

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

s = bpy.context.scene
moon = next(o for o in s.objects if o.name.startswith("Moon"))
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 202, 24)
assert min(moon.scale) > 0
separation = []
for frame in range(1, 203):
    s.frame_set(frame)
    cam = s.camera
    assert cam.name == "Port pass" and cam.data.lens == 38
    position = cam.matrix_world.translation
    assert position.y > 40 and cam.matrix_world.to_3x3().determinant() > 0.999
    projected = [world_to_camera_view(s, cam, Vector((x, 0, 0))) for x in (0, 114.7)]
    bow, engine = projected
    assert bow.z > 0 and engine.z > 0 and bow.x > engine.x
    separation.append(bow.x - engine.x)
    ground = 100 * (moon.location - 0.99 * position)
    assert (ground - Vector((27320 * (1 + (frame - 1) / 24), 0, 0))).length < 0.2
print("Port pass verified. Minimum projected bow lead in frame widths", min(separation))
