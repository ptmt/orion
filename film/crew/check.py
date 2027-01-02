"""Check the first and last steps of each travel, picture, chapter and speech timing."""

import json
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from timeline import AT, CUT, OLD, N, OUT, MOVIE, CHAPTERS, LINES, ROOT
from picture import check, LOCKS, TRAVEL, positions, FF
from shorts import MOMENTS


def timings():
    plot = (ROOT / "plot/four-aboard.md").read_text()
    for k, title in CHAPTERS.items():
        t = AT[k]
        assert f"{t//1440:02}:{t//24%60:02}:{t%24:02} · {title}" in plot, k
    assert sum(CUT.values()) == N == 10812
    assert len(AT) == len(CUT) and len(LINES) == 21
    for k in OLD:
        end = int(OLD[k]["timeline_out"])
        assert CUT[k] == end - int(OLD[k]["timeline_in"])
    curved = {k for k, m in TRAVEL.items() if m["departure"] > 0.0001}
    assert curved == LOCKS, curved
    count = 0
    for k in CUT:
        points = positions(k)
        if not points:
            continue
        d = TRAVEL[k]["distance"]
        actual = [d[int(p)] + (d[int(p) + 1] - d[int(p)]) * (p - int(p)) for p in points]
        steps = [b - a for a, b in zip(actual, actual[1:])]
        assert len(points) == CUT[k] and min(steps) > 0 and max(steps) - min(steps) < 1e-8, k
        count += 1
    assert count == 39
    for i in range(CUT["passage"]):
        with Image.open(OUT / "passage" / f"{i:04d}.png") as im:
            assert im.size == (1440, 600)
    audio = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", OUT / "mix.wav"])
    )["streams"][0]
    assert (audio["channels"], audio["codec_name"], audio["time_base"], audio["duration_ts"]) == (
        2,
        "pcm_s24le",
        "1/48000",
        2000 * N,
    )
    print("Source and edit checks passed", flush=True)


def media():
    info = check(MOVIE, N)
    assert len(info["chapters"]) == len(CHAPTERS)
    assert all(
        v["tags"]["language"] == "eng"
        for v in info["streams"]
        if v["codec_type"] in ("audio", "subtitle")
    )
    encoded = sp.check_output([*FF, "-i", MOVIE, "-map", "0:s:0", "-f", "srt", "-"]).decode()
    for speaker in ("KAI", "MARA", "LI YAN", "ILYA", "ORION"):
        assert encoded.count(speaker) == sum(who.upper() == speaker for _, _, who, *_ in LINES)
    assert encoded.count("-->") == len(LINES)
    for k, (_, _, shots) in MOMENTS.items():
        path = MOVIE.with_name(f"Orion-Kai-{k}-v29.mp4")
        video, sound = json.loads(
            sp.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", path])
        )["streams"]
        n = sum(n for _, n in shots)
        assert (video["width"], video["height"], video["nb_frames"]) == (720, 1280, str(n))
        assert abs(float(sound["duration"]) - n / 24) < 0.002
    print("Film and vertical edits passed", flush=True)


def board():
    # Decode once in display order. Accurately sample every shot including the
    # second angles within the socket, watch, doorway and console reels.
    size = (384, 160)
    angles = {"torque": 45, "watch": 71, "door": 22, "console": 49}
    marks = {}
    for k, n in CUT.items():
        if k in angles:
            marks[AT[k] + angles[k] // 2] = k
            marks[AT[k] + (n + angles[k]) // 2] = k + " / 2"
        else:
            marks[AT[k] + n // 2] = k
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 16)
    out = Image.new("RGB", (2000, ((len(marks) + 4) // 5) * 200 + 20), "#0a1119")
    draw = ImageDraw.Draw(out)
    with sp.Popen(
        [
            *FF,
            "-i",
            MOVIE,
            "-vf",
            "scale=384:160",
            "-an",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    ) as src:
        i = 0
        for f in range(N):
            buf = src.stdout.read(384 * 160 * 3)
            assert len(buf) == 384 * 160 * 3, f
            if f not in marks:
                continue
            x, y = i % 5 * 400 + 8, i // 5 * 200 + 10
            out.paste(Image.frombytes("RGB", size, buf), (x, y))
            draw.text(
                (x + 3, y + 165),
                f"{f//1440:02}:{f//24%60:02}:{f%24:02}   {marks[f]}",
                fill="#e1eff8",
                font=font,
            )
            i += 1
        assert not src.stdout.read(1) and src.wait() == 0 and i == len(marks)
    out.save(OUT / "boards.jpg", quality=92)
    print(i, "views verified")


if __name__ == "__main__":
    timings()
    media()
    board()
