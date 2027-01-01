"""Reproject the local Cycles EXRs at a wider field with a short specular sun return."""

from pathlib import Path
import numpy as np
import sys, subprocess

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "film/lunar"))
from follow import telescope, Track, CUT, FPS
from flight import SUN, unit

out = root / "renders/voyage6"
track = Track()
peak = 116
ref = track.pose(CUT + (peak - 0.5) / FPS)
# Aim the normal of a small polished facet on the forward band of the tank
# at the Sun/observer half-vector. The crossing sets the flash duration.
normal = unit(ref["body"] @ (SUN - ref["ray"]))


def reflection(win, alpha, pose, i, scale):
    half = unit(pose["body"] @ (SUN - pose["ray"]))
    intensity = np.exp(-np.sum((normal - half) ** 2) / (2 * 0.008**2))
    if intensity < 0.001:
        return
    q = pose["cam"] @ pose["body"].T @ np.array([-15.0, *(6.9 * unit(normal[1:]))])
    h, w = alpha.shape
    x, y = w / 2 + q[0] / scale, h / 2 - q[1] / scale
    v, u = np.ogrid[:h, :w]
    r = (u - x) ** 2 + (v - y) ** 2
    if alpha[round(y), round(x)] < 0.6:
        raise RuntimeError("Glint outside hull")
    # Diffraction and sensor scatter before the filmic rolloff.
    core = 52 * np.exp(-r / 13) + 1.4 * np.exp(-r / 241) + 0.067 * np.exp(-r / 2340)
    blade = 0.48 * np.exp(-abs(u - x) / 41 - abs(v - y + 0.09 * (u - x)) / 1.32)
    win += ((core + blade) * intensity)[..., None] * [1, 0.89, 0.67]


if __name__ == "__main__":
    with subprocess.Popen(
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
            "scale=1440:810:flags=lanczos,crop=1440:600",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            out / "scope.mp4",
        ],
        stdin=subprocess.PIPE,
    ) as pipe:
        for i in range(22, 167):
            picture = telescope(track, i, True, field_factor=1.25, reflection=reflection)
            pipe.stdin.write(picture.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("Encode failed")
