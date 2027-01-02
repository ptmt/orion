"""Lunar plates. Integrate the projected ship at eight points of the exposure in linear light."""

import sys
import json
import numpy as np
import OpenImageIO as oi
from exposure import WIDTH, HEIGHT, SCALE, SAMPLES, ROOT, WORK, OFFSETS, FPS, SHUTTER

sys.path.insert(0, str(ROOT / "film/telephoto"))
sys.argv.append("--1200mm")
import lens
import surface

sys.path.insert(0, str(ROOT / "film/crossing"))
from crossing import FIELD, PANORAMA, path, wide, port, WIDE, WINDOW
from observe import resize

W, H = WIDTH * SCALE, HEIGHT * SCALE
Z = W / lens.W
assert W / lens.W == H / lens.H


def save(name, count, frames):
    folder = WORK / "frames" / name
    folder.mkdir(exist_ok=True, parents=True)
    for i, pixels in enumerate(frames, 1):
        assert pixels.shape == (H, W, 3)
        dest = folder / f"{i:04d}.png"
        tmp = dest.with_suffix(".part.png")
        if not oi.ImageBuf(np.ascontiguousarray(pixels)).write(str(tmp)):
            raise IOError(tmp)
        tmp.replace(dest)
        if i % 24 == 0:
            print(name, i, flush=True)
    assert i == count
    (folder / "settings.json").write_text(
        json.dumps(
            dict(width=W, height=H, fps=FPS, shutter=SHUTTER, samples=SAMPLES, offsets=OFFSETS)
        )
    )


def station_frames(take, n):
    # The window, rim and landscape are existing plates. Project the subpixel
    # ship on a separate full-resolution sensor before adding it to the plate.
    background = take(range(n), emitter=lambda *args: None)
    for i, base in enumerate(background):
        is_port = take is port
        index = i + (WIDE if is_port else 0)
        rgb = np.maximum(resize(base.astype("f") / 255, W, H), 0) ** 2.2
        x, y = path(index)
        u, v = round(x * Z), round(y * Z)
        yy, xx = np.ogrid[-78:78, -280:200]
        px, py = (xx + u + 0.5) / Z, (yy + v + 0.5) / Z
        light = np.zeros((156, 480, 3), "f")
        for dt in OFFSETS:
            x, y = path(index + dt)
            p = lens.TRACK.pose(lens.CUT + (index + dt + 0.5 - WIDE - WINDOW) / FPS)
            distance = 1000 * p["d"]
            axis = np.linalg.norm(np.cross(p["ray"], p["body"][0]))
            field = FIELD if is_port else PANORAMA[1]
            focal = lens.W / (2 * np.tan(np.deg2rad(field / 2)))
            length = 115 * focal * axis / distance
            dx, dy = px - x, py - y
            d2 = dx**2 + dy**2
            sigma = 0.76 if is_port else 0.64
            core = (
                3.64 * np.exp(-0.5 * d2 / sigma**2)
                + 0.12 * np.exp(-d2 / 11)
                + 0.004 * np.exp(-d2 / 116)
            )
            aft = np.maximum(-dx - length * 0.5, 0)
            width = 0.76 + 0.035 * aft / axis
            jet = np.exp(-0.5 * (dy / width) ** 2 - aft / (length * 630 / 115)) * (dx < 0) / width
            flare = np.exp(-(dy**2) / 1.3 - np.abs(dx) / 15)
            col = core[..., None] * [1, 0.9, 0.72] + (0.37 * jet + 0.012 * flare)[..., None] * [
                0.21,
                0.48,
                1,
            ]
            if is_port:
                ghost = (dx + 0.018 * (x - 720)) ** 2 + (dy + 0.018 * (y - 300)) ** 2
                col += 0.022 * np.exp(-ghost[..., None] / 5) * [0.35, 0.67, 1]
            col *= np.clip((76 - abs(dx)) / 28, 0, 1)[..., None] ** 2
            light += col * (336000 / distance) ** 1.37 / SAMPLES
        rgb[v - 78 : v + 78, u - 280 : u + 200] += light * (
            1 - 0.23 * ((x - 720) / 720) ** 2 - 0.16 * ((y - 300) / 300) ** 2
        )
        yield (255 * np.clip(rgb, 0, 1) ** (1 / 2.2)).astype("uint8")


def prime_frames():
    # Keep the original thin-lens PSF and radiometry. Integrate point-source
    # streaks analytically and evaluate the full ship and plume at subframes.
    for i in range(1, lens.COUNT + 1):
        centre = lens.shot(i)
        rgb = np.zeros((H, W, 3), "f")
        a, b = [
            lens.project(lens.shot(i + d)["view"], surface.STARS) * Z
            for d in (-SHUTTER / 2, SHUTTER / 2)
        ]
        sigma = Z * np.hypot(0.71, lens.blur(centre) / 4)
        for (x, y), (x1, y1), level in zip(a, b, surface.ENERGY):
            j, k = max(0, int(min(x, x1) - 5 * sigma)), min(W, int(max(x, x1) + 5 * sigma) + 1)
            l, m = max(0, int(min(y, y1) - 5 * sigma)), min(H, int(max(y, y1) + 5 * sigma) + 1)
            if j >= k or l >= m:
                continue
            yy, xx = np.ogrid[l:m, j:k]
            dx, dy = x1 - x, y1 - y
            length = np.hypot(dx, dy)
            t = np.clip(((xx + 0.5 - x) * dx + (yy + 0.5 - y) * dy) / max(1e-8, length**2), 0, 1)
            d2 = (xx + 0.5 - x - t * dx) ** 2 + (yy + 0.5 - y - t * dy) ** 2
            flux = 0.37 * level * Z**2 / (np.sqrt(2 * np.pi) * sigma * (length + 2.5 * sigma))
            rgb[l:m, j:k] += flux * np.exp(-d2[..., None] / (2 * sigma**2)) * [0.84, 0.91, 1]
        # The 1,088 x 800 EXR contains a much larger ship than the projected
        # 15–55 pixel silhouette. Use the same negative throughout a shutter.
        for delta in OFFSETS:
            p = lens.shot(i + delta)
            surface.target(rgb, p, i, p, p, scale=Z, gain=1 / SAMPLES)
        y, x = np.ogrid[:H, :W]
        rgb *= (1 - 0.28 * ((x - W / 2) / (W / 2)) ** 2 - 0.12 * ((y - H / 2) / (H / 2)) ** 2)[
            ..., None
        ]
        rgb = np.maximum(rgb, 0)
        col = rgb * (2.51 * rgb + 0.03) / (rgb * (2.43 * rgb + 0.59) + 0.14)
        yield np.clip(2 + 253 * col ** (1 / 2.2), 0, 255).astype("uint8")


if __name__ == "__main__":
    for key, n, frames in [
        ("outpost18", WIDE, station_frames(wide, WIDE)),
        ("pane18", WINDOW, station_frames(port, WINDOW)),
        ("prime20", lens.COUNT, prime_frames()),
    ]:
        if not (WORK / "frames" / key / "settings.json").exists():
            save(key, n, frames)
