"""Numerical convergence, line of sight and decoded positions for the three cuts."""

import json
from subprocess import check_output, Popen, PIPE

import numpy as np

from flight import HEIGHT, Pass, ROOT
from shot import C, W, H

f = Pass()
fine = Pass(dt=5)
assert abs(fine.speed - f.speed) < 0.0001 and abs(fine.t - f.t) < 0.01
assert abs(f.at(0)["altitude_km"] - HEIGHT) < 0.001
assert (
    abs(f.at(0)["radial"]) > 1
)  # station and Moon do not have the same closest approach
start, end = f.solve_x(-0.5), f.solve_x(0.5)
assert 10 < end - start < 10.2
for t in np.linspace(start, end, 241):
    a = f.at(t)
    assert a["base_far_deg"] > 1 and a["far_side_km"] > 0
    assert a["sun_clearance"] > 0.3 and a["sun_elevation"] < -0.3
    assert 0 < a["y"] < H / (2 * W) and a["elevation"] > 10
    assert a["jet_x"] < 0


def check(name, fps, count):
    path = ROOT / "references" / f"Orion-lunar{name}.mp4"
    info = json.loads(
        check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )
    (stream,) = info["streams"]
    assert stream["avg_frame_rate"] == f"{fps}/1" and int(stream["nb_frames"]) == count
    assert (stream["width"], stream["height"]) == (W, H)
    first = (start + end) / 2 + 333 / C - count / (2 * fps)
    errors = []
    with Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            "crop=1920:400:0:0",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=PIPE,
    ) as src:
        for i in range(count):
            frame = np.frombuffer(src.stdout.read(W * 400), np.uint8).reshape(400, W)
            t = first + (i + 0.5) / fps
            a = f.at(t - f.at(t)["range_km"] / C)
            x, y = W * (0.5 + a["x"]) - 0.5, H / 2 - W * a["y"] - 0.5
            if 10 < x < W - 10:
                rows, cols = np.where(frame > 215)
                assert len(rows) > 0
                errors.append(np.hypot(rows.mean() - y, cols.mean() - x))
        assert src.wait() == 0
    print(path.name, len(errors), "interior frames, max pixel error", max(errors))
    assert max(errors) < 2.0


for args in [("", 24, 241), ("-60", 60, 660), ("-plume", 24, 241)]:
    check(*args)
