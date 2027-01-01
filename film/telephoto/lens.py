"""One fixed prime on a lunar tripod. Angles in radians, dimensions in metres."""

from pathlib import Path
from math import sin, cos, radians, atan
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/lunar"))
from zenith import Track, CUT, FPS
from flight import LENGTH, unit

LONG = "--1200mm" in sys.argv
OUT = ROOT / ("renders/voyage20" if LONG else "renders/voyage18")
W, H = 1440, 600
LENS, SENSOR, STOP = (1200.0, 36.0, 8.0) if LONG else (400.0, 36.0, 4.0)
F = LENS * W / SENSOR
COUNT = 168
SHUTTER = 1 / (1000 if LONG else 500)
TRACK = Track()


def pointing(t):
    # A fluid head first lags the bright point, then settles into the pan.
    # Aim errors are angular. The barrel never changes focal length.
    cues = [
        (0, 1.56, -0.11),
        (0.65, 0.94, 0.045),
        (1.24, 0.42, 0.18),
        (1.92, 0.55, 0.145),
        (3.15, 0.22, 0.21),
        (4.18, -0.286, 0.23),
        (4.98, -0.136, 0.16),
        (5.76, -0.38, 0.14),
        (6.37, -0.46, 0.06),
        (7, -0.94, 0.09),
    ]
    t = min(cues[-1][0], max(0, t))
    for (a, x, y), (b, u, v) in zip(cues, cues[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            k = k * k * (3 - 2 * k)
            break
    yaw = x + k * (u - x) + 0.026 * sin(4.6 * t) + 0.009 * sin(13 * t) + 0.004 * sin(26 * t)
    tilt = y + k * (v - y) + 0.018 * sin(5.3 * t) + 0.006 * sin(11 * t) + 0.003 * cos(29 * t)
    # Keep the same framing cues with a finer pan on the longer prime.
    return radians(yaw * 400 / LENS), radians(tilt * 400 / LENS)


def shot(i):
    elapsed = (i - 0.5) / FPS
    p = TRACK.pose(CUT + elapsed)
    ray = p["ray"]
    # Set the horizontal sensor axis along the apparent prograde tangent.
    z = -ray
    x = unit(np.cross(TRACK.cross, z))
    if x @ p["body"][0] > 0:
        x = -x
    y = np.cross(z, x)
    yaw, tilt = pointing(elapsed)
    x, z = cos(yaw) * x + sin(yaw) * z, -sin(yaw) * x + cos(yaw) * z
    y, z = cos(tilt) * y - sin(tilt) * z, sin(tilt) * y + cos(tilt) * z
    camera = np.stack([x, y, z])
    assert np.isclose(np.linalg.det(camera), 1)
    p["view"] = camera
    p["metres"] = 1000 * p["d"]
    p["centre"] = project(camera, ray)
    axis = p["body"][0]
    ends = ray + np.array([-0.5, 0.5])[:, None] * LENGTH * axis / p["d"]
    p["bow"], p["engine"] = project(camera, ends)
    assert p["bow"][0] > p["engine"][0]
    # One short pull from a nearby focus mark to the infinity stop.
    near = 720 if LONG else 155
    p["focus"] = 1 / (1 / p["metres"] + max(0, 1 - elapsed / 0.91) ** 2 / near)
    return p


def project(camera, ray):
    q = ray @ camera.T
    return q[..., :2] * [-F, F] / q[..., 2:] + [W / 2, H / 2]


def blur(p):
    # Circle of confusion in sensor pixels from the thin-lens equation.
    focus = p["focus"] * 1000
    return F * LENS / STOP * abs(1 - focus / (p["metres"] * 1000)) / (focus - LENS)


if __name__ == "__main__":
    print("Horizontal field", np.degrees(2 * atan(SENSOR / (2 * LENS))))
    for i in [1, 12, 25, 48, 96, 116, 144, 168]:
        p = shot(i)
        print(
            i,
            round(p["d"], 2),
            "km",
            p["centre"].round(1),
            "px",
            np.round(np.linalg.norm(p["engine"] - p["bow"]), 2),
            "px long",
            round(blur(p), 2),
            "px blur",
        )
