"""Near miss, short retreat and locked camera as the split hull coasts past."""

import bpy
from .flyby_01 import bake

FPS = 24
FRAMES = 32 * FPS
LOCK = 8 * FPS + 1
SPEED = 4.875


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def pose(frame):
    t = (frame - 1) / FPS
    approach = ease(t / 3.5)
    retreat = ease((t - 3.5) / 4.5)
    distance = 25 - 11 * approach + 11 * retreat
    return (
        0,
        -distance,
        5.6,
        58 + 36 * ease(t / 8),
        8,
        -2,
        distance - 5 + 10 * (1 - approach),
    )


def animate(scene, cam):
    # Parent the film geometry before the Earth shells are built. Carry the
    # local bounce lights with it to keep reflected illumination consistent.
    ship = bpy.data.objects.new("Orion / inertial pass", None)
    scene.collection.objects.link(ship)
    for ob in scene.objects:
        if ob.parent is None and (
            ob.type in {"MESH", "FONT", "CURVE"}
            or (ob.type == "LIGHT" and ob.data.type == "AREA")
        ):
            ob.parent = ship
    for frame in (0, FRAMES + 1):
        ship.location.x = 18 - SPEED * (frame - 1) / FPS
        ship.keyframe_insert("location", frame=frame, index=0)
    action = ship.animation_data.action
    for curve in (
        action.layers[0].strips[0].channelbag(ship.animation_data.action_slot).fcurves
    ):
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    bake(scene, cam, pose, FRAMES, 0.48, 7.1)
    scene.timeline_markers.new("Close shield", frame=85)
    scene.timeline_markers.new("Camera locked", frame=LOCK)
    for name, x in [
        ("Habitat", 29.5),
        ("Cell split", 61.1),
        ("Radiators", 95.7),
        ("Aft disk", 115),
    ]:
        scene.timeline_markers.new(name, frame=round((x + 18) / SPEED * FPS) + 1)
