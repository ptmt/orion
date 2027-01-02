"""Review the decoded release, including the contact frames and four internal cuts."""

from array import array
import re
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont, ImageChops
from cut30 import OUT, ROOT, at, tc, chapters, shots, total, MOVIE, cues
from finish import verify, FF


def check_story():
    script = (ROOT / "plot.md").read_text()
    marks = re.findall(r"^\*\*(\d\d:\d\d:\d\d) · (.*?)\*\*$", script, re.M)
    assert marks == [(tc(f), title) for f, title in chapters]
    assert len(shots) == 156 and total == 9840 and len(chapters) == 17
    assert len(list(cues())) == 25
    assert at["near"] < at["miss19"] < at["clear"]
    assert at["sent17"] - at["black"] == 12
    assert all(
        not re.search("[А-Яа-яЁё]", t) for t in (script, (OUT / "captions.srt").read_text())
    )


def listen(path):
    pcm = array(
        "h",
        sp.check_output(
            [*FF, "-i", path, "-map", "0:a:0", "-ar", "48000", "-ac", "2", "-f", "s16le", "-"]
        ),
    )
    assert 0 <= len(pcm) - total * 4000 < 2048
    for name, offset in [("still", 9), ("signal", 10), ("listen", 9), ("reply", 37)]:
        for f in (at[name] + offset, at[name] + offset + 11):
            peak = max(
                range(f - 2, f + 3), key=lambda j: max(map(abs, pcm[j * 4000 : (j + 1) * 4000]))
            )
            assert peak == f, (name, peak, f)
            print(name, tc(f), "audio attack on frame", peak)
    assert max(map(abs, pcm[(at["black"] + 2) * 4000 : (at["sent17"] - 2) * 4000])) < 32


def board():
    # The Cut 29 socket, D1 watch, D4 door and console have two lenses each.
    cuts = {"torque": 45, "watch": 71, "door": 22, "console": 49}
    marks = {}
    for s in shots:
        points = [s.first]
        if s.name in cuts:
            points.append(cuts[s.name])
        points.append(s.first + s.length)
        for i, (a, b) in enumerate(zip(points, points[1:])):
            assert b > a
            marks[s.start + a - s.first] = (
                s.start + (a + b) // 2 - s.first,
                s.name + (" / 2" if i else ""),
            )
    assert len(marks) == 160
    size = 384, 160
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 15)
    out = Image.new("RGB", (2000, 32 * 200), "#0d161c")
    draw = ImageDraw.Draw(out)
    # Choose the raised and the resting pad in each performance separately.
    picks = [
        at[k] + d
        for k, d in [
            ("still", 38),
            ("wave", 23),
            ("signal", 8),
            ("signal", 10),
            ("find", 34),
            ("wait", 43),
            ("black", -12),
            ("sent17", 14),
            ("place", 71),
            ("offer", 42),
            ("listen", 32),
            ("reply", 35),
            ("reply", 37),
            ("reply", 46),
            ("reply", 48),
        ]
    ]
    detail = Image.new("RGB", (1200, 1000), "#0d161c")
    detail_draw = ImageDraw.Draw(detail)
    tiles = []

    def paste(image, index, text, canvas, pen, cols):
        x, y = index % cols * 400 + 8, index // cols * 200 + 8
        canvas.paste(image, (x, y))
        pen.text((x + 1, y + 165), text, font=font, fill="#f7dec9")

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
        for f in range(total):
            buf = src.stdout.read(384 * 160 * 3)
            assert len(buf) == 384 * 160 * 3
            if f in marks:
                target, key = marks[f]
            if f == target or f in picks or at["black"] <= f < at["sent17"]:
                image = Image.frombytes("RGB", size, buf)
                if f == target:
                    paste(image, i, tc(f) + "  " + key, out, draw, 5)
                    i += 1
                if f in picks:
                    paste(image, picks.index(f), tc(f) + "  " + key, detail, detail_draw, 3)
                    tiles.append(image)
                if at["black"] <= f < at["sent17"]:
                    assert image.convert("L").getextrema()[1] < 5
        assert not src.stdout.read(1) and src.wait() == 0 and i == 160
    for i in [2, 11, 13]:
        delta = ImageChops.difference(tiles[i], tiles[i + 1]).convert("L")
        assert sum(delta.histogram()[25:]) > 600
    out.save(OUT / "boards.jpg", quality=93)
    detail.save(OUT / "contacts.jpg", quality=95)
    print(len(marks), "views and", len(picks), "detail frames verified")


if __name__ == "__main__":
    check_story()
    verify(MOVIE)
    listen(MOVIE)
    board()
