"""Overhead transit, horizontal telescope axis, then a fixed reverse wide view."""

import ctypes
from math import atan2, cos, radians, sin, tan
from subprocess import Popen, PIPE
import numpy as np
from finder import catalogue, trails
from follow import (
    FF,
    RAW,
    encode,
    mars,
    focal,
    framecentre,
)
from zenith import COUNT, CUT, END, FIELD, FPS, H, OUT, ROOT, START, W, Track, ease

FIRST = 27  # First clean Kling frame
HEAD = int((CUT - START) * FPS) + FIRST
TAIL = 10 * FPS
# Offset from closest approach, then screen position of the target in pixels.
# The drive corrects in short bursts and falls behind as the stern recedes.
CUES = [
    (-4.875, 543, 421),
    (-3.75, 733, 586),
    (-3.04, 680, 613),
    (-1.88, 902, 448),
    (-1.30, 866, 434),
    (-0.25, 1040, 569),
    (0.50, 989, 604),
    (1.42, 1167, 483),
    (2.12, 1104, 478),
    (3.15, 1270, 590),
]


def pointing(t):
    x, y = CUES[-1][1:]
    for (a, u, v), (b, p, q) in zip(CUES, CUES[1:]):
        if t < b:
            k = ease((t - a) / (b - a))
            x, y = u + k * (p - u), v + k * (q - v)
            break
    missed = max(0, t - CUES[-1][0])
    x += 1030 * missed**2 + 5 * sin(6.7 * t) + 2 * sin(12.6 * t)
    y += 46 * missed + 6 * sin(4.5 * t + 1) + 2 * sin(13 * t)
    return x, y


def telescope(track, kling):
    project = ctypes.CDLL(str(OUT / "finder.so")).project
    rgb = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
    project.argtypes = [rgb, rgb] + [ctypes.c_float] * 6
    project.restype = None
    stars = catalogue()
    name = "telescope-kling45.mp4" if kling else "telescope-daylight.mp4"
    # Suppress aliasing when reducing the thin radiator panels.
    blur = 1.24 if kling else 0.81
    with Popen(
        FF + ["-i", str(OUT / name), "-vf", f"gblur=sigma={blur}", *RAW, "-"],
        stdout=PIPE,
    ) as src:
        for i in range(COUNT):
            frame = np.frombuffer(src.stdout.read(H * W * 3), np.uint8).reshape(H, W, 3)
            if i < FIRST:
                continue
            t = CUT + (i + 0.5) / FPS
            a = track.pose(t)
            x, y = pointing(t)
            ax, ay, _ = a["cam"] @ a["body"][0]
            r = atan2(ay, -ax)
            # Modest lens change, constant through and after zenith.
            field = 0.54 + 0.47 * (1 - ease((t + 4.875) / 3.45))
            scale = FIELD * a["zoom"] / radians(field)
            if kling:
                # The generated take has its own roll and magnification.
                # Measure the jet direction directly from the blue pixels.
                red, _, blue = frame[::4, ::4].astype(np.int16).transpose(2, 0, 1)
                yy, xx = np.where((blue - red > 15) & (blue > red * 1.3))
                vx, vy = np.linalg.eigh(np.cov(np.stack((xx, yy))))[1][:, -1]
                r = atan2(vy, vx) if vx > 0 else atan2(-vy, -vx)
                scale = np.interp(
                    i,
                    [27, 38, 43, 48, 56, 64, 72, 82],
                    [0.91, 0.91, 0.72, 0.51, 0.35, 0.28, 0.252, 0.26],
                ) + 0.31 * ease((i - 155) / 86)
            result = np.zeros_like(frame)
            if t < 4.65:
                project(frame, result, *framecentre(t), x, y, r, scale)
                if t > 4.18:
                    result[:] = result * (1 - ease((t - 4.18) / 0.47))
            a["zoom"] = radians(field) / FIELD
            # The sky continues to slide left after the target escapes.
            a["rate"] -= max(0, t - 3.15) * 2060 * field / W
            trails(result, a, stars, x, y, 0.0)
            yield result.tobytes()
        if src.wait():
            raise RuntimeError("Telescope failed")


def horizon(track, outgoing):
    # Both tripods are locked. The incoming camera faces across the dish
    # and the reverse view faces out across the rover landing area.
    if outgoing:
        name, count, start = OUT / "reverse.png", TAIL, END
        p, b, f = radians(16.5), radians(15), focal(80)
        direction = 1
    else:
        name, count, start = OUT.parent / "kling.mp4", HEAD, START
        p, b, f = radians(14.5), radians(-22), focal(88.5)
        direction = -1
    forward = direction * (track.along * cos(b) - track.cross * sin(b))
    right = direction * (track.cross * cos(b) + track.along * sin(b))
    aim = forward * cos(p) + track.up * sin(p)
    down = forward * sin(p) - track.up * cos(p)
    camera = np.stack([f * right, f * down, aim])
    sky = np.zeros((H, W, 3), np.uint8)
    if not outgoing:
        matrix = camera.copy()
        matrix[0] += W / 2 * aim
        matrix[1] += H / 2 * aim
        mars(sky, matrix)
    rng = np.random.default_rng(411 if outgoing else 511)
    j, i = np.mgrid[-4:5, -4:5]
    for x, y in rng.uniform([6, 6], [W - 6, 768 if outgoing else 702], (360, 2)):
        if not outgoing and x < 425 and y > 466:
            continue
        u, v = round(x), round(y)
        area = sky[v - 4 : v + 5, u - 4 : u + 5]
        star = min(142, 16 * rng.random() ** (-0.53)) * np.exp(
            -((i + u - x) ** 2 + (j + v - y) ** 2) / 1.62
        )
        np.maximum(area, star[..., None], out=area, casting="unsafe")
    plate = FF + [
        "-i",
        str(name),
        "-vf",
        f"scale={W}:{H}:flags=lanczos",
        "-frames:v",
        str(1 if outgoing else count),
        "-an",
        *RAW,
        "-",
    ]
    with Popen(plate, stdout=PIPE) as src:
        for n in range(count):
            if not outgoing or n == 0:
                raw = src.stdout.read(H * W * 3)
                base = np.maximum(sky, np.frombuffer(raw, np.uint8).reshape(H, W, 3))
            yield point_source(base, camera, track.pose(start + (n + 0.5) / FPS))
        if src.wait():
            raise RuntimeError(f"Failed to decode {name}")


def point_source(base, camera, a):
    j, i = np.mgrid[-72:73, -72:73].astype(np.float32)
    ray = camera @ a["ray"]
    offset = ray[:2] / ray[2]
    x, y = offset + [W / 2, H / 2]
    u, v = round(x), round(y)
    assert 72 <= u < W - 72 and 72 <= v < H - 72
    aft = camera @ a["body"][0]
    axis = (aft[:2] - offset * aft[2]) / (a["d"] * ray[2])
    length = np.linalg.norm(axis)
    dx, dy = i + u - x, j + v - y
    along = (dx * axis[0] + dy * axis[1]) / length
    across = (dy * axis[0] - dx * axis[1]) / length
    r2 = dx**2 + dy**2
    core = 10 * np.exp(-r2 / 2.5) + 0.22 * np.exp(-r2 / 20) + 0.012 * np.exp(-r2 / 255)
    plume = np.exp(-np.maximum(along, 0) / (2 * length) - across**2 / 3) * (along > 0)
    light = (
        core[..., None] * [0.85, 0.94, 1] + plume[..., None] * [0.14, 0.42, 0.8]
    ) * (210 / a["d"]) ** 2
    frame = base.copy()
    region = frame[v - 72 : v + 73, u - 72 : u + 73]
    region[:] = 255 * (1 - (1 - (region / 255.0) ** 2.2) * np.exp(-light)) ** (1 / 2.2)
    return frame.tobytes()


def main():
    track = Track()
    folder = ROOT / "references"
    with encode(folder / "Orion-crossing-kling45.mp4") as kling, encode(
        folder / "Orion-crossing.mp4"
    ) as cycles:
        for part in ("approach", "telescope", "departure"):
            print(part, flush=True)
            if part == "telescope":
                frames = zip(
                    telescope(track, True), telescope(track, False), strict=True
                )
            else:
                frames = (
                    (frame, frame) for frame in horizon(track, part == "departure")
                )
            for a, b in frames:
                kling.stdin.write(a)
                cycles.stdin.write(b)
        for out in (kling, cycles):
            out.stdin.close()
            if out.wait():
                raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    main()
