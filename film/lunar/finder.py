"""One imperfect pan and tilt move applied to both takes, in real time."""

import argparse
import ctypes
from math import sin, cos, radians, degrees
from subprocess import Popen, PIPE
import numpy as np
from follow import encode, FF, RAW, framecentre
from zenith import OUT, W, H, COUNT, FIELD, CUT, FPS, Track, ease

# Time from zenith, lateral drift and vertical tracking error, in display pixels.
# Signed errors build before the operator corrects and overshoots.
CUES = [
    (-6, -15, -19),
    (-5.3, -86, -42),
    (-4.52, -110, -149),
    (-3.88, 19, 45),
    (-3.15, 71, 81),
    (-2.28, 115, -108),
    (-1.85, 87, -134),
    (-1.07, -22, 27),
    (-0.48, -55, 49),
    (0.35, 86, -112),
    (0.92, 120, -78),
    (1.6, -40, 95),
    (2.38, -124, 119),
    (3.04, -73, 12),
    (3.76, 58, -85),
    (4.26, 76, -40),
    (5, 112, 96),
]


def operator(t, kling):
    for (a, x, y), (b, x1, y1) in zip(CUES, CUES[1:]):
        if t <= b:
            w = ease((t - a) / (b - a))
            x += (x1 - x) * w
            y += (y1 - y) * w
            break
    x += 5 * sin(6.7 * t) + 2.4 * sin(12.6 * t + 0.5) + sin(27 * t)
    y += 7 * sin(4.5 * t + 1) + 3 * sin(13 * t) + 1.2 * sin(23 * t)
    # A tripod tilts through zenith with a small persistent cant. Undo most
    # of the active field rotation used to present the original broadside.
    bank = 74 - 10 * ease((t + 4.4) / 6) + 1.2 * sin(1.7 * t)
    previous = 71 - 60 * ease((t + 6.6) / 8.4) - 10 * ease((t - 1) / 5)
    scale = 1.0
    if kling:
        scale = (
            1
            - 0.53 * ease((t + 4.94) / 1.44)
            + 0.135 * ease((t + 3.5) / 3.4)
            + 0.395 * ease((t - 0.85) / 3.8)
        )
    return 960 + x, 540 + y, radians(bank - previous), scale, radians(bank)


def catalogue():
    rng = np.random.default_rng(128)
    return (
        rng.uniform(25, 150, 3600),
        rng.uniform(-1.25, 1.25, 3600),
        np.minimum(127, 30 * rng.random(3600) ** (-0.55)),
    )


def trails(frame, a, stars, cx, cy, bank):
    # Fixed angular coordinates along the observed great circle, ~1/150 s shutter.
    angles, offsets, level = stars
    ppd = W / degrees(FIELD) / a["zoom"]
    speed = a["rate"] * ppd
    half = speed / 300
    vx, vy = cos(bank), -sin(bank)
    along = (angles - a["angle"]) * ppd
    across = offsets * ppd
    xs = cx + vx * along - vy * across
    ys = cy + vy * along + vx * across
    for n in np.where((xs > -half) & (xs < W + half) & (ys > -half) & (ys < H + half))[
        0
    ]:
        x, y = xs[n], ys[n]
        r = round(half) + 6
        left, right = max(0, int(x) - r), min(W, int(x) + r)
        top, bottom = max(0, int(y) - r), min(H, int(y) + r)
        j, i = np.ogrid[top:bottom, left:right]
        u = (i - x) * vx + (j - y) * vy
        v = (j - y) * vx - (i - x) * vy
        value = min(105, level[n] * np.sqrt(20 / half)) * np.exp(
            -0.45 * (v * v + np.maximum(0, abs(u) - half) ** 2)
        )
        area = frame[top:bottom, left:right]
        np.maximum(area, value[..., None], out=area, casting="unsafe")


def render(kling):
    track = Track()
    stars = catalogue()
    project = ctypes.CDLL(str(OUT / "finder.so")).project
    rgb = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
    project.argtypes = [rgb, rgb] + [ctypes.c_float] * 6
    project.restype = None
    source = OUT / ("telescope-kling45.mp4" if kling else "telescope-daylight.mp4")
    output = OUT / ("finder-kling.mp4" if kling else "finder-daylight.mp4")
    with Popen(FF + ["-i", str(source), "-an", *RAW, "-"], stdout=PIPE) as src, encode(
        output
    ) as dst:
        for i in range(COUNT):
            t = CUT + (i + 0.5) / FPS
            frame = np.frombuffer(src.stdout.read(H * W * 3), np.uint8).reshape(H, W, 3)
            if kling and i < 27:
                dst.stdin.write(frame.tobytes())
                continue
            result = np.empty_like(frame)
            x, y, r, scale, bank = operator(t, kling)
            project(frame, result, *framecentre(t), x, y, r, scale)
            trails(result, track.pose(t), stars, x, y, bank)
            dst.stdin.write(result.tobytes())
        dst.stdin.close()
        if src.wait() or dst.wait():
            raise RuntimeError("video pipeline failed")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kling", action="store_true")
    render(p.parse_args().kling)
