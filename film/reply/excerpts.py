"""Publish scene reviews from the same reels and PCM as the long cut."""

import shlex
import subprocess as sp
from cut30 import OUT, MOVIE, at, total, shots, cues, stamp
from finish import FF, check, develop, audit_exteriors


def excerpt(name, start, end):
    # Copy the compressed reels on their IDR boundaries. Cut the PCM before AAC.
    frames = end - start
    order = OUT / f"{name}.ffconcat"
    subs = OUT / f"{name}.srt"
    tmp = OUT / f"{name}.part.mp4"
    dest = MOVIE.with_name(f"Orion-{name}-v30.mp4")
    with order.open("w") as f:
        print("ffconcat version 1.0", file=f)
        for s in shots:
            if start <= s.start < end:
                path, _, _ = develop(s)
                us = round((s.end - start) * 1e6 / 24) - round((s.start - start) * 1e6 / 24)
                print(f"file {shlex.quote(str(path))}\nduration {us/1e6:.6f}", file=f)
    lines = sorted((a - start, b - start, line) for a, b, line in cues() if start <= a < end)
    assert all(0 <= a < b <= frames for a, b, _ in lines)
    subs.write_text(
        "".join(
            f"{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n\n"
            for i, (a, b, text) in enumerate(lines, 1)
        )
    )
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
            subs,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-af",
            f"atrim=start_sample={start*2000}:end_sample={end*2000},asetpts=PTS-STARTPTS",
            "-metadata:s:a:0",
            "language=eng",
            "-metadata:s:s:0",
            "language=eng",
            "-c:s",
            "mov_text",
            "-disposition:s:0",
            "0",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    streams, _ = check(tmp, frames)
    assert abs(float(streams[1]["duration"]) - frames / 24) < 0.001
    assert (
        sp.check_output([*FF, "-i", tmp, "-map", "0:s:0", "-f", "srt", "-"]).decode().strip()
        == subs.read_text().strip()
    )
    sp.run([*FF, "-i", tmp, "-f", "null", "-"], check=True)
    tmp.replace(dest)
    print(dest.name, frames, "frames", len(lines), "captions")


if __name__ == "__main__":
    audit_exteriors()
    excerpt("departure", at["limb"], at["escort"])
    excerpt("track", at["find"], at["replay"])
    excerpt("reply", at["burn21"], total)
