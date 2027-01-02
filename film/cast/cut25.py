"""Conform the 1,920 x 800 Cycles unit and the retained shots to the locked mix."""

from array import array
import csv
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import wave
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reshoot"))
import cut24 as prev
from cut24 import CUT, MARKS, MOVIES, edit, v6, v7, N, fade

OUT = prev.OUT.parent / "voyage25"
MASTER = MOVIES / "Orion-voyage-v25.mp4"
REELS = OUT / "reels"
SIZE = (1920, 800)
ENC = [*edit.ENC]
ENC[ENC.index("-crf") + 1] = "14"
CLIPS = {
    "assembly": (0, 230),
    "launch": (638, 1310),
    "watch": (1896, 2148),
    "incident": (5246, 7444),
}


def sources():
    for (name, _, length), (k, a, b, folder, first, ext) in zip(
        CUT, prev.ROWS, strict=True
    ):
        assert length == b - a
        if name in {"wave", "shield"}:
            folder, first = name, 142 if name == "wave" else 1
        elif ext == "mp4":
            folder, first = "retained", 0
        elif ext == "jpg":
            folder, first = ("wardSolo" if name == "ward" else name), 1
        yield name, a, b, folder, first


ROWS = list(sources())
assert len(ROWS) == 108 and sum(f != "retained" for _, _, _, f, _ in ROWS) == 57
assert sum(b - a for _, a, b, f, _ in ROWS if f != "retained") == 3149


def ar():
    # Keep the native pixels even beneath the translucent AR graphic.
    x, y = json.loads((prev.prev.prev.OUT / "anchor.json").read_text())
    sheet = Image.new("RGBA", (1440, 600))
    d = ImageDraw.Draw(sheet)
    green = "#89efdc"
    d.line([(x + 11, y), (1133, y), (1163, y - 30), (1163, 216)], fill=green, width=2)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), outline=green, width=2)
    d.rounded_rectangle((1028, 84, 1354, 216), 10, fill=(4, 16, 24, 201))
    d.rectangle((1028, 96, 1031, 204), fill=green)
    d.text((1049, 99), "AR   /   OPTICS  08", font=edit.face(20, True), fill=green)
    d.text((1049, 128), "Mount locked", font=edit.face(32), fill="#f7fcff")
    for i in range(6):
        result = sheet.copy()
        ImageDraw.Draw(result).text(
            (1049, 180),
            f"23.4 °C    {i/24:.2f} s ago",
            font=edit.face(19, True),
            fill="#c9dbe5",
        )
        yield result.resize(SIZE, Image.Resampling.LANCZOS)


def plates(k, n):
    if k == "lens22":
        return list(ar())
    if k in {"shield", "wake"}:
        return [edit.label(k).resize(SIZE, Image.Resampling.LANCZOS)]
    return []


def composite(k, src, tmp):
    # Plate coordinates in the older edit are at 1440 x 600. Only the
    # transparent drawings are resized. Cycles frames stay at camera size.
    _, a, b, folder, first, ext = next(
        row for row in prev.ROWS if row[0] == k or k == "return" and row[1] == 7390
    )
    grade = "vignette=PI/6"
    if k in edit.FEEDS:
        grade += ",hue=s=0.25,eq=gamma=1.14"
    cards = plates(k, len(src))
    cmd = [
        *edit.FF,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x800",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        grade,
        *ENC,
        tmp,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for i, path in enumerate(src):
            with Image.open(path) as raw:
                assert raw.size == SIZE, path
                frame = raw.convert("RGB")
            if k in prev.CLOCKS:
                base, deck = prev.CLOCKS[k]
                tile = edit.clock_plate((base + first + i) // 24, deck).resize(
                    (331, 55), Image.Resampling.LANCZOS
                )
                frame.paste(tile, (72, 45), tile)
            if k in edit.FEEDS:
                edit.recorder(frame, k, i)
            if cards:
                tile = cards[i % len(cards)]
                alpha = (
                    min(1, (i + 1) / 6, (len(src) - i) / 8)
                    if k == "lens22"
                    else min(1, i / 9, (min(len(src), 86) - i) / 9)
                )
                if alpha > 0:
                    frame.paste(
                        tile, (0, 0), tile.getchannel("A").point(lambda x: x * alpha)
                    )
            if k == "return" and i >= len(src) - 15:
                frame = frame.point(lambda x: x * (len(src) - 1 - i) / 15)
            if k == "shield" and i < 10:
                frame = frame.point(lambda x: x * i / 10)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(k)


def develop(row, partial):
    k, a, b, folder, first = row
    frames = b - a
    dst = REELS / (k + ".mp4")
    tmp = dst.with_suffix(".part.mp4")
    src = (
        [prev.REELS / dst.name]
        if folder == "retained"
        else [OUT / folder / f"{i:04d}.png" for i in range(first, first + frames)]
    )
    if partial and any(not p.exists() for p in src):
        return
    if not dst.exists() or dst.stat().st_mtime < max(
        f.stat().st_mtime for f in [*src, Path(__file__)]
    ):
        print(k, folder, frames, flush=True)
        if folder == "retained":
            sp.run(
                [
                    *edit.FF,
                    "-i",
                    src[0],
                    "-vf",
                    "scale=1920:800:flags=lanczos,setsar=1",
                    *ENC,
                    tmp,
                ],
                check=True,
            )
        else:
            composite(k, src, tmp)
        edit.check(tmp, frames)
        tmp.replace(dst)
    return dst


def build(partial):
    REELS.mkdir(parents=True, exist_ok=True)
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7766
    with (OUT / "sources.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["shot", "in", "out", "source", "first"])
        writer.writerows(ROWS)
    # Chapter titles are laid out in the original reference field.
    labels = {k: edit.label(k) for k in ("wake", "shield")}
    edit.W, edit.H = SIZE
    edit.label = labels.__getitem__
    files = [develop(row, partial) for row in ROWS]
    if partial:
        return
    sound = OUT / "mix.wav"
    shutil.copyfile(prev.SOUND, sound)
    with wave.open(str(sound), "rb") as w:
        pcm = array("h", w.readframes(w.getnframes()))
    assert len(pcm) == total * N
    clips = []
    for part, (start, end) in CLIPS.items():
        path = MOVIES / f"Orion-{part}-v25.mp4"
        select = [p for p, (_, a, b, *_) in zip(files, ROWS) if start <= a and b <= end]
        track = pcm[start * N : end * N]
        fade(track, [0, len(track)])
        v7.publish(path, select, track, 0, end - start, work=OUT)
        clips.append((path, start, end - start))
    v6.mux(MASTER, files, sound, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    v7.review.proof(
        MASTER,
        CUT,
        {**prev.prev.LABELS, "return": "Mara wakes"},
        OUT / "boards.jpg",
        5,
        edition="CUT  25",
        offsets={"gravity23": 65, "pulseD4": 33, "power": 24, "react": 13},
    )
    print("Verified 108 shots and four excerpts", flush=True)


if __name__ == "__main__":
    build("--available" in sys.argv)
