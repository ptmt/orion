"""Operate a wide finder from the base, then follow the same ray with the telescope."""

from pathlib import Path
from math import sin, cos, radians
import subprocess as sp
import sys
import numpy as np
import OpenImageIO as oi

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "film/outbound"))
from moon import track, reflection
from follow import telescope, projection, starfield, START, FPS, ease, W, H

out = root / "renders/voyage8"


def movie(name, frames):
    path = out / (name + ".mp4")
    with sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "crop=1920:800,scale=1440:600:flags=lanczos,setsar=1",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "13",
            "-pix_fmt",
            "yuv420p",
            path,
        ],
        stdin=sp.PIPE,
    ) as pipe:
        for i, pixels in enumerate(frames):
            assert pixels.shape == (1080, 1920, 3)
            pipe.stdin.write(pixels.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError(name)
        print(path, i + 1, flush=True)


def find():
    plate = oi.ImageBuf(str(out / "base/0001.png"))
    assert plate.spec().width == 3840
    # Remove the uniform world pedestal above the skyline before projecting stars.
    rgb = plate.get_pixels(oi.UINT8)[:, :, :3]
    background = rgb[:90, :].mean(axis=(0, 1))
    sky = np.max(abs(rgb.astype("f") - background), axis=2) < 6
    sky = np.logical_and.accumulate(sky, axis=0)
    rgb[sky] = 0
    rgb[:] = rgb * (1 - 0.38 * (rgb.astype("f") / 255) ** 1.5)
    plate = oi.ImageBuf(np.ascontiguousarray(rgb))
    star, flux = starfield(track)
    initial = projection(track, 13, 0, 66)
    initial[:2] *= 2
    inverse = np.linalg.inv(initial)
    roi = oi.ROI(0, W, 0, H, 0, 1, 0, 3)
    for i in range(156):
        elapsed = (i + 0.5) / FPS
        pose = track.pose(START + elapsed)
        follow = ease((elapsed - 1.15) / 3.97)
        field = 57 - 29 * ease((elapsed - 1.7) / 5.2)
        tilt = 7.5 + (pose["angle"] - 7.5) * follow
        tilt += follow * (0.48 * sin(elapsed * 3) - 0.19 * sin(elapsed * 5))
        roll = -15 * ease((elapsed - 3.8) / 2.69)
        mat = projection(track, tilt, roll, field)
        mat[0] += (-126 + follow * (135 + 42 * sin(2.15 * elapsed))) * mat[2]
        frame = np.zeros((H, W, 3), np.uint8)
        if tilt < 25:
            buf = oi.ImageBufAlgo.warp(
                plate, (mat @ inverse).T.ravel().tolist(), filtername="triangle", roi=roi
            )
            if buf.has_error:
                raise RuntimeError(buf.geterror())
            frame[:] = buf.get_pixels(oi.UINT8, roi)[:, :, :3]
        dirs = star @ mat.T
        coords = dirs[:, :2] / dirs[:, 2:]
        yy, xx = np.mgrid[-3:4, -3:4]
        for j in np.flatnonzero((star @ track.up) > 0.28):
            x, y = coords[j]
            u, v = round(x), round(y)
            if 4 < u < W - 4 and 4 < v < H - 4:
                patch = frame[v - 3 : v + 4, u - 3 : u + 4]
                starval = 1.38 * flux[j] * np.exp(-((xx + u - x) ** 2 + (yy + v - y) ** 2) / 1.52)
                np.maximum(patch, starval[:, :, None], out=patch, casting="unsafe")
        q = mat @ pose["ray"]
        x, y = q[:2] / q[2]
        u, v = round(x), round(y)
        assert 140 < v < 940, (i, x, y)
        yy, xx = np.mgrid[-95:96, -95:96]
        dx, dy = xx + u - x, yy + v - y
        angle = radians(roll)
        along = dy * cos(angle) - dx * sin(angle)
        across = dx * cos(angle) + dy * sin(angle)
        r2 = dx * dx + dy * dy
        gain = (350 / pose["d"]) ** 2
        core = 8 * np.exp(-r2 / 3) + 0.21 * np.exp(-r2 / 28) + 0.006 * np.exp(-r2 / 420)
        tail = (
            0.64
            * np.exp(-np.maximum(along, 0) / (11 * gain) - (across / (1.13 + 0.042 * abs(along))) ** 2)
            * (along > 0)
        )
        rgb = gain * (core[:, :, None] * [0.96, 0.97, 1] + tail[:, :, None] * [0.145, 0.5, 1])
        area = frame[v - 95 : v + 96, u - 95 : u + 96]
        area[:] = 255 * (1 - (1 - (area / 255.0) ** 2.2) * np.exp(-rgb)) ** (1 / 2.2)
        yield frame


if __name__ == "__main__":
    if "scope" in sys.argv:
        movie(
            "track",
            # A single optical reflection preserves screen direction through
            # the cut to the exterior camera. The finder banks to match.
            (
                telescope(track, i, True, field_factor=1.04, reflection=reflection)[:, ::-1]
                for i in range(1, 217)
            ),
        )
    else:
        movie("apron", find())
