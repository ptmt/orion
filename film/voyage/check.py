"""Decode the delivery, verify chapter marks and compare the cut to the clean reels."""

from collections import defaultdict
import json
import math
import subprocess as sp
from PIL import Image, ImageChops, ImageStat

from edit import CHAPTERS, CLOCKS, FINAL, FPS, LABELS, OUT, ROOMS, REELS, SCENE, check, label, timeline


def frames(path):
    # A small grayscale proxy permits frame-by-frame checks without storing the master.
    size = 120, 50
    length = size[0] * size[1]
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-vf",
        "scale=120:50",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(command, stdout=sp.PIPE) as pipe:
        while data := pipe.stdout.read(length):
            yield Image.frombytes("L", size, data)
        if pipe.wait():
            raise RuntimeError(f"Decode failed for {path}")


def cameras():
    # Test the rendered pose, not just the intended rig. A pan induced by
    # tracking an actor also changes the quaternion.
    locked = {}
    for name, n in ROOMS.items():
        poses = json.loads((OUT / "frames" / name / "camera.json").read_text())
        assert len(poses) == n and all(len(p) == 8 for p in poses), name
        if name in ("climb", "entry", "wake"):
            assert poses[0] != poses[-1], name
        else:
            assert all(p == poses[0] for p in poses), name
            locked[name] = poses[0]
    for a, b in [("ward", "refuge"), ("power", "run"), ("mara", "lift")]:
        assert locked[a] == locked[b], (a, b)
    print(f"{len(locked)} locked interiors of {len(ROOMS)}. Both security feeds and the ward match.")


def performances():
    takes = {}
    for name in ROOMS:
        path = OUT / "frames" / name / "acting.json"
        if not path.exists():
            continue
        take = json.loads(path.read_text())
        assert len(take) == ROOMS[name]
        for row in take:
            values = [v for k, v in row.items() if k != "head"] + row["head"]
            assert all(math.isfinite(x) for x in values), name
            assert -0.3 <= row["close"] <= 1 and 0 <= row["jaw"] < 8, name
        takes[name] = take
    for group in [("wake", "iris"), ("reach", "call", "floor"), ("ladder", "glasses"), ("ilya", "spoon")]:
        assert all(takes[n] == takes[group[0]] for n in group[1:]), group
        spans = [(a, b) for n, a, b, _, _ in timeline() if n in group]
        assert [i for a, b in spans for i in range(a, b)] == list(range(ROOMS[group[0]])), group
    mara = takes["wake"]
    assert mara[0]["close"] == 1 and 0.45 < mara[36]["close"] < 0.8
    assert mara[51]["close"] == 1 and mara[84]["close"] < 0.12
    assert mara[100]["close"] > 0.72 and mara[116]["close"] < 0.2
    for name in ["optics", "react", "dizzy", "brace", "stumble", "pause", "wake"]:
        take = takes[name]
        for control in ["close", "lookX", "jaw"]:
            values = [row[control] for row in take]
            assert max(values) - min(values) > 0.1, (name, control)
    print(
        f"{len(takes)} performances. Four multi-camera actions continuous, two-stage awakening verified."
    )


def verify():
    cameras()
    performances()
    events = list(timeline())
    total = events[-1][-1]
    check(FINAL, total)
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_chapters", "-show_streams", "-of", "json", FINAL]
        )
    )
    (audio,) = [s for s in meta["streams"] if s["codec_type"] == "audio"]
    assert abs(float(audio["duration"]) * FPS - total) < 1
    assert audio["channels"] == 2 and int(audio["sample_rate"]) == 48000
    marks = [(round(float(c["start_time"]) * FPS), c["tags"]["title"]) for c in meta["chapters"]]
    assert marks == [(a, CHAPTERS[name]) for name, _, _, a, _ in events if name in CHAPTERS]
    film = list(frames(FINAL))
    assert len(film) == total
    start = next(a for name, _, _, a, _ in events if name == "ladder")
    stop = next(a for name, _, _, a, _ in events if name == "stern")
    check(SCENE, stop - start)
    audio_duration = float(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=duration",
                "-of",
                "csv=p=0",
                SCENE,
            ]
        )
    )
    assert abs(audio_duration * FPS - (stop - start)) < 1
    scene = list(frames(SCENE))
    assert len(scene) == stop - start
    for i in range(12, len(scene), 12):
        error = ImageStat.Stat(ImageChops.difference(film[start + i], scene[i])).mean[0]
        if error > 2:
            raise ValueError(f"Incident diverges from film at frame {i}")
    samples = defaultdict(list)
    clock = None
    last = -1
    for name, start, end, a, b in events:
        if name in CLOCKS:
            clock = CLOCKS[name][0] * FPS - a
        if name == "backup":
            clock = None
        if clock is not None:
            assert a + clock > last, f"Non-monotonic clock at {name}"
            last = b - 1 + clock
        samples[name].append((start, end, a))
        if not any(ImageChops.difference(film[a], film[i]).getbbox() for i in range(a + 1, b)):
            raise ValueError(f"Still shot at {a}")
    worst = 0
    for name, spans in samples.items():
        reel = list(frames(REELS / (name + ".mp4")))
        for start, end, a in spans:
            assert 0 <= start < end <= len(reel)
            i = (start + end) // 2
            expected = reel[i]
            # The soft shadow below each title extends into the centre of the frame.
            if name in LABELS and not (name == "wake" and start):
                overlay = label(name).resize(expected.size, Image.Resampling.LANCZOS)
                fade = min(1, (i - start) / 9, (min(end - start, 86) - (i - start)) / 9)
                if fade > 0:
                    alpha = overlay.getchannel("A").point(lambda x: x * fade)
                    expected = Image.composite(overlay.convert("L"), expected, alpha)
            diff = ImageChops.difference(expected, film[a + i - start]).crop((0, 11, 120, 34))
            error = ImageStat.Stat(diff).mean[0]
            if error > 4:
                raise ValueError(f"Check shot {name} at {a}: {error:.1f}")
            worst = max(worst, error)
    print(
        f"{len(samples)} reels, {len(events)} cuts, {len(marks)} chapters, {total} frames, max mean luma difference {worst:.2f}"
    )


if __name__ == "__main__":
    verify()
