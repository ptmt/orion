"""Re-expose the unresolved light on the two existing lateral station views."""

from math import tan, radians
import sys
import numpy as np
import OpenImageIO as oi
from lens import ROOT, OUT, W, FPS, TRACK, CUT

sys.path.insert(0, str(ROOT / "film/crossing"))
from crossing import path, wide, port, WIDE, WINDOW, PANORAMA, FIELD, encode


def distant(rgb, i, through, single=False):
    x, y = path(i)
    pose = TRACK.pose(CUT + (i + 0.5 - WIDE - WINDOW) / FPS)
    focal = W / (2 * tan(radians(FIELD if through else PANORAMA[1]) / 2))
    distance = 1000 * pose["d"]
    axial = np.linalg.norm(np.cross(pose["ray"], pose["body"][0]))
    length = 115 * focal * axial / distance
    assert length < 1
    # Subpixel ship, finite shutter and a soft optical shoulder. Keep the
    # much longer luminous jet on the same angular scale as the prime.
    u, v = round(x), round(y)
    yy, xx = np.ogrid[-32:33, -110:81]
    dx, dy = xx + u - x, yy + v - y
    speed = path(i + 0.5)[0] - path(i - 0.5)[0]
    sigma = 0.76 if through else 0.64
    core = 0
    for s in np.linspace(-0.19, 0.19, 7):
        core += np.exp(-0.5 * ((dx - speed * s) ** 2 + dy**2) / sigma**2)
    d2 = dx * dx + dy * dy
    broad = 0.12 * np.exp(-d2 / 11) + 0.004 * np.exp(-d2 / 116)
    colour = (0.52 * core + broad)[..., None] * [1, 0.9, 0.72]
    aft = np.maximum(-dx - length * 0.5, 0)
    width = 0.76 + 0.035 * aft / axial
    jet = np.exp(-0.5 * (dy / width) ** 2 - aft / (length * 630 / 115)) * (dx < 0) / width
    flare = np.exp(-(dy**2) / 1.3 - np.abs(dx) / 15)
    colour += (0.37 * jet + 0.012 * flare)[..., None] * [0.21, 0.48, 1]
    if through:
        ghost = (dx + 0.018 * (x - W / 2)) ** 2 + (dy + 0.018 * (y - 300)) ** 2
        colour += 0.022 * np.exp(-ghost[..., None] / 5) * [0.35, 0.67, 1]
    colour *= np.clip((76 - abs(xx)) / 28, 0, 1)[..., None] ** 2
    rgb[v - 32 : v + 33, u - 110 : u + 81] += colour * (336000 / distance) ** 1.37


if __name__ == "__main__":
    for name, take, n in [("outpost18", wide, WIDE), ("pane18", port, WINDOW)]:
        if "--proof" in sys.argv:
            ids = [0, n // 2, n - 1]
            for i, image in zip(ids, take(ids, emitter=distant)):
                assert oi.ImageBuf(image).write(str(OUT / f"{name}-{i}.png"))
        else:
            encode(name, take(range(n), emitter=distant), reels=OUT / "reels")
