"""Run on the saved Blender file to test for unintended light sources."""

from math import acos, cos, degrees, sin
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def mirror_point(camera, center, radius, sun):
    """Specular point on a smooth ocean sphere, for a distant source."""
    relative = camera - center
    up = relative.normalized()
    lateral = (sun - up * up.dot(sun)).normalized()
    lo, hi = 0.0, acos(radius / relative.length)
    for _ in range(32):
        angle = (lo + hi) / 2
        normal = up * cos(angle) + lateral * sin(angle)
        p = center + normal * radius
        bisector = (sun + (camera - p).normalized()).normalized()
        if bisector.dot(lateral) > normal.dot(lateral):
            lo = angle
        else:
            hi = angle
    assert normal.dot(bisector) > 0.99999
    return p


s = bpy.context.scene
out = Path(bpy.data.filepath).parent
water = s.objects["Surface / water & land"]
(sun,) = [o for o in s.objects if o.type == "LIGHT"]
assert sun.data.type == "SUN" and sun.data.energy > 0
assert all(im.packed_file for im in bpy.data.images if im.source == "FILE" and im.users)
print("One Sun, angular diameter", degrees(sun.data.angle))
directions = []
for f in (1, 72, 144):
    s.frame_set(f)
    d = sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))
    directions.append(d)
    eye = s.camera.matrix_world
    screen = eye.to_quaternion().inverted() @ d
    print(
        "Frame", f, "sun", tuple(round(x, 4) for x in d), "camera space", tuple(round(x, 4) for x in screen)
    )
    assert screen.x > 0 and screen.y > 0
    point = mirror_point(eye.translation, water.matrix_world.translation, water.scale.x, d)
    x, y, depth = world_to_camera_view(s, s.camera, point)
    print("Flat-water glint in frame widths from left:", round(x, 2))
    assert depth > 0 and x > 1
assert (directions[0] - directions[-1]).length < 1e-6
# Hold orientation and exposure. Disable the only light in memory, never save over the scene.
s.frame_set(72)
s.cycles.device = "CPU"
s.cycles.samples = 2
s.cycles.use_denoising = False
s.render.resolution_percentage = 25
s.render.use_motion_blur = False
sun.data.energy = 0
s.render.image_settings.file_format = "OPEN_EXR"
s.render.image_settings.color_depth = "32"
s.render.filepath = str(out / "dark.exr")
bpy.ops.render.render(write_still=True)
image = bpy.data.images.load(s.render.filepath)
print("Dark control", image.size[:], tuple(max(image.pixels[:][i::4]) for i in range(3)))
assert all(max(image.pixels[:][i::4]) == 0 for i in range(3))
