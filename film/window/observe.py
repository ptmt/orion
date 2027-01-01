"""Follow a continuous flight from the court to the window and up to scope acquisition."""

import subprocess as sp
import sys
from pathlib import Path
import numpy as np
import OpenImageIO as oi
from framing import APRON, RIDGE, WIDE, WINDOW, FIELD, eye

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/motion"))
from pass_optics import track, projection, starfield, warp, CUT, FPS
from follow import resize, scatter

OUT = ROOT / "renders/voyage14"
REELS = OUT / "reels"
REELS.mkdir(exist_ok=True, parents=True)
A = oi.ImageBufAlgo
W, H = 1440, 600
STARS, FLUX = starfield(track)


def plate(name, pitch, field):
    buf = oi.ImageBuf(str(OUT / (name + ".png")))
    assert (buf.spec().width, buf.spec().height, buf.spec().nchannels) == (3072, 1728, 4)
    matrix = projection(track, pitch, 0, field)
    matrix[:2] *= 3072 / 1920
    return oi.ImageBuf(np.ascontiguousarray(buf.get_pixels(oi.FLOAT))), np.linalg.inv(matrix)


def view(pitch, field, shift=0, drop=0):
    m = projection(track, pitch, 0, field)
    m[:2] *= W / 1920
    m[0] -= W * shift * m[2]
    m[1] -= (105 + drop) * m[2]
    return m


def exterior(src, inverse, m, gain):
    rgba = warp(src, m @ inverse, W, H, 4)
    alpha = rgba[:, :, 3]
    rgb = np.clip(rgba[:, :, :3], 0, 1) ** 2.2 * gain
    rays = STARS @ m.T
    points = rays[:, :2] / rays[:, 2:]
    keep = (points > 4).all(axis=1) & (points < [W - 5, H - 5]).all(axis=1)
    yy, xx = np.mgrid[-4:5, -4:5]
    for (x, y), light in zip(points[keep], FLUX[keep]):
        u, v = round(x), round(y)
        if alpha[v, u] < 0.01:
            r2 = (xx + u - x) ** 2 + (yy + v - y) ** 2
            rgb[v - 4 : v + 5, u - 4 : u + 5] += (min(light, 122) / 255) ** 2.2 * np.exp(
                -r2[..., None] / 1.1
            )
    return rgb, alpha


def orion(rgb, alpha, m, offset, scale):
    pose = track.pose(CUT + (offset + 0.5) / FPS)
    x, y, z = m @ pose["ray"]
    x, y = x / z, y / z
    u, v = round(x), round(y)
    assert 480 < u < 960 and 55 < v < H - 100, (offset, x, y)
    assert alpha[v - 32 : v + 64, u - 32 : u + 32].max() < 0.01
    yy, xx = np.mgrid[-55:100, -55:56]
    dx, dy = (xx + u - x) / scale, (yy + v - y) / scale
    r2 = dx * dx + dy * dy
    point = 6 * np.exp(-r2 / 3.4) + 0.21 * np.exp(-r2 / 28) + 0.007 * np.exp(-r2 / 272)
    aft = np.maximum(0, dy)
    tail = 0.59 * np.exp(-((dx / (1.42 + 0.038 * aft)) ** 2) - aft / 17) * (dy > 0)
    tail *= np.clip((79 - aft) / 30, 0, 1) ** 2
    light = point[..., None] * [1, 0.9, 0.76] + tail[..., None] * [0.18, 0.49, 1]
    rgb[v - 55 : v + 100, u - 55 : u + 56] += (360 / pose["d"]) ** 2 * light


def expose(rgb):
    return (255 * np.clip(rgb, 0, 1) ** (1 / 2.2)).astype("uint8")


def court(indices):
    m = view(*APRON, drop=38)
    fixed, alpha = exterior(*plate("court", *APRON), m, 0.65)
    fixed += 0.13 * scatter(np.maximum(fixed - 0.22, 0), 6)
    for i in indices:
        rgb = fixed.copy()
        orion(rgb, alpha, m, i - WIDE - WINDOW, 0.97)
        yield expose(rgb)


def window(indices):
    ridge = plate("ridge", *RIDGE)
    kernel = A.make_kernel("gaussian", 13, 13)
    for i in indices:
        pitch, shift, lean = eye(i)
        m = view(pitch, FIELD, shift)
        rgb, alpha = exterior(*ridge, m, 0.79)
        rim = oi.ImageBuf(str(OUT / f"rim/{i+1:04d}.png"))
        assert (rim.spec().width, rim.spec().height) == (864, 360)
        blurred = A.convolve(rim, kernel).get_pixels(oi.FLOAT)
        front = resize(blurred, W, H)
        mask = np.clip(front[:, :, 3:], 0, 1)
        assert mask.mean() < 0.22
        orion(rgb, np.maximum(alpha, mask[:, :, 0]), m, i - WINDOW, 1.24)
        # Light reflected from the cabin display and reading lamp in the glass.
        # The virtual images stay behind the port as the observer moves.
        y, x = np.ogrid[:H, :W]
        x = x.astype("f") + W * shift - 23 * lean
        y = y.astype("f") - (pitch - 11) * 28
        for j in range(3):
            glint = np.exp(
                -(((x - 1195 - 12 * j) / 68) ** 4)
                - ((y - 318 - 29 * j - 0.14 * (x - 1195)) / 9) ** 2
            )
            rgb += glint[..., None] * np.array([0.00031, 0.0019, 0.0036], "f")
        warm = np.exp(-(((x - 171) / 36) ** 2) - ((y - 96 - 0.26 * (x - 171)) / 106) ** 4)
        rgb += warm[..., None] * np.array([0.0041, 0.0013, 0.00041], "f")
        rgb *= 1 - mask
        rgb += 0.31 * np.maximum(front[:, :, :3], 0) ** 2.2
        yield expose(rgb)


def encode(name, frames, *, reels=REELS):
    dest = reels / (name + ".mp4")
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
            "1440x600",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "setsar=1",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "13",
            "-pix_fmt",
            "yuv420p",
            dest,
        ],
        stdin=sp.PIPE,
    ) as pipe:
        for i, frame in enumerate(frames):
            assert frame.shape == (H, W, 3)
            pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError(name)
        print(dest, i + 1, flush=True)


if __name__ == "__main__":
    for name, take, n in [("court14", court, WIDE), ("window14", window, WINDOW)]:
        if "--proof" in sys.argv:
            for i in [0, n // 2, n - 1]:
                if take is window and not (OUT / f"rim/{i+1:04d}.png").exists():
                    continue
                assert oi.ImageBuf(next(take([i]))).write(str(OUT / f"{name}-{i}.png"))
        else:
            encode(name, take(range(n)))
