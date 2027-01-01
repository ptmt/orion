"""Rephotograph the lunar pass using linear Cycles plates and the local flight solution."""

import math
import sys
from pathlib import Path
import numpy as np
import OpenImageIO as oi

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/close"))
from optics import track, reflection, projection, starfield, scatter, sky, CUT, FPS, OUT, W, H
from zenith import FIELD
from flight import LENGTH

dest = sky.out = ROOT / "renders/voyage13/reels"
dest.mkdir(exist_ok=True, parents=True)
A = oi.ImageBufAlgo


def warp(image, transform, width, height, channels):
    result = A.warp(
        image,
        transform.T.ravel().tolist(),
        filtername="cubic",
        roi=oi.ROI(0, width, 0, height, 0, 1, 0, channels),
    )
    if result.has_error:
        raise RuntimeError(result.geterror())
    return result.get_pixels(oi.FLOAT)


def rise():
    # The tripod stays at the same entrance pupil. Only its pointing changes.
    plate = oi.ImageBuf(str(ROOT / "renders/voyage9/base/0001.png"))
    plate = oi.ImageBuf(np.ascontiguousarray(plate.get_pixels(oi.FLOAT)))
    initial = projection(track, 6.4, 0, 59)
    initial[0] -= 0.064 * W * initial[2]
    initial[:2] *= 1.6
    inverse = np.linalg.inv(initial)
    stars, flux = starfield(track)
    for i in range(38):
        t = (i + 0.5) / 38
        pose = track.pose(-18.2 + (i + 0.5) / FPS)
        mat = projection(track, 9.3 + 0.59 * t**3, 0, 18.5)
        mat[0] += (-0.078 - 0.061 * t * t) * W * mat[2]
        plate_frame = warp(plate, mat @ inverse, W, H, 4)
        x, y, w = mat @ pose["ray"]
        u, v = round(x / w), round(y / w)
        assert 220 < v < 860 and plate_frame[v, u, 3] < 0.01
        rgb = np.maximum(plate_frame[:, :, :3], 0) ** 2.2 * 0.54
        for (x, y, w), level in zip(stars @ mat.T, flux):
            xx, yy = round(x / w), round(y / w)
            if 1 < xx < W - 1 and 1 < yy < H - 1 and plate_frame[yy, xx, 3] < 0.01:
                rgb[yy, xx] += (min(level, 110) / 255) ** 2.2
        y, x = np.ogrid[-78:79, -78:79]
        d = x * x + y * y
        spot = 8 * np.exp(-d / 5) + 0.28 * np.exp(-d / 48) + 0.018 * np.exp(-d / 438)
        tail = (
            0.76
            * np.exp(-x * x / (2.4 + 0.043 * np.maximum(y, 0)) ** 2 - np.maximum(y, 0) / 24)
            * (y > 0)
        )
        rgb[v - 78 : v + 79, u - 78 : u + 79] += (420 / pose["d"]) ** 2 * (
            spot[..., None] * [1, 0.9, 0.8] + tail[..., None] * [0.21, 0.52, 1]
        )
        yield (255 * np.clip(rgb, 0, 1) ** (1 / 2.2)).astype("uint8")


def scope(frames=range(1, 169), *, rightward=False):
    # Keep one angular scale. Stabilise optical field rotation while allowing
    # a small amount of lead to build and diminish as the observer tracks.
    factor = 1.31
    for i in frames:
        p = track.pose(CUT + (i - 0.5) / FPS)
        src = oi.ImageBuf(str(OUT / "daylight" / f"{i:04d}.exr")).get_pixels(oi.FLOAT)
        assert src.shape == (800, 1088, 4)
        t = (i - 0.5) / 168
        ray = p["cam"] @ p["body"][0]
        u, v = -ray[:2]
        k = math.hypot(u, v)
        phi = math.radians(6 + 7 * t**2 if rightward else 21 - 8 * (t * t * (3 - 2 * t)))
        axis = np.array([math.cos(phi), math.sin(phi)])
        c, s = axis @ [u, v] / k, (axis[1] * u - axis[0] * v) / k
        m = np.array([[-c, -s], [-s, c]])
        assert np.allclose(m @ [-u, v] / k, axis)
        if rightward:
            # Keep the trailing plume on the positive side of this working
            # buffer. Reverse the optical image after the scatter pass.
            cx = 1320 - 620 * t + 28 * math.sin(2 * math.pi * t)
            cy = 455 + 52 * t - 20 * math.sin(math.pi * t)
        else:
            cx = 994 - 171 * t + 194 * math.sin(math.pi * t) ** 2
            cy = 460 + 7 * t + 103 * math.sin(math.pi * t) ** 2
        scale = p["px"] * factor
        assert abs(scale - 2 * p["d"] * 1000 * math.tan(FIELD / 2) / W * factor) < 1e-6
        length = LENGTH * 1000 * k / scale
        if i in (1, 48, 116, 144, 168):
            print(i, round(p["d"], 2), "km", round(length / W * 100, 1), "%")
        # Local window includes the entire hull even at the closest approach.
        x0, y0 = round(cx) - 480, round(cy) - 270
        M = np.eye(3)
        M[:2, :2] = m / factor
        M[:2, 2] = [cx - x0, cy - y0] - m @ [544, 400] / factor
        src[:, :, :3] *= np.array([0.88, 0.915, 0.96], "f")
        reflected = src[:, :, :3].copy()
        reflection(reflected, src[:, :, 3], p, i, p["px"])
        src[:, :, :3] += 0.35 * (reflected - src[:, :, :3])
        hull = warp(oi.ImageBuf(np.ascontiguousarray(src)), M, 960, 540, 4)
        rows, cols = np.nonzero(hull[:, :, 3] > 0.3)
        assert 0 < cols.min() <= cols.max() < 959 and 0 < rows.min() <= rows.max() < 539
        assert rows.min() + y0 > 140 and rows.max() + y0 < 940
        y, x = np.ogrid[y0:H, x0:W]
        dx = (x.astype("f") + 0.5 - cx) * scale
        dy = (y.astype("f") + 0.5 - cy) * scale
        z = (dx * axis[0] + dy * axis[1]) / k - 57.2
        a = np.maximum(z, 0)
        gap = dy * axis[0] - dx * axis[1]
        width = 1.21 + 0.032 * a
        r2 = gap**2 / (width**2 + 0.32 * scale**2)
        jet = (
            (0.38 * np.exp(-0.5 * r2) + 0.022 * np.exp(-0.084 * r2))
            * (0.5 + 0.5 * np.tanh(z * k / (0.73 * scale + 0.79)))
            * np.exp(-a / 630)
            / width
        )
        spot = np.exp(-0.5 * ((z * k) ** 2 + gap**2) / (1.31**2 + 0.49 * scale**2))
        rgb = jet[..., None] * np.array([0.19, 0.44, 0.77], "f") + spot[..., None] * np.array(
            [0.64, 0.95, 1.31], "f"
        )
        win = rgb[:540, :960]
        win *= 1 - hull[:, :, 3:].clip(0, 1) * np.clip(1 - (ray[2] - 0.15) / 0.55, 0, 1)
        win += np.maximum(0, hull[:, :, :3])
        rgb = rgb.astype("f")
        rgb += 0.081 * scatter(rgb, 6) + 0.026 * scatter(rgb, 17)
        col = rgb * (2.51 * rgb + 0.03) / (rgb * (2.43 * rgb + 0.59) + 0.14)
        frame = np.zeros((H, W, 3), np.uint8)
        frame[y0:, x0:] = np.clip(255 * np.maximum(col, 0) ** (1 / 2.2), 0, 255).astype("uint8")
        yield frame[:, ::-1] if rightward else frame


if __name__ == "__main__":
    assert abs(track.speed - 27.32) < 0.01
    if "--test" in sys.argv:
        for i, arr in enumerate([next(rise()), *scope([1, 48, 116, 144, 168])]):
            assert oi.ImageBuf(np.ascontiguousarray(arr[140:940])).write(
                str(dest.parent / f"pass-{i}.png")
            )
    else:
        sky.movie("rise13", rise())
        sky.movie("scope13", scope())
