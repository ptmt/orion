"""Measure the delivered framing in decoded footage, including the settled focus."""

from pathlib import Path
import numpy as np
from subprocess import Popen, PIPE

root = Path(__file__).resolve().parents[2]


def decode(version, name):
    path = root / f"renders/voyage{version}/{name}.mp4"
    with Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-vf",
            "scale=720:300",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=PIPE,
    ) as p:
        while block := p.stdout.read(720 * 300):
            yield np.frombuffer(block, np.uint8).reshape(300, 720)
        assert p.wait() == 0


def wide():
    frames = iter(decode(9, "apron"))
    img = next(frames)[165:].astype(float)
    shifts = [abs(f[165:] - img).mean() for f in frames]
    print("Station, mean luma difference vs. frame 1", max(shifts))
    assert len(shifts) == 155 and max(shifts) < 1


def telescope(version):
    angles = []
    extent = []
    centers = []
    for i, frame in enumerate(decode(version, "track")):
        # Only the bright part of the hull and nozzle. Exclude the short flare.
        if i < 36 or abs(i - 115) < 10:
            continue
        y, x = np.nonzero(frame > 116)
        points = np.stack((x, y), axis=1)
        centers.append(points.mean(axis=0))
        _, axes = np.linalg.eigh(np.cov(points.T))
        angle = np.degrees(np.arctan2(*axes[::-1, 1])) % 180
        angles.append(angle)
        extent.append(np.ptp(points @ axes[:, 1]))
    print(
        "Cut",
        version,
        "roll range",
        np.round([min(angles), max(angles)], 2),
        "max bright length, %",
        round(max(extent) / 7.2, 2),
    )
    if version == 9:
        assert len(angles) == 161 and max(angles) - min(angles) < 5
        assert centers[-1][0] < centers[0][0] - 115
    return max(extent)


if __name__ == "__main__":
    wide()
    assert telescope(9) < 0.48 * telescope(8)
