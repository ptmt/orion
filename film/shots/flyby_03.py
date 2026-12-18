"""Continuous track along the 115 m split-bay ship, in the local orbital frame."""

from math import atan2, cos, sin, degrees, pi, hypot
from .flyby_01 import bake

FPS = 24
DURATION = 26
FRAMES = FPS * DURATION


def progress(t):
    # Constant tracking speed through the bays. Cosine ramps at both ends.
    ramp = 3
    if t > DURATION / 2:
        return 1 - progress(DURATION - t)
    if t < ramp:
        return (t - ramp / pi * sin(pi * t / ramp)) / (2 * (DURATION - ramp))
    return (t - ramp / 2) / (DURATION - ramp)


def pose(frame):
    t = (frame - 1) / FPS
    u = progress(t)
    x = -26 + 167 * u
    y = -42 + 3 * sin(pi * u) ** 2
    z = 10 + 2 * sin(2 * pi * u)
    # Aim along the ship at either end and look broadside at the tank split.
    forward = 31 * cos(pi * u)
    horizontal = hypot(forward, y)
    return (
        x,
        y,
        z,
        degrees(atan2(-y, forward)),
        degrees(atan2(z, horizontal)),
        -2.5 * cos(pi * u),
        hypot(horizontal, z) - 3,
    )


def animate(scene, cam):
    bake(scene, cam, pose, FRAMES, 0.48, 7.1)
    for name, x in [
        ("Forward shield", 0),
        ("Habitat", 29.5),
        ("Cell split", 61.1),
        ("Radiators", 95.7),
        ("Aft disk", 115),
    ]:
        frame = min(range(1, FRAMES + 1), key=lambda f: abs(pose(f)[0] - x))
        scene.timeline_markers.new(name, frame=frame)
