"""Lateral crossing photographed on a wide lens and through the observation port."""

from math import radians, tan, sin, cos, pi
from pathlib import Path
import sys
import numpy as np
import OpenImageIO as oi
from cameras import PANORAMA, LOOKOUT, FIELD, WIDE, WINDOW, eye

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/window"))
from observe import encode, expose, W, H, resize, scatter, warp, STARS, FLUX, track, CUT, FPS

OUT = ROOT / "renders/voyage16"
A = oi.ImageBufAlgo
Y, X = np.ogrid[:H, :W]
Y, X = Y.astype("f"), X.astype("f")
VIGNETTE = (1 - 0.23 * ((X - W / 2) / (W / 2)) ** 2 - 0.16 * ((Y - H / 2) / (H / 2)) ** 2)[
    ..., None
]


def view(pitch, field, pan=0):
    p, a = radians(pitch), radians(pan)
    f = W / (2 * tan(radians(field) / 2))
    forward = np.array([sin(a) * cos(p), cos(a) * cos(p), sin(p)])
    right = np.array([cos(a), -sin(a), 0])
    down = np.cross(forward, right)
    return np.stack([f * right + W / 2 * forward, f * down + H / 2 * forward, forward])


def background(name, framing, gain):
    data = oi.ImageBuf(str(OUT / (name + ".png"))).get_pixels(oi.FLOAT)
    h, w, _ = data.shape
    m = view(*framing)
    m[:2] *= w / W
    # Stars stay fixed to the exterior. Project into the overscan once.
    data[:, :, :3] = np.maximum(data[:, :, :3], 0) ** 2.2 * gain
    rays = STARS @ np.stack([-track.cross, -track.along, track.up]).T
    yy, xx = np.mgrid[-7:8, -7:8]
    for (x, y, z), level in zip(rays @ m.T, FLUX):
        x, y = x / z, y / z
        u, v = round(x), round(y)
        if 8 < u < w - 8 and 8 < v < h - 8 and data[v, u, 3] < 0.01:
            d = (xx + u - x) ** 2 + (yy + v - y) ** 2
            data[v - 7 : v + 8, u - 7 : u + 8, :3] += (min(level, 130) / 255) ** 2.2 * np.exp(
                -d[..., None] / 4.3
            )
    data[:, :, :3] += 0.19 * scatter(np.maximum(data[:, :, :3] - 0.08, 0), 12)
    return oi.ImageBuf(np.ascontiguousarray(data)), np.linalg.inv(m)


def path(frame, single=False):
    # Stage a broadside view. Match the projected bearing across the lens cut.
    t = (frame + 0.5) / (WIDE + WINDOW)
    if single:
        x = 0.104 + 0.768 * t
    elif frame < WIDE:
        x = 0.106 + 0.211 * (frame + 0.5) / WIDE
    else:
        u = (frame + 0.5 - WIDE) / WINDOW
        x = 0.317 + 0.494 * u + 0.011 * sin(2 * pi * u)
    return W * x, H * (0.328 - 0.012 * sin(pi * t))


def light(rgb, frame, through, single=False):
    x, y = path(frame, single)
    distance = track.pose(CUT + (frame + 0.5 - WIDE - WINDOW) / FPS)["d"]
    # Half-frame shutter, soft core, narrow horizontal scatter and a blue wake.
    speed = path(frame + 0.5, single)[0] - path(frame - 0.5, single)[0]
    scale = 1.55 if through else 0.89
    yy, xx = np.ogrid[-78:79, -254:255]
    u, v = round(x), round(y)
    dx, dy = (xx + u - x) / scale, (yy + v - y) / scale
    r2 = dx * dx + dy * dy
    core = 0
    for s in np.linspace(-0.25, 0.25, 5):
        core += np.exp(-((dx + s * speed / scale) ** 2 + dy * dy) / 3.3)
    bloom = 0.24 * np.exp(-r2 / 31) + 0.009 * np.exp(-r2 / 330)
    flare = 0.068 * np.exp(-abs(dx) / 43 - dy * dy / 1.53)
    aft = np.maximum(-dx, 0)
    width = 1.08 + 0.042 * aft
    trail = 0.94 * np.exp(-((dy / width) ** 2) - aft / 28) * (dx < 0)
    col = (core + bloom)[..., None] * [1, 0.89, 0.73] + (trail + flare)[..., None] * [
        0.16,
        0.52,
        1.0,
    ]
    if through or single:
        # A low-intensity secondary image from the two glass surfaces.
        ghost = (dx + 0.023 * (x - W / 2)) ** 2 + (dy + 0.023 * (y - H / 2)) ** 2
        col += 0.047 * np.exp(-ghost[..., None] / 9) * [0.31, 0.79, 1]
    col *= np.clip((254 - abs(xx)) / 104, 0, 1)[..., None] ** 2
    col *= np.clip((78 - abs(yy)) / 22, 0, 1)[..., None]
    left, right = max(0, u - 254), min(W, u + 255)
    rgb[v - 78 : v + 79, left:right] += (
        col[:, left - u + 254 : right - u + 254] * (348 / distance) ** 1.55
    )


def wide(indices, single=False, *, emitter=light):
    src, _ = background("outpost", PANORAMA, 0.56)
    plate = resize(src.get_pixels(), W, H)
    rgb = plate[:, :, :3].copy()
    # Hold the far station a little softer than the point of light.
    rgb = resize(resize(rgb, 1020, 425), W, H)
    if single:
        rgb += 0.28 * reflections()[60 : 60 + H, 160 : 160 + W]
    for i in indices:
        x, y = map(round, path(i, single))
        assert not plate[y - 24 : y + 24, x - 34 : x + 34, 3].any()
        image = rgb.copy()
        emitter(image, i, False, single)
        yield expose(image * VIGNETTE)


def reflections():
    # Virtual image of a dim cabin, including a reading strip and out-of-focus
    # status lamps. Parallax is separate from the sky and pressure ring.
    layer = np.zeros((H + 120, W + 320, 3), "f")
    y, x = np.ogrid[-60 : H + 60, -160 : W + 160]

    def source(cx, cy, rx, ry, col, angle=0):
        d = ((x - cx + angle * (y - cy)) / rx) ** 2 + ((y - cy - angle * (x - cx)) / ry) ** 2
        layer[:] += np.exp(-d[..., None] ** 2) * col

    source(229, 105, 22, 182, [0.032, 0.013, 0.004], -0.18)
    source(223, 105, 80, 254, [0.008, 0.003, 0.001], -0.18)
    source(270, 131, 5, 134, [0.007, 0.003, 0.0009], -0.18)
    source(1378, 345, 239, 125, [0.001, 0.0035, 0.006], 0.23)
    for row in range(3):
        for j in range(7 - row):
            source(
                1297 + 31 * j - 7 * row, 314 + 7 * j + 27 * row, 10, 6, [0.002, 0.009, 0.014], 0.23
            )
    for j in range(4):
        source(
            344 + 39 * j,
            517 - 6 * j,
            10,
            12,
            [0.031, 0.011, 0.002] if j == 2 else [0.003, 0.009, 0.01],
        )
    return layer


def port(indices, *, emitter=light):
    src, inv = background("horizon", LOOKOUT, 0.53)
    glass = reflections()
    kernel = A.make_kernel("gaussian", 15, 15)
    for i in indices:
        pitch, pan, lean = eye(i)
        m = view(pitch, FIELD, pan)
        plate = warp(src, m @ inv, W, H, 4)
        rgb = plate[:, :, :3].copy()
        rim = oi.ImageBuf(str(OUT / f"rim/{i+1:04d}.png"))
        assert (rim.spec().width, rim.spec().height) == (1008, 420)
        blurred = A.convolve(rim, kernel).get_pixels(oi.FLOAT)
        front = resize(blurred, W, H)
        alpha = np.clip(front[:, :, 3:], 0, 1)
        x, y = map(round, path(WIDE + i))
        assert alpha.mean() < 0.22 and alpha[y, x] < 0.01 and plate[y, x, 3] < 0.01
        emitter(rgb, WIDE + i, True)
        # Interpolate the reflection between pixels as the eye moves past it.
        q = 160 + pan * 48 + lean * 19
        j = int(q)
        k = round(60 - lean * 13)
        rgb += glass[k : k + H, j : j + W] * (1 - (q - j)) + glass[k : k + H, j + 1 : j + W + 1] * (
            q - j
        )
        rgb *= 1 - alpha
        rgb += 0.68 * np.maximum(front[:, :, :3], 0) ** 2.2
        yield expose(rgb * VIGNETTE)


if __name__ == "__main__":
    reels = OUT / "reels"
    reels.mkdir(exist_ok=True, parents=True)
    for name, take, n in [
        ("outpost16", wide, WIDE),
        ("pane16", port, WINDOW),
        ("single16", lambda ids: wide(ids, True), WIDE + WINDOW),
    ]:
        if "--proof" in sys.argv:
            ids = [0, n // 2, n - 1]
            for i, arr in zip(ids, take(ids)):
                assert oi.ImageBuf(arr).write(str(OUT / f"{name}-{i}.png"))
        else:
            encode(name, take(range(n)), reels=reels)
