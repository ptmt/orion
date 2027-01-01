"""Look across the flight path. Local camera coordinates use metres and degrees."""

from math import sin, pi

WIDE, WINDOW = 72, 144
PANORAMA = (7.6, 62)
LOOKOUT = (8.4, 39)
FIELD = 27.5


def eye(i):
    t = (i + 0.5) / WINDOW
    u = min(1, t / 0.42)
    lean = u * u * (3 - 2 * u)
    # The observer comes forward and turns to follow, keeping the horizon level.
    pan = -1.3 + 3.1 * t * t * (3 - 2 * t)
    pitch = 8.1 + 0.21 * lean + 0.08 * sin(t * 2 * pi)
    return pitch, pan, lean
