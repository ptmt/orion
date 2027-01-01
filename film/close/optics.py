"""Fixed wide image and a constant-power telescope. No image banking or animated zoom."""

from pathlib import Path
from math import sin, cos, radians
import sys
import numpy as np
import OpenImageIO as oi

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "film/reaction"))
import sky
from moon import track, reflection
from follow import CUT, FPS, projection, starfield, OUT, W, H, ease, scatter, resize

out = sky.out = root / "renders/voyage9"
A = oi.ImageBufAlgo


def wide():
    plate = oi.ImageBuf(str(out / "base/0001.png"))
    assert plate.spec().width == 3072 and plate.spec().nchannels == 4
    rgb = resize(plate.get_pixels(oi.FLOAT), W, H)
    alpha = rgb[:, :, 3]
    fixed = np.clip(rgb[:, :, :3], 0, 1) ** 2.2
    # The tripod, focal length, exposure and star coordinates are locked.
    matrix = projection(track, 6.4, 0, 59)
    matrix[0] -= 0.064 * W * matrix[2]
    stars, flux = starfield(track)
    for (x, y, w), level in zip(stars @ matrix.T, flux):
        x, y = x / w, y / w
        u, v = round(x), round(y)
        if 5 < u < W - 5 and 5 < v < H - 5 and alpha[v, u] < 0.01:
            yy, xx = np.mgrid[-4:5, -4:5]
            spot = (min(level * 0.83, 127) / 255) ** 2.2 * np.exp(
                -((xx + u - x) ** 2 + (yy + v - y) ** 2) / 0.88
            )
            fixed[v - 4 : v + 5, u - 4 : u + 5] += spot[:, :, None]
    fixed += 0.086 * scatter(np.maximum(fixed - 0.27, 0), 9)
    frame = (255 * np.minimum(1, np.maximum(fixed, 0) ** (1 / 2.2))).astype("uint8")
    path = []
    for i in range(156):
        t = -19.2 + (i + 0.5) / FPS
        pose = track.pose(t)
        x, y, w = matrix @ pose["ray"]
        x, y = x / w, y / w
        path.append((x, y))
        u, v = round(x), round(y)
        assert 151 < v < 932 and alpha[v, u] < 0.01, (i, x, y)
        yy, xx = np.mgrid[-67:68, -67:68]
        dx, dy = xx + u - x, yy + v - y
        r = dx * dx + dy * dy
        fluence = (424 / pose["d"]) ** 2
        core = 5 * np.exp(-r / 2.03) + 0.118 * np.exp(-r / 22) + 0.0032 * np.exp(-r / 235)
        # A short backlit trail behind the unresolved engine.
        streak = (
            0.22
            * np.exp(-((dx / (0.73 + 0.032 * abs(dy))) ** 2) - np.maximum(0, dy) / (6.61 * fluence))
            * (dy > 0)
        )
        light = (core[:, :, None] * [1, 0.942, 0.87] + streak[:, :, None] * [0.26, 0.51, 1]) * fluence
        win = np.s_[v - 67 : v + 68, u - 67 : u + 68]
        result = frame.copy()
        result[win] = 255 * np.minimum(1, (fixed[win] + light) ** (1 / 2.2))
        yield result
    print("Locked finder", path[0], path[-1])


def scope(frames=range(1, 217)):
    # Rectify the original detector roll in the linear Cycles data. Project all
    # rays on a common focal plane. Foreshortening and distance drive apparent size.
    phi = radians(26)
    axis = np.array([cos(phi), sin(phi)])
    factor = 4.5
    for i in frames:
        pose = track.pose(CUT + (i - 0.5) / FPS)
        image = oi.ImageBuf(str(OUT / "daylight" / f"{i:04d}.exr")).get_pixels()
        assert image.shape == (800, 1088, 4)
        ray = pose["cam"] @ pose["body"][0]
        u, v = -ray[0], -ray[1]
        k = np.hypot(u, v)
        c, s = axis @ np.array([u, v]) / k, (axis[1] * u - axis[0] * v) / k
        # The image sensor sees a leftward flight. Reflect the optical path once.
        # The native plate's aft vector is (-u, v) in raster coordinates.
        m = np.array([[-c, -s], [-s, c]])
        assert np.allclose(m @ np.array([-u, v]) / k, axis)
        # Give the vehicle room to enter and leave. Focus settles during acquisition.
        a = (i - 0.5) / 216
        cx = round(1318 - 681 * a + 9 * sin(a * 7))
        cy = round(703 - 331 * a + 4 * sin(a * 9))
        # Sample before the optical transformation to avoid thin-line aliasing.
        plate = resize(image, 272, 200)
        plate[:, :, :3] *= np.array([0.714, 0.739, 0.76], "f")
        local = plate[:, :, :3].copy()
        reflection(local, plate[:, :, 3], pose, i, 4 * pose["px"])
        plate[:, :, :3] += 0.26 * (local - plate[:, :, :3])
        shift = np.array([160, 160]) - m @ np.array([136, 100]) * 4 / factor
        matrix = np.eye(3)
        matrix[:2, :2] = m * 4 / factor
        matrix[:2, 2] = shift
        warped = A.warp(
            oi.ImageBuf(np.ascontiguousarray(plate)),
            matrix.T.ravel().tolist(),
            filtername="cubic",
            roi=oi.ROI(0, 320, 0, 320, 0, 1, 0, 4),
        )
        if warped.has_error:
            raise ValueError(warped.geterror())
        hull = warped.get_pixels()
        y0 = cy - 160
        x0 = cx - 160
        yy, xx = np.ogrid[y0 - cy : H - cy, x0 - cx : W - cx]
        scale = float(pose["px"] * factor)
        dx, dy = (xx.astype("f") + 0.5) * scale, (yy.astype("f") + 0.5) * scale
        z = (dx * axis[0] + dy * axis[1]) / k - 57.2
        spread = np.maximum(z, 0)
        gap = dy * axis[0] - dx * axis[1]
        width = 1.21 + 0.032 * spread
        r2 = gap**2 / (width**2 + 0.32 * scale**2)
        core = np.exp(-0.5 * r2)
        haze = np.exp(-0.084 * r2)
        intensity = (0.5 + 0.5 * np.tanh(z * k / (0.73 * scale + 0.79))) * np.exp(-spread / 630)
        jet = (0.38 * core + 0.022 * haze) * intensity / width
        point = np.exp(-0.5 * ((z * k) ** 2 + gap**2) / (1.31**2 + 0.49 * scale**2))
        light = jet[:, :, None] * np.array([0.19, 0.44, 0.77], "f") + point[:, :, None] * np.array(
            [0.64, 0.95, 1.31], "f"
        )
        win = light[:320, :320]
        win *= 1 - hull[:, :, 3:] * float(1 - ease((ray[2] - 0.15) / 0.55))
        win += np.maximum(0, hull[:, :, :3])
        light += 0.086 * scatter(light, 6) + 0.048 * scatter(light, 18)
        if i < 49:
            radius = 3.25 * (1 - ease((i - 1) / 42)) + 0.65 * exp_bump(i, 32, 5)
            if radius > 0.13:
                kernel = A.make_kernel("gaussian", radius * 5 + 1, radius * 5 + 1)
                light = A.convolve(
                    oi.ImageBuf(np.ascontiguousarray(light.astype("f"))), kernel
                ).get_pixels()
        col = light * (2.51 * light + 0.03) / (light * (2.43 * light + 0.59) + 0.14)
        result = np.zeros((H, W, 3), np.uint8)
        result[y0:, x0:] = np.clip(255 * np.maximum(col, 0) ** (1 / 2.2), 0, 255).astype("uint8")
        yield result


def exp_bump(i, mid, width):
    return float(np.exp(-(((i - mid) / width) ** 2)))


if __name__ == "__main__":
    if "scope" in sys.argv:
        sky.movie("track", scope())
    else:
        sky.movie("apron", wide())
