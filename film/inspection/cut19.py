"""Conform the Scout 02 replay and keep the Cut 17 sync points."""

from array import array
import json
from math import hypot, radians, tan
from pathlib import Path
import sys
import wave
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/locked"))
import cut17 as prev
from cut17 import MOVIES, N, edit, v6, v7, at, fade

OUT = ROOT / "renders/voyage19"
MASTER = MOVIES / "Orion-voyage-v19.mp4"
CUT = [("miss19" if key == "miss" else key, a, b) for key, a, b in prev.CUT]
MARKS = prev.MARKS
REELS = OUT / "reels"
FINAL = OUT / "final"
FONT = "/System/Library/Fonts/Menlo.ttc"
PALE, GREY, ICE, AMBER = "#d8e6e9", "#98b0c1", "#80dfda", "#ffb465"


def sources():
    return [REELS / "miss19.mp4" if p.stem == "miss" else p for p in prev.sources()]


def hud(i, track):
    image = Image.open(OUT / "raw" / f"{i+1:04d}.png").convert("RGB")
    draw_hud(image, i, track)
    image.save(FINAL / f"{i+1:04d}.png", compress_level=1)


def draw_hud(image, i, track, left="SCOUT 02   /   TRACK M–17", right="PASSAGE REPLAY   /   SLOW MOTION"):
    draw = ImageDraw.Draw(image, "RGBA")

    def text(x, y, label, size=18, colour=PALE, align="lm"):
        draw.text(
            (x, y),
            label,
            font=ImageFont.truetype(FONT, size),
            anchor=align,
            fill=colour,
        )

    text(61, 49, left)
    text(1382, 49, right, align="rm")
    text(80, 553, "REC", 17)
    if i % 24 < 17:
        draw.ellipse((60, 548, 70, 558), fill="#ff754c")
    text(1380, 553, f"T + {i//24:02}.{i%24:02}", 16, GREY, "rm")
    if track is not None:
        text(155, 553, "INSPECTION LIGHTS", 16, GREY)
        status = "OFF" if i < 12 else "BOW" if i < 21 else "ON"
        text(337, 553, status, 16, ICE if i >= 12 else GREY)
        rx, ry = track[i]
        # The replay uses the original 35 degree vertical field and a 1 m bounding sphere.
        depth = (
            (-11 + 83 * i / 95) * 27 + 33.55 * 39 - 4 * (3.88 + 0.67 * i / 95)
        ) / hypot(27, 39, 4)
        radius = round(300 / tan(radians(35) / 2) / depth) + 2
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = 720 + a * 687, 300 + b * 275
            draw.line(
                [(x - 28 * a, y), (x, y), (x, y - 28 * b)], fill="#b2c8ce98", width=2
            )
            if track is not None and 64 < rx < 1376:
                x, y = round(rx + a * radius), round(ry + b * radius)
                arm = round(radius * 0.41)
                draw.line(
                    [(x - a * arm, y), (x, y), (x, y - b * arm)], fill=AMBER, width=2
                )


def compare():
    board = Image.new("RGB", (960, 2 * 454), "#080c10")
    draw = ImageDraw.Draw(board)
    for row, (i, title) in enumerate(
        [(10, "01   /   SUN ONLY"), (28, "02   /   SUN + INSPECTION LIGHTS")]
    ):
        image = Image.open(OUT / "raw" / f"{i:04d}.png").convert("RGB")
        board.paste(image.crop((480, 132, 1440, 586)), (0, 454 * row))
        draw.text(
            (27, 454 * row + 25),
            title,
            font=ImageFont.truetype(FONT, 17),
            fill=ICE if row else PALE,
        )
    board.save(OUT / "lights.png")
    pair = Image.new("RGB", (1440, 1304), "#080e13")
    for row, (i, status) in enumerate([(10, "OFF"), (28, "ON")]):
        y = 652 * row
        label = ImageDraw.Draw(pair)
        label.text(
            (28, y + 15),
            "SCOUT 02   /   165 mm     H1 EXTERNAL SHELL",
            font=ImageFont.truetype(FONT, 18),
            fill=PALE,
        )
        label.text(
            (1412, y + 15),
            "INSPECTION LIGHTS   /   " + status,
            font=ImageFont.truetype(FONT, 18),
            anchor="rt",
            fill=ICE if row else GREY,
        )
        with Image.open(OUT / f"optic-{i}.png") as detail:
            pair.paste(detail, (0, y + 52))
    pair.save(OUT / "shell.png")
    # Measure changes at the spine, hull and shield independently of the overlay.
    for title, box in [
        ("Bow", (848, 285, 950, 413)),
        ("Shell", (1082, 238, 1221, 360)),
        ("Screen", (671, 307, 789, 451)),
    ]:
        scores = []
        for i in [10, 18, 28]:
            image = Image.open(OUT / "raw" / f"{i:04d}.png").convert("L").crop(box)
            if i == 10:
                ref = image
            else:
                scores.append(ImageStat.Stat(ImageChops.difference(image, ref)).mean[0])
        print(title, "mean absolute differences", scores)
        if title == "Bow":
            assert scores[0] > 2
        if title == "Shell":
            assert scores[1] > scores[0] + 4
        if title == "Screen":
            assert max(scores) < 2


def build():
    REELS.mkdir(exist_ok=True)
    FINAL.mkdir(exist_ok=True)
    track = json.loads((OUT / "track.json").read_text())
    assert len(track) == 96
    compare()
    for i in range(96):
        hud(i, track)
    v7.takes("final", [("miss19", 96)], work=OUT)
    files = sources()
    names = [p.stem for p in files]
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7094 and len(CUT) == 98 and names.count("miss19") == 1
    assert at(CUT, "miss19") == at(prev.CUT, "miss") == 3612
    with wave.open(str(prev.SOUND), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000) and w.getnframes() == total * 2000
        pcm = array("h", w.readframes(w.getnframes()))
    clips = []
    for part, key in [("inspection", "miss19"), ("deflection", "bow17")]:
        movie = MOVIES / f"Orion-{part}-v19.mp4"
        a, b = at(CUT, key), at(CUT, "inbound")
        audio = pcm[a * N : b * N]
        fade(audio, [0, len(audio)])
        v7.publish(
            movie,
            files[names.index(key) : names.index("inbound")],
            audio,
            0,
            b - a,
            work=OUT,
        )
        clips.append((movie, a, b - a))
    v6.mux(MASTER, files, prev.SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)


if __name__ == "__main__":
    build()
