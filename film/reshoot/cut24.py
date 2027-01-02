"""Conform the refit against the locked Cut 23 timeline and original stereo mix."""

from array import array
import csv
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import wave

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "weight"))
import cut23 as prev
from cut23 import edit, v6, v7, MOVIES, N, MARKS, fade

OUT = prev.OUT.parent / "voyage24"
REELS = OUT / "reels"
MASTER = MOVIES / "Orion-voyage-v24.mp4"
SOUND = OUT / "mix.wav"
SPANS = [(806, 1142), (1190, 1310), (1896, 2148), (5246, 7444), (7537, 7634)]
CLIPS = {
    "launch": (638, 1310),
    "watch": (1896, 2148),
    "incident": (5246, 7444),
    "cutoff": (7444, 7766),
}
# Zero-based source trims in the EDL, one-based Blender image sequences.
BLENDER = {
    **{k: ("decks", f) for k, f in prev.prev.STARTS.items() if k != "home22"},
    "gravity23": ("gravity", 1),
    "home23": ("returning", 1),
    "watch": ("watch", 1),
    "yanview": ("portrait", 1),
    "ilyaview": ("portrait", 57),
    "pulseD4": ("alarm", 1),
    "shelter": ("alarm", 42),
    "localB": ("alarm", 92),
    "shaft": ("descent", 1),
    "landing": ("descent", 72),
    "door": ("descent", 136),
    "grip17": ("grip", 111),
    "reach17": ("contact", 1),
    "send17": ("contact", 22),
    "fall17": ("contact", 56),
    "wrist17": ("contact", 83),
    "sent17": ("contact", 109),
    "berths": ("ward", 1),
    "meter": ("ward", 83),
    "rail17": ("bedside", 1),
    "weeks12": ("bedside", 40),
    "arm17": ("bedside", 109),
    "povB1": ("bedside", 166),
    "awake": ("awake", 1),
    "console": ("console", 1),
}


def inside(a, b):
    return any(lo <= a and b <= hi for lo, hi in SPANS)


def sources():
    for k, lo, hi, a, b in edit.timeline(prev.CUT):
        if inside(a, b):
            folder, first = BLENDER.get(k, (f"rooms/{k}", 0))
            ext = "png" if k in BLENDER else "jpg"
            yield k, a, b, folder, first + lo, ext
        else:
            yield k, a, b, prev.MASTER.name, a, "mp4"


ROWS = list(sources())
# Every reel is self-contained, including the two separate sides of the blink.
CUT = [
    ("return" if k == "wake" and first else k, 0, b - a)
    for k, a, b, _, first, _ in ROWS
]
assert len(CUT) == len({k for k, _, _ in CUT}) == 108
assert sum(inside(a, b) for _, a, b, *_ in ROWS) == 55
assert sum(b - a for _, a, b, *_ in ROWS if inside(a, b)) == 3003


def clocks():
    # Keep the ship clocks running through trims inside each continuous action.
    result = {}
    for k, lo, hi, a, b in edit.timeline():
        if k in edit.CLOCKS:
            seconds, deck = edit.CLOCKS[k]
            zero = a
        if k in {
            "react",
            "brace",
            "run",
            "pause",
            "dizzy",
            "ilya",
            "spoon",
            "stumble",
            "mara",
        }:
            result[k] = (24 * seconds + a - zero - lo, deck)
    for k, a, b, folder, first, ext in ROWS:
        if k == "shaft":
            result[k] = (37 * 24 - first, "D2")
        if k in ("landing", "grip17", "door") or folder == "contact":
            start, seconds = (6441, 261) if k in ("landing", "grip17") else (6505, 307)
            result[k] = (24 * seconds + a - start - first, "D4")
    return result


CLOCKS = clocks()


def expose(path, key, first, count, files):
    title = edit.label("wake") if key == "wake" and first == 0 else None
    if key == "lens22":
        anchor = json.loads((prev.prev.OUT / "anchor.json").read_text())
    grade = "vignette=PI/6" if key in BLENDER else "eq=contrast=1.025:saturation=0.93"
    if key == "awake":
        grade += ",eq=saturation=0.69:gamma=1.02:gamma_b=1.06"
    command = [
        *edit.FF,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1440x600",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        grade,
        *edit.ENC,
        path,
    ]
    with sp.Popen(command, stdin=sp.PIPE) as encoder:
        for i, file in enumerate(files):
            with Image.open(file) as raw:
                if key == "lens22":
                    frame = prev.prev.glasses(raw, anchor, i)
                else:
                    frame = raw.convert("RGB")
                    if frame.size != (1440, 600):
                        frame = frame.resize((1440, 600), Image.Resampling.LANCZOS)
            if key in CLOCKS:
                base, deck = CLOCKS[key]
                tile = edit.clock_plate((base + first + i) // 24, deck)
                frame.paste(tile, (54, 34), tile)
            if key in edit.FEEDS:
                edit.recorder(frame, key, i)
            if title:
                alpha = min(1, i / 9, (count - i) / 9)
                frame.paste(
                    title, (0, 0), title.getchannel("A").point(lambda x: x * alpha)
                )
            if key == "wake" and first and i >= count - 15:
                frame = frame.point(lambda x: x * (count - 1 - i) / 15)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(key)


def develop(row, name, partial):
    k, a, b, folder, first, ext = row
    final = REELS / (name + ".mp4")
    tmp = final.with_suffix(".part.mp4")
    files = (
        [prev.MASTER]
        if ext == "mp4"
        else [OUT / folder / f"{i:04d}.{ext}" for i in range(first, first + b - a)]
    )
    if partial and any(not p.exists() for p in files):
        return
    stamp = max(p.stat().st_mtime for p in files + [Path(__file__)])
    if not final.exists() or stamp > final.stat().st_mtime:
        print(name, a, b, folder, flush=True)
        if ext == "mp4":
            # Every retained edit in the locked master starts on an IDR.
            sp.run(
                [
                    *edit.FF,
                    "-ss",
                    str(a / 24),
                    "-i",
                    prev.MASTER,
                    "-map_chapters",
                    "-1",
                    "-map",
                    "0:v:0",
                    "-frames:v",
                    str(b - a),
                    "-c:v",
                    "copy",
                    tmp,
                ],
                check=True,
            )
        else:
            expose(tmp, k, first, b - a, files)
        edit.check(tmp, b - a)
        tmp.replace(final)
    return final


def verify(total, clips):
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    old = list(v7.review.proxy(prev.MASTER))
    new = list(v7.review.proxy(MASTER))
    assert len(old) == len(new) == total
    for k, a, b, *_ in ROWS:
        changed = sum(
            bool(ImageChops.difference(old[i], new[i]).getbbox()) for i in range(a, b)
        )
        assert changed >= 0.95 * (b - a) if inside(a, b) else changed == 0, (
            k,
            a,
            b,
            changed,
        )
    print(
        "55 interiors replaced, 53 retained shots match at proxy resolution", flush=True
    )


def build(partial=False):
    REELS.mkdir(parents=True, exist_ok=True)
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7766
    with (OUT / "sources.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["shot", "timeline_in", "timeline_out", "source", "first_frame", "type"]
        )
        writer.writerows(ROWS)
    files = [develop(row, k, partial) for row, (k, _, _) in zip(ROWS, CUT, strict=True)]
    if partial:
        return
    shutil.copyfile(prev.SOUND, SOUND)
    with wave.open(str(SOUND), "rb") as w:
        pcm = array("h", w.readframes(w.getnframes()))
    assert len(pcm) == total * N
    clips = []
    for part, (start, end) in CLIPS.items():
        path = MOVIES / f"Orion-{part}-v24.mp4"
        select = [p for p, (_, a, b, *_) in zip(files, ROWS) if start <= a and b <= end]
        track = pcm[start * N : end * N]
        fade(track, [0, len(track)])
        v7.publish(path, select, track, 0, end - start, work=OUT)
        clips.append((path, start, end - start))
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    verify(total, clips)
    v7.review.proof(
        MASTER,
        CUT,
        {**prev.LABELS, "return": "Mara wakes"},
        OUT / "boards.jpg",
        5,
        edition="CUT  24",
        offsets={"gravity23": 65, "pulseD4": 33, "power": 24},
    )


if __name__ == "__main__":
    build("--available" in sys.argv)
