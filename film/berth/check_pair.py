"""Compare screen positions in shot 06 at matching timestamps. Requires FFmpeg and NumPy."""
from pathlib import Path
import subprocess

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "renders/sun"
WIDTH, HEIGHT = 1296, 540


def horizon(frames, x):
    # Outside the ship, the first bright row below mid-frame is the atmospheric limb.
    strip = frames[:, HEIGHT // 2:, x - 10:x + 10] > 32
    if not strip.any(axis=1).all():
        raise ValueError("Earth missing from the sampling strip")
    return HEIGHT // 2 + np.median(strip.argmax(axis=1), axis=1)


def track(name):
    pixels = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", OUT / f"Orion-sun{name}.mp4", "-an",
        "-vf", f"scale={WIDTH}:{HEIGHT},format=gray", "-f", "rawvideo", "-",
    ])
    frames = np.frombuffer(pixels, np.uint8).reshape(-1, HEIGHT, WIDTH)
    if len(frames) not in (144, 145):
        raise ValueError(f"Unexpected frame count {len(frames)}")
    # In the upper half, require three lit pixels per column to reject isolated noise.
    lit = (frames[:, :HEIGHT // 2, ::-1] > 45).sum(axis=1) >= 3
    if not lit.any(axis=1).all():
        raise ValueError("Cannot locate the stern")
    stern = WIDTH - 1 - lit.argmax(axis=1)
    return np.column_stack((horizon(frames, 65), horizon(frames, 1230), stern))


if __name__ == "__main__":
    reference = track("")
    print("Pixels at 1296 x 540     horizon Y (left, right), stern X")
    for label, suffix in (("Cycles", ""), ("Start", "-kling45"), ("Both", "-kling45-pair")):
        positions = track(suffix) if suffix else reference
        # Compare the 144 shared 24 fps samples. Report the native last frame separately.
        error = np.abs(positions[:len(reference)] - reference)
        print(label, "mean absolute error", error.mean(axis=0).round(2), "max", error.max(axis=0))
        print("  0 s, 3 s, last", positions[[0, 72, -1]].tolist())
