"""Blender smoke test for the saved, self-contained flyby scene."""

import math
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene
cam = scene.camera
revised = scene.name == "Orion / flyby2"
frames = 240 if revised else 120
assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, frames, 24)
assert cam.data.lens == 34 and scene.render.use_motion_blur
for name in ("8k_earth_daymap.jpg", "8k_earth_clouds.jpg"):
    assert bpy.data.images[name].packed_file, name
earth = bpy.data.objects["Earth / orbital ground track"]
assert abs(earth.location.length - 6791000) < 2
assert not any(ob.type == "MESH" and ob.parent == cam for ob in scene.objects)

scene.frame_set(1)
initial = earth.matrix_world.copy()
prev = cam.matrix_world.copy()
turns = []
speeds = []
rim_positions = []
for frame in range(1, frames + 1):
    scene.frame_set(frame)
    now = cam.matrix_world.copy()
    # Entire vehicle lies aft of x = -0.54 m. Stay on the nose side of the rim.
    assert now.translation.x < -1.5
    speeds.append((now.translation - prev.translation).length * scene.render.fps)
    turns.append(
        math.degrees(
            prev.to_quaternion().rotation_difference(now.to_quaternion()).angle
        )
        * scene.render.fps
    )
    rim_positions.append(world_to_camera_view(scene, cam, Vector((-0.38, -7.95, 1))).x)
    assert speeds[-1] < 24
    assert prev.to_quaternion().rotation_difference(
        now.to_quaternion()
    ).angle < math.radians(3)
    prev = now
assert initial != earth.matrix_world
rim_speed = max(
    abs(b - a) for a, b in zip(rim_positions, rim_positions[1:]) if 0 < a < 1
)
print(
    f"Peak pan/tilt/roll {max(turns):.2f} deg/s, peak speed {max(speeds):.2f} m/s, closing speed {speeds[-1]:.2f} m/s, peak rim travel {rim_speed:.2%} of frame width per frame"
)
if revised:
    assert max(turns) < 18 and speeds[-1] < 3 and rim_speed < 0.04
for ob in scene.objects:
    if ob.hide_render or ob.type not in ("MESH", "CURVE", "FONT") or ob.parent == earth:
        continue
    for v in ob.bound_box:
        x, y, z = world_to_camera_view(scene, cam, ob.matrix_world @ Vector(v))
        assert z > 0 and 0 < x < 1 and 0 < y < 1, (ob.name, x, y, z)
print(
    f"{frames} camera poses checked, moving Earth, packed maps, entire hull in closing frame."
)
