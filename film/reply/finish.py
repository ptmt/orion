"""Conform the clean exterior negatives and the new 24 fps interior cameras."""

import csv
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys
from PIL import Image
from cut30 import HERE, OUT, MOVIE, shots, export, total, ROOT, R, LENGTH, chapters, at, cues

sys.path.insert(0, str(HERE.parent / "exteriors"))
from finish_cut import FF, REELS, WORK, check, validate, sources, probe
from sets import CREW_INSERTS, RETAINED, REPLY_INSERTS, REPLY_INTERIORS, LUNAR
from exposure import OFFSETS

with (WORK / "v29/sources.csv").open() as f:
    archive = {r["shot"]: ROOT / r["source"] for r in csv.DictReader(f)}
folder = OUT / "reels"
folder.mkdir(exist_ok=True)
plates = sources()
assert set(archive) == set(plates) | CREW_INSERTS | RETAINED
assert set(at) == (set(archive) - {"taps22"}) | REPLY_INSERTS
assert len(set(at)) == len(shots)
assert set(plates) <= set(at)


def audit_exteriors():
    for name in sorted({p[0] for p in plates.values()}):
        directory = validate(name)
        profile = json.loads((directory / "settings.json").read_text())
        if name in LUNAR:
            assert tuple(profile["offsets"]) == OFFSETS
        lengths = [n for unit, _, n in plates.values() if unit == name]
        first = profile.get("start", 1)
        for i in range(first, first + sum(lengths)):
            with Image.open(directory / f"{i:04d}.png") as im:
                assert im.size == (3840, 1600) and im.format == "PNG"
    print("Validated", len(plates), "exterior reels", flush=True)


def negative(s):
    k = s.name
    if k in REPLY_INTERIORS:
        frames = OUT / "frames" / k
        settings = frames / "settings.json"
        m = json.loads(settings.read_text())
        assert (m["engine"], m["fps"], m["position"], m["samples"]) == (
            "CYCLES",
            24,
            "CENTER",
            16,
        )
        assert abs(m["shutter"] - (0.4 if k == "signal" else 0.5)) < 1e-6
        assert m["last"] - m["first"] + 1 == s.length and not s.first
        for i in range(m["first"], m["last"] + 1):
            frame = frames / f"{i:04d}.png"
            assert frame.stat().st_mtime < settings.stat().st_mtime + 1
            with Image.open(frame) as im:
                assert im.size == (1920, 800)
        src = ["-framerate", "24", "-start_number", str(m["first"]), "-i", frames / "%04d.png"]
        return src, settings, round(360 * m["shutter"])
    if k == "black":
        return ["-f", "lavfi", "-i", "color=c=black:s=1920x800:r=24"], Path(__file__), ""
    # Never substitute the frame blends from the 29 release for a native exposure.
    path = REELS / "clean" / (k + ".mp4") if k in plates else archive[k]
    check(path, LENGTH[k])
    return ["-i", path], path, 180 if k in plates else ""


def develop(s):
    inputs, path, angle = negative(s)
    if s.name not in REPLY_INSERTS and s.length == LENGTH[s.name]:
        return path, path, angle
    dest = folder / f"{s.name}-{s.first}-{s.length}.mp4"
    if not dest.exists() or dest.stat().st_mtime < max(
        path.stat().st_mtime, Path(__file__).stat().st_mtime
    ):
        tmp = dest.with_suffix(".part.mp4")
        filters = [
            f"trim=start_frame={s.first}:end_frame={s.first+s.length}",
            "setpts=PTS-STARTPTS",
            "setsar=1",
        ]
        if s.name == "reply":
            filters.append("fade=out:s=71:n=11")
        sp.run(
            [
                *FF,
                *inputs,
                "-vf",
                ",".join(filters),
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-threads",
                "5",
                "-crf",
                "12",
                "-pix_fmt",
                "yuv420p",
                tmp,
            ],
            check=True,
        )
        check(tmp, s.length)
        tmp.replace(dest)
    return dest, path, angle


def publish():
    export()
    audit_exteriors()
    order = OUT / "picture.ffconcat"
    with order.open("w") as f, (OUT / "sources.csv").open("w") as listing:
        writer = csv.writer(listing)
        writer.writerow(["shot", "start", "frames", "angle", "negative", "reel"])
        print("ffconcat version 1.0", file=f)
        for s in shots:
            path, src, angle = develop(s)
            info = check(path, s.length)[0][0]
            assert info["time_base"] == "1/12288"
            writer.writerow(
                [s.name, s.start, s.length, angle, src.relative_to(ROOT), path.relative_to(ROOT)]
            )
            us = round(s.end * 1e6 / 24) - round(s.start * 1e6 / 24)
            print(f"file {shlex.quote(str(path))}\nduration {us/1e6:.6f}", file=f)
    audio = probe(OUT / "mix.wav")[0][0]
    assert (audio["time_base"], audio["duration_ts"], audio["channels"]) == (
        "1/48000",
        total * 2000,
        2,
    )
    tmp = OUT / "master.part.mp4"
    sp.run(
        [
            *FF,
            "-safe",
            "0",
            "-f",
            "concat",
            "-i",
            order,
            "-i",
            OUT / "mix.wav",
            "-i",
            OUT / "captions.srt",
            "-i",
            OUT / "chapters.txt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-map_chapters",
            "3",
            "-map_metadata",
            "3",
            "-metadata:s:a:0",
            "language=eng",
            "-metadata:s:s:0",
            "language=eng",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-c:s",
            "mov_text",
            "-disposition:s:0",
            "0",
            # Keep long chapter durations inside the MP4 sample duration field.
            "-movie_timescale",
            "48000",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    verify(tmp)
    tmp.replace(MOVIE)


def verify(path):
    tracks, marks = check(path, total)
    assert len(marks) == len(chapters)
    for mark, (start, title) in zip(marks, chapters):
        assert (
            abs(float(mark["start_time"]) - start / 24) < 0.001 and mark["tags"]["title"] == title
        )
    a = next(t for t in tracks if t["codec_type"] == "audio")
    assert (
        a["channels"] == 2
        and a["sample_rate"] == "48000"
        and abs(float(a["duration"]) - total / 24) < 0.001
    )
    assert all(
        t["tags"]["language"] == "eng" for t in tracks if t["codec_type"] in {"audio", "subtitle"}
    )
    encoded = sp.check_output([*FF, "-i", path, "-map", "0:s:0", "-f", "srt", "-"]).decode()
    assert encoded.strip() == (OUT / "captions.srt").read_text().strip()
    pts = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts",
            "-of",
            "csv=p=0",
            path,
        ]
    ).splitlines()
    assert tracks[0]["time_base"] == "1/12288" and sorted(map(int, pts)) == list(
        range(0, total * 512, 512)
    )
    sp.run([*FF, "-i", path, "-f", "null", "-"], check=True)
    print("Verified", total, "frames", len(marks), "chapters", len(list(cues())), "captions")


if __name__ == "__main__":
    if "--prepare" in sys.argv:
        audit_exteriors()
        for shot in shots:
            if shot.name not in REPLY_INTERIORS:
                develop(shot)
    else:
        publish()
