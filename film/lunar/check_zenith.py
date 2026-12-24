"""Check targeting, attitude continuity, timing and predicted vs decoded positions."""

from math import degrees, atan, sin, cos
import json
from subprocess import check_output, Popen, PIPE
import sys
import numpy as np
from zenith import Track, W, H, FPS, START, CUT, TOTAL, ROOT
from follow import finder
from finder import operator


def verify_path(track):
    fine = Track(dt=5)
    assert abs(track.speed - fine.speed) < 0.0001 and abs(track.t - fine.t) < 0.01
    overhead = track.pose(0)
    assert abs(overhead["height"] - 100) < 0.001 and abs(overhead["d"] - 100) < 0.001
    assert abs(overhead["angle"] - 90) < 0.0001 and abs(overhead["rate"] - 15.65) < 0.01
    # Even Earth's upper limb is below the horizon at the station.
    assert track.far > degrees(atan(6371 / (384400 - 1737.4))) and track.sun_alt < -0.3
    previous = None
    for i in range(TOTAL):
        a = track.pose(START + (i + 0.5) / FPS)
        assert a["clear"] > 0.3 and 0 < a["angle"] < 180
        if previous is not None:
            assert a["angle"] > previous["angle"]
            assert np.linalg.norm(a["cam"] - previous["cam"]) < 0.03
        previous = a
    print(
        "Zenith",
        overhead["d"],
        "km",
        overhead["rate"],
        "deg/s",
        115 / (overhead["px"] * overhead["zoom"]),
        "pixels",
    )


def verify_cut(track, kling=False):
    name = "Orion-zenith-kling45.mp4" if kling else "Orion-zenith.mp4"
    path = ROOT / "references" / name
    report = json.loads(
        check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_frames",
                "-show_entries",
                "stream=width,height,avg_frame_rate,nb_frames:frame=best_effort_timestamp_time",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    (stream,) = report["streams"]
    assert stream["avg_frame_rate"] == "24/1" and int(stream["nb_frames"]) == TOTAL
    assert (stream["width"], stream["height"]) == (W, H)
    pts = np.array(
        [float(row["best_effort_timestamp_time"]) for row in report["frames"]]
    )
    assert np.max(abs(pts - np.arange(TOTAL) / FPS)) < 0.001
    red_fractions = []
    with Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        stdout=PIPE,
    ) as src:
        for i in range(TOTAL):
            rgb = np.frombuffer(src.stdout.read(H * W * 3), np.uint8).reshape(H, W, 3)
            t = START + (i + 0.5) / FPS
            a = track.pose(t)
            if t < CUT or (kling and t < CUT + 27 / FPS):
                matrix, _ = finder(track, a, t)
                q = matrix @ a["ray"]
                px, py = np.rint(q[:2] / q[2]).astype(int)
                assert rgb[py - 6 : py + 7, px - 6 : px + 7, 1].max() > 190, i
                continue
            cx, cy, r, _, _ = operator(t, kling)
            cx, cy = round(cx), round(cy)
            if kling:
                # Reference-to-video has no guaranteed match to the camera matrices.
                assert rgb[cy - 110 : cy + 110, cx - 110 : cx + 110].max() > 45, i
                continue
            assert rgb[cy - 25 : cy + 25, cx - 25 : cx + 25].max() > 80
            # At the projected fin midpoint the panels should be dark and neutral.
            if t >= -2.4:
                dx, dy, _ = a["cam"] @ a["body"][0] * 39 / (a["px"] * a["zoom"])
                x = round(cx + cos(r) * dx - sin(r) * dy)
                y = round(cy - sin(r) * dx - cos(r) * dy)
                area = rgb[y - 28 : y + 29, x - 28 : x + 29].astype(np.int16)
                red = area[:, :, 0] - area[:, :, 1]
                assert 1 < np.median(area[:, :, 1]) < 65, i
                red_fractions.append(np.mean(red > 45))
        assert src.wait() == 0
    print(name, "frames", TOTAL)
    if not kling:
        print("Maximum fraction of bright red pixels on fins", max(red_fractions))
        assert max(red_fractions) < 0.02


if __name__ == "__main__":
    f = Track()
    verify_path(f)
    if "--geometry" not in sys.argv:
        verify_cut(f, "--kling" in sys.argv)
