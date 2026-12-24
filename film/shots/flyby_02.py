"""One-second camera marks. Hold the rim as a foreground reference in the reveal."""

from .flyby_01 import bake, interpolate

# Metres, yaw, downward pitch, roll, focus. Endpoint overscan is for the shutter.
MARKS = [
    (-1.68, -6.02, 1.50, -24, 14, -14, 1.38),
    (-1.94, -6.69, 1.37, -18, 11, -12, 1.59),
    (-2.47, -7.77, 1.35, -7, 8, -9, 2.1),
    (-3.54, -9.41, 1.58, 8, 6, -5, 3.8),
    (-5.35, -12.84, 2.33, 21, 5, -2, 22),
    (-8.23, -19.8, 4.27, 31, 6, 0, 39),
    (-12.35, -30.8, 6.27, 39, 7, 2, 49),
    (-16.45, -43.1, 8.05, 46, 8, 3, 61),
    (-19.33, -54.4, 9.36, 51, 8, 4, 70),
    (-20.34, -63.3, 10.1, 54, 8, 4.6, 76),
    (-20.12, -64.7, 10.43, 55, 8, 5, 79),
]


def pose(frame):
    x, y, z, yaw, pitch, roll, focus = interpolate(MARKS, (frame - 1) / 24)
    # Start on the 19.5 m rim, then widen to cover the full length.
    t = min(1, max(0, (frame - 1) / 239))
    scale = 1 + 0.52 * t * t * (3 - 2 * t)
    return (x * scale, y * scale - 1.75, z * scale, yaw, pitch, roll, focus * scale)


def animate(s, cam):
    bake(s, cam, pose, 240, 0.42, 5.6)
