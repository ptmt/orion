"""Conform Cut 29 with the clean Cycles plates and its original editorial timing."""

import csv
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys

from finish_cut import FF, ROOT, REELS, WORK, timeline, sources, check, validate
from sets import CREW_INSERTS

sys.path.insert(0, str(ROOT / "film/crew"))
from picture import OUT, MOVIE, retime

OUTPUT = WORK / "v29"
TARGET = MOVIE.with_name(MOVIE.stem + "-180.mp4")


def stream_hash(path, track):
    return sp.check_output([*FF, "-i", path, "-map", track, "-c", "copy", "-f", "hash", "-"])


def main():
    OUTPUT.mkdir(exist_ok=True, parents=True)
    crew = timeline(29)
    plates = sources()
    assert set(crew) == set(timeline(28)) | CREW_INSERTS
    total = sum(crew.values())
    original, chapters = check(MOVIE, total)
    script = json.loads((OUT / "conform.json").read_text())
    lines = (OUT / "picture.ffconcat").read_text().splitlines()[1:]
    paths = []
    for name in {plate[0] for plate in plates.values()}:
        validate(name)
    with (OUTPUT / "sources.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["shot", "start", "frames", "source_angle", "edit", "source"])
        first = 0
        for (k, n), line in zip(crew.items(), lines, strict=True):
            token, path = shlex.split(line)
            assert token == "file" and Path(path).stem == k
            path = OUT / path
            mode = script[k]["mode"]
            if k in plates:
                assert plates[k][2] == n and mode in ("old", "linear")
                path = REELS / "clean" / (k + ".mp4")
                check(path, n)
                if mode == "linear":
                    points = script[k]["source_frames"]
                    assert len(points) == n and 0 <= min(points) < max(points) < n - 1
                    dest = OUTPUT / path.name
                    tmp = dest.with_suffix(".part.mp4")
                    latest = max(p.stat().st_mtime for p in (path, OUT / "conform.json"))
                    if not dest.exists() or dest.stat().st_mtime < latest:
                        retime(k, tmp, points, source=path)
                        check(tmp, n)
                        tmp.replace(dest)
                    check(dest, n)
                    path = dest
                    print("Retimed", k, n, flush=True)
            else:
                check(path, n)
            paths.append(path)
            writer.writerow(
                [k, first, n, 180 if k in plates else "", mode, path.relative_to(ROOT)]
            )
            first += n
    order = OUTPUT / "picture.ffconcat"
    # Derive cuts from the frame clock. MP4 container durations can be rounded
    # to milliseconds even when the video has an exact 24 fps time base.
    with order.open("w") as fh:
        fh.write("ffconcat version 1.0\n")
        first = 0
        for path, n in zip(paths, crew.values(), strict=True):
            us = round((first + n) * 1_000_000 / 24) - round(first * 1_000_000 / 24)
            fh.write(f"file {shlex.quote(str(path))}\nduration {us / 1_000_000:.6f}\n")
            first += n
    tmp = OUTPUT / "master.part.mp4"
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            order,
            "-i",
            MOVIE,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map",
            "1:s:0",
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            "-c",
            "copy",
            "-disposition:s:0",
            "0",
            "-movie_timescale",
            "48000",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    streams, marks = check(tmp, total)
    assert abs(float(streams[0]["duration"]) - total / 24) < 0.000001
    assert marks == chapters
    for i, track in [(1, "0:a:0"), (2, "0:s:0")]:
        assert streams[i]["tags"]["language"] == "eng"
        assert streams[i]["duration"] == original[i]["duration"]
        assert stream_hash(tmp, track) == stream_hash(MOVIE, track)
    sp.run([*FF, "-i", tmp, "-f", "null", "-"], check=True)
    tmp.replace(TARGET)
    print("Verified", TARGET.name, total, len(marks), flush=True)


if __name__ == "__main__":
    main()
