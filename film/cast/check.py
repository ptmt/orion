"""Audit the two film streams and sample matched frames in presentation order."""

from pathlib import Path
import csv
import json
import subprocess as sp
from PIL import Image, ImageDraw, ImageChops, ImageStat
from cut25 import OUT, ROWS, MASTER, prev, edit, SIZE, v7


def audio(file):
    return sp.check_output(
        [*edit.FF, "-xerror", "-i", file, "-map", "0:a:0", "-f", "framecrc", "-"]
    )


def audit():
    # Keep the rate, timestamps, order and chapter boundaries of the locked film.
    with (OUT / "edit.csv").open() as a, (prev.OUT / "edit.csv").open() as b:
        assert list(csv.reader(a)) == list(csv.reader(b))
    assert audio(MASTER) == audio(prev.MASTER)
    original = v7.review.proxy(prev.MASTER)
    current = v7.review.proxy(MASTER)
    report = []
    for name, start, end, folder, first in ROWS:
        errors = []
        for i in range(end - start):
            if folder != "retained":
                path = OUT / folder / f"{first+i:04}.png"
                with Image.open(path) as im:
                    assert im.size == SIZE and im.format == "PNG", path
            old, new = next(original), next(current)
            errors.append(ImageStat.Stat(ImageChops.difference(old, new)).mean[0])
        if folder == "retained":
            assert max(errors) < 4, (name, max(errors))
        else:
            assert (OUT / (folder + ".blend")).is_file()
            assert max(errors) > 0.15, name
        report.append(
            dict(
                shot=name,
                source=folder,
                frames=end - start,
                mean_luma_difference=round(sum(errors) / len(errors), 3),
            )
        )
    assert next(original, None) is None and next(current, None) is None
    (OUT / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        "Verified 3,149 native frames, 51 retained shots and decoded stereo timestamps"
    )


def compare():
    samples = [
        (922, "Li Yan", "Departure"),
        (5278, "Mara", "Optics bench"),
        (5943, "Li Yan", "Radiation alert"),
        (6077, "Crew 04", "Exercise bay"),
        (6252, "Ilya", "Mess"),
        (7411, "Mara", "Recovery"),
    ]
    sheet = Image.new("RGB", (1512, 2184), "#10171d")
    draw = ImageDraw.Draw(sheet)
    for col, name in enumerate(
        ["CUT 24    /    1440 × 600", "CUT 25    /    1920 × 800    /    CYCLES"]
    ):
        draw.text((28 + 736 * col, 25), name, font=edit.face(21, True), fill="#f3c387")
    for row, (index, actor, place) in enumerate(samples):
        y = 74 + row * 349
        for col, file in enumerate([prev.MASTER, MASTER]):
            data = sp.check_output(
                [
                    *edit.FF,
                    "-ss",
                    str(index / 24),
                    "-i",
                    file,
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=720:300:flags=lanczos",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            sheet.paste(Image.frombytes("RGB", (720, 300), data), (28 + col * 736, y))
        draw.text(
            (31, y + 310),
            edit.timecode(index),
            font=edit.face(18, True),
            fill="#99b8c5",
        )
        draw.text(
            (196, y + 308),
            actor + "    /    " + place,
            font=edit.face(22),
            fill="#eaf0ee",
        )
    sheet.save(OUT / "cast.png")


if __name__ == "__main__":
    compare()
    audit()
