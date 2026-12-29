"""Fixed lunar camera. Project the same ephemeris as the co-located telescope."""

from math import tan, radians
from pathlib import Path
import subprocess as sp
import sys
import numpy as np
import OpenImageIO as oi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lunar"))
from zenith import Track, START, FPS

OUT = HERE.parents[1] / "renders/voyage2"


def render():
    station = oi.ImageBuf(str(OUT / "frames/dish/0001.png")).get_pixels(oi.UINT8)[:, :, :3]
    assert station.shape == (600, 1440, 3)
    track = Track()
    focal = 1440 * 23 / 36
    y, x = np.mgrid[:600, -48:48] + 0.5
    with sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            "1440x600",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            OUT / "surface.mp4",
        ],
        stdin=sp.PIPE,
    ) as pipe:
        for i in range(132):
            p = track.pose(START + (i + 0.5) / FPS)
            dy = y - (300 - focal * tan(radians(p["angle"] - 11)))
            # The unresolved engine saturates a few pixels. Flare and exhaust
            # exposure are art-directed, not a measure of ship size.
            gain = 356 / p["d"]
            r2 = dy**2 + x**2
            core = 420 * np.exp(-r2 / 4) + 35 * np.exp(-r2 / 92) + 7 * np.exp(-r2 / 620)
            jet = np.exp(-(x**2) / (2 + 0.035 * dy**2) - abs(dy) / (9 * gain)) * (dy > 0)
            light = core[..., None] * [0.76, 0.9, 1] + jet[..., None] * [23, 86, 192]
            frame = station.copy()
            area = frame[:, 672:768]
            area[:] = np.minimum(area + light * gain, 255)
            pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("surface encode failed")


if __name__ == "__main__":
    render()
