"""Lunar station cameras. Angles in degrees, frame indices start at zero."""

from math import sin, pi

WIDE = 72
WINDOW = 144
APRON = (7.4, 65)
RIDGE = (13, 61)
FIELD = 48


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def eye(i):
    t = (i + 0.5) / WINDOW
    lean = smooth(t / 0.47)
    # The observer leans towards the glass, then tilts up as the ship accelerates
    # across the sky. One small correction as the ridge leaves the frame.
    pitch = 10.8 + 18.1 * (0.18 * t + 0.82 * t**2) + 0.43 * sin(3 * pi * t) * lean
    shift = -0.052 + 0.082 * lean - 0.019 * smooth((t - 0.56) / 0.44)
    return pitch, shift, lean
