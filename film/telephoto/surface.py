"""Form a fixed-prime image in linear light from native Cycles plates and the lunar sight line."""

import sys
import numpy as np
import OpenImageIO as oi
from lens import ROOT, OUT, W, H, F, FPS, SHUTTER, COUNT, TRACK, LONG, shot, project, blur

sys.path.insert(0, str(ROOT / "film/window"))
from observe import encode, resize, warp
from moon import reflection

A = oi.ImageBufAlgo
REELS = OUT / "reels"
REELS.mkdir(exist_ok=True, parents=True)
PLATES = ROOT / "renders/lunar/zenith/daylight"


def catalogue():
    # Fixed stellar directions over the arc swept by the lens.
    rng = np.random.default_rng(411)
    a = np.deg2rad(rng.uniform(26, 111, 440))
    b = np.deg2rad(rng.uniform(-1.5, 1.5, len(a)))
    rays = (
        -np.outer(np.cos(a), TRACK.along)
        + np.outer(np.sin(a), TRACK.up)
        + np.outer(np.tan(b), TRACK.cross)
    )
    return rays, np.minimum(3.2, 0.34 * rng.random(len(a)) ** (-0.61))


STARS, ENERGY = catalogue()


def sky(image, p, prev, next_):
    # The stellar streak length follows the pan during one physical exposure.
    points = project(p["view"], STARS)
    active = (
        (points[:, 0] > -30)
        & (points[:, 0] < W + 30)
        & (points[:, 1] > -30)
        & (points[:, 1] < H + 30)
    )
    displacement = (
        (project(next_["view"], STARS[active]) - project(prev["view"], STARS[active]))
        * FPS
        * SHUTTER
        / 2
    )
    sigma = np.hypot(0.71, blur(p) / 4)
    for (x, y), (dx, dy), level in zip(points[active], displacement, ENERGY[active]):
        length = np.hypot(dx, dy)
        a, b = max(0, int(x) - 30), min(W, int(x) + 31)
        c, d = max(0, int(y) - 15), min(H, int(y) + 16)
        if a >= b or c >= d:
            continue
        v, u = np.ogrid[c:d, a:b]
        u, v = u + 0.5 - x, v + 0.5 - y
        s = (dx * u + dy * v) / length
        q = (dx * v - dy * u) / length
        r2 = q * q + np.maximum(0, np.abs(s) - length / 2) ** 2
        flux = 0.37 * level / (np.sqrt(2 * np.pi) * sigma * (length + 2.5 * sigma))
        image[c:d, a:b] += flux * np.exp(-r2[..., None] / (2 * sigma**2)) * [0.84, 0.91, 1]


def hull(p, i, scale=1):
    # Map the original detector onto the prime's focal plane. Both cameras
    # are right handed. Only optical rotation, perspective and sampling change.
    src = oi.ImageBuf(str(PLATES / f"{i:04d}.exr")).get_pixels(oi.FLOAT)
    assert src.shape == (800, 1088, 4)
    q = p["view"] @ p["ray"]
    axes = p["view"] @ p["cam"][:2].T
    # Top-left pixel coordinates on the two image planes use downward Y.
    jac = (axes[:2] - np.outer(q[:2] / q[2], axes[2])) / (-q[2])
    matrix = np.diag([1, -1]) @ jac @ np.diag([1, -1]) * F * scale * p["px"] / p["metres"]
    assert np.linalg.det(matrix) > 0
    lit = src[:, :, :3].copy()
    reflection(lit, src[:, :, 3], p, i, p["px"])
    src[:, :, :3] += 0.62 * (lit - src[:, :, :3])
    step = (4 if LONG else 8) if scale == 1 else 2
    small = resize(src, 1088 // step, 800 // step)
    size = 2 * round((40 if LONG else 16) * scale)
    # Integrate the subpixel hull and its glint before sampling the output.
    m = np.eye(3)
    m[:2, :2] = matrix * step * 4
    origin = np.array(small.shape[1::-1]) / 2
    m[:2, 2] = 2 * size + 4 * (scale*p["centre"] - np.rint(scale*p["centre"])) - m[:2, :2] @ origin
    patch = warp(oi.ImageBuf(np.ascontiguousarray(small)), m, size * 4, size * 4, 4)
    return np.maximum(resize(patch, size, size), 0)


def target(image, p, i, prev, next_, scale=1, gain=1):
    x, y = p["centre"]
    assert 265 < x < W - 100 and 80 < y < H - 80
    u, v = round(x*scale), round(y*scale)
    h, left, right = (round(n*scale) for n in (78,264,96))
    yy, xx = np.ogrid[-h:h, -left:right]
    if scale != 1:
        yy, xx = yy/scale, xx/scale
    dx = xx + (u+0.5)/scale - p["engine"][0]
    dy = yy + (v+0.5)/scale - p["engine"][1]
    aft = p["engine"] - p["bow"]
    length = np.linalg.norm(aft)
    along = (aft[0] * dx + aft[1] * dy) / length
    across = (aft[0] * dy - aft[1] * dx) / length
    # Foreshortening affects plume length along the axis, not its diameter.
    metres = p["metres"] / F
    z = np.maximum(along, 0) * 115 / length
    width = (1.28 + 0.035 * z) / metres
    variance = width**2 + 0.32
    jet = 0.46 * np.exp(-0.5 * across**2 / variance) + 0.025 * np.exp(-0.075 * across**2 / variance)
    jet *= np.exp(-z / 630) * (0.5 + 0.5 * np.tanh(along)) * (1.28 / metres) / np.sqrt(variance)
    if LONG:
        # Fade the extended exhaust smoothly before the edge of the sensor patch.
        jet *= np.exp(-z / 480) * np.clip((xx + 264) / 155, 0, 1) ** 2
    else:
        jet *= np.clip((xx + 264) / 100, 0, 1) ** 2
    light = jet[..., None] * np.array([0.14, 0.46, 1.0], "f")
    spot = np.exp(-0.5 * (dx**2 + dy**2) / (0.55 + (1.65 / metres) ** 2))
    light += spot[..., None] * [0.63, 1.1, 1.85]
    body = hull(p, i, scale)
    r = len(body) // 2
    area = light[h - r : h + r, left - r : left + r]
    area *= 1 - np.minimum(body[:, :, 3:], 1)
    # Protect the sunlit tanks from clipping once the hull is resolved.
    if LONG:
        area += body[:, :, :3] * [0.38, 0.40, 0.43] + body[:, :, 3:] * [0.009, 0.012, 0.016]
    else:
        area += body[:, :, :3] * [1.16, 1.2, 1.26]
    # Defocus and measured tracking error during the shutter.
    drift = (next_["centre"] - prev["centre"]) * FPS * SHUTTER / 2
    sigma = 0.48 if LONG else 0.65
    radii = np.sqrt(sigma**2 + (blur(p) / 4) ** 2 + drift**2 / 12)
    kernel = A.make_kernel("gaussian", *(6 * scale * radii + 1))
    buf = oi.ImageBuf(np.ascontiguousarray(light, dtype="f"))
    focused = A.convolve(buf, kernel)
    halo = A.convolve(
        A.resize(focused, roi=oi.ROI(0, 90, 0, 39, 0, 1, 0, 3)), A.make_kernel("gaussian", 11, 11)
    ).get_pixels()
    patch = focused.get_pixels() + (0.075 if LONG else 0.37) * resize(halo, left+right, 2*h)
    # A faint flare centred on the sunlit facet as it turns past the observer.
    flash = np.exp(-(((i - 116) / 2.25) ** 2))
    flare = np.exp(-np.abs(xx) / 34 - (yy / 1.1) ** 2)
    flare *= np.clip((96 - np.abs(xx)) / 54, 0, 1) ** 2
    patch += flash * (0.018 if LONG else 0.083) * flare[..., None] * [1, 0.74, 0.43]
    image[v-h:v+h, u-left:u+right] += 2.85 * gain * patch


def frames(indices):
    yy, xx = np.ogrid[:H, :W]
    shade = (
        1 - 0.28 * ((xx - W / 2) / (W / 2)) ** 2 - 0.12 * ((yy - H / 2) / (H / 2)) ** 2
    ).astype("f")
    for i in indices:
        prev, p, next_ = shot(i - 1), shot(i), shot(i + 1)
        image = np.zeros((H, W, 3), "f")
        sky(image, p, prev, next_)
        target(image, p, i, prev, next_)
        image *= shade[..., None]
        # Gentle shoulder, with a low black pedestal for the sensor.
        col = image * (2.51 * image + 0.03) / (image * (2.43 * image + 0.59) + 0.14)
        yield np.clip(2 + 253 * np.maximum(0, col) ** (1 / 2.2), 0, 255).astype("uint8")


if __name__ == "__main__":
    if "--proof" in sys.argv:
        ids = [1, 10, 24, 64, 115, 116, 144, 168]
        for i, pixels in zip(ids, frames(ids)):
            assert oi.ImageBuf(pixels).write(str(OUT / f"prime-{i}.png"))
    else:
        encode("prime20" if LONG else "prime18", frames(range(1, COUNT + 1)), reels=REELS)
