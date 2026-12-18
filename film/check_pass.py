"""Verify close approach, fixed camera and constant hull motion in Flyby 04."""

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

scene = bpy.context.scene
cam = scene.camera
ship = scene.objects["Orion / inertial pass"]
earth = scene.objects["Earth / orbital ground track"]
assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 768, 24)
assert cam.data.lens == 34 and scene.render.use_motion_blur
for name in ("8k_earth_daymap.jpg", "8k_earth_clouds.jpg"):
    assert bpy.data.images[name].packed_file
for ob in scene.objects:
    if ob.type in {"MESH", "FONT", "CURVE"} and not ob.hide_render:
        assert ob.parent in (earth, ship), ob.name
assert sum(o.name.startswith("Working fluid ") for o in ship.children) == 24
assert sum(o.name.startswith("Radiator fin ") for o in ship.children) == 8
stations = {0, 29.5, 51, 61.1, 71, 95.7, 115}
for frame in range(1, 769):
    scene.frame_set(frame)
    x = ship.matrix_world.translation.x
    assert abs(x - (18 - 4.875 * (frame - 1) / 24)) < 0.0001
    if frame == 1:
        initial = earth.matrix_world.copy()
        assert cam.location.y == -25
    if frame == 85:
        assert cam.location.y == -14
    if frame == 193:
        locked = cam.matrix_world.copy()
        assert cam.location.y == -25
    if frame >= 193:
        assert cam.matrix_world == locked and cam.data.dof.focus_distance == 20
    for station in stations.copy():
        u, v, d = world_to_camera_view(scene, cam, Vector((x + station, 0, 2)))
        if d > 0 and 0.3 < u < 0.7 and 0.1 < v < 0.9:
            stations.remove(station)
assert not stations, stations
assert initial != earth.matrix_world
aft = scene.objects["Aft geometric screen / optional reverse control"]
assert (
    max(
        world_to_camera_view(scene, cam, aft.matrix_world @ p.co).x
        for p in aft.data.vertices
    )
    < 0
)
print(
    "768 frames, all hull sections passed, camera locked from frame 193, stern clears frame."
)
