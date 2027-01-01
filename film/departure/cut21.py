"""Conform Cut 21. Preserve all earlier action cues relative to their original shots."""

import sys
import wave
import subprocess as sp
from pathlib import Path
from array import array
from random import Random
from math import sin, exp, tau
from PIL import Image, ImageDraw, ImageFilter, ImageStat, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/telephoto"))
import cut20 as prev
from cut20 import MOVIES, N, edit, v6, v7, at, fade

OUT = ROOT / "renders/voyage21"
REELS = OUT / "reels"
CACHE = OUT / "cache"
for folder in [REELS, CACHE]:
    folder.mkdir(exist_ok=True)
MASTER = MOVIES / "Orion-voyage-v21.mp4"
SOUND = OUT / "mix.wav"
LENGTH = dict(release=168, ignite=96, alone=144, burn=86, stern=93, depart=132)
INSERT = [("release21", 0, 168), ("ignite21", 0, 96)]
ADDED = sum(n for _, _, n in INSERT)
CUT = []
for key, lo, hi in prev.CUT:
    if key == "outpost18":
        CUT.extend(INSERT)
    if key in LENGTH:
        assert hi - lo == LENGTH[key]
        CUT.append((key + "21", 0, hi - lo))
    else:
        CUT.append((key, lo, hi))
MARKS = {k + "21" if k in LENGTH else k: v for k, v in prev.prev.MARKS.items()}
MARKS.update(release21="Departure from Earth Orbit")
TITLES = {
    "release": ("EARTH ORBIT     /     STATION 04", "Departure"),
    "ignite": ("LATER     /     OUTBOUND", "Main engine start"),
    "alone": ("MISSION DAY 72     /     127 AU FLOWN", "Interstellar space"),
    **{k: edit.LABELS[k] for k in ("burn", "stern", "depart")},
}


def develop(key):
    count = LENGTH[key]
    folder = OUT / ("graded" if key in ("ignite", "alone") else "frames") / key
    dest = OUT / "final" / key
    dest.mkdir(parents=True, exist_ok=True)
    edit.LABELS[key] = TITLES[key]
    label = edit.label(key)
    for i in range(count):
        raw = folder / f"{i+1:04d}.png"
        path = dest / raw.name
        if path.exists() and path.stat().st_mtime > max(
            Path(__file__).stat().st_mtime, raw.stat().st_mtime
        ):
            continue
        with Image.open(raw) as frame:
            im = frame.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
        # Keep titles clear of the mechanical action at the head and tail.
        hold = {"release": 108, "alone": 121, "depart": 128}.get(key, count - 2)
        alpha = max(0, min(i / 7, 1, (hold - i) / 11))
        if alpha:
            im.paste(label, (0, 0), label.getchannel("A").point(lambda a: a * alpha))
        im.save(path, compress_level=1)
    v7.takes(dest, [(key + "21", count)], work=OUT)


def crop(path, offset, n, key):
    dst = CACHE / (key + ".mp4")
    if not dst.exists() or dst.stat().st_mtime < path.stat().st_mtime:
        sp.run(
            [
                *edit.FF,
                "-ss",
                str(offset / 24),
                "-i",
                path,
                "-frames:v",
                str(n),
                *edit.ENC,
                dst,
            ],
            check=True,
        )
    edit.check(dst, n)
    return dst


def sources():
    files = []
    for p in prev.prev.sources():
        key = p.stem
        if key == "prime18":
            files.append(prev.PRIME)
        elif key == "outpost18":
            files.extend(REELS / (name + ".mp4") for name, _, _ in INSERT)
            files.append(p)
        elif key == "alone":
            files.append(REELS / "alone21.mp4")
        elif key == "tour":
            files.extend([REELS / "burn21.mp4", crop(p, 86, 72 + 90, "decks")])
        elif key == "cutoff":
            files.extend(
                [
                    REELS / "stern21.mp4",
                    crop(p, 93, 97, "console"),
                    REELS / "depart21.mp4",
                ]
            )
        else:
            files.append(p)
    return files


def foley():
    # Mount vibration at the station, then a cut to the hull pickup at start.
    rng = Random(21)
    out = array("h")
    low = high = 0
    for i in range(ADDED * 2000):
        t = i / 48000
        low = 0.991 * low + 0.134 * rng.uniform(-1, 1)
        high = 0.87 * high + 0.493 * rng.uniform(-1, 1)
        if t < 7:
            signal = (low * 1050 + high * 185) * min(1, (7 - t) * 2)
        elif t >= 8:
            u = t - 8
            signal = (low * 1580 + high * 132) * min(1, u * 7) + 2600 * exp(
                -9 * u
            ) * sin(tau * 68 * u)
        else:
            signal = 0
        out.extend((round(signal * 0.97), round(signal * 1.03)))
    fade(out, [0, len(out)], 4800)
    return out


def audio(total):
    with wave.open(str(prev.SOUND), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    idx = at(prev.CUT, "outpost18") * N
    fade(pcm, [idx], 1440)
    pcm[idx:idx] = foley()
    assert len(pcm) == total * N
    v7.save(SOUND, pcm)
    return pcm


def build():
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7358 and len(CUT) == 100
    for name in (
        "outpost18",
        "prime20",
        "miss19",
        "pulseD4",
        "fall17",
        "rail17",
        "console",
    ):
        assert at(CUT, name) == at(prev.CUT, name) + ADDED
    pcm = audio(total)
    files = sources()
    names = [p.stem for p in files]
    clips = []
    for label, first, last in [
        ("departure", "limb", "outpost18"),
        ("launch", "release21", "outpost18"),
        ("flight", "alone21", "decks"),
        ("cutoff", "stern21", None),
    ]:
        movie = MOVIES / f"Orion-{label}-v21.mp4"
        a = at(CUT, first)
        b = at(CUT, "optics" if last == "decks" else last) if last else total
        sound = pcm[a * N : b * N]
        fade(sound, [0, len(sound)])
        reels = files[names.index(first) : names.index(last) if last else None]
        v7.publish(movie, reels, sound, 0, b - a, work=OUT)
        clips.append((movie, a, b - a))
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    labels = dict(
        release21="Station 04",
        ignite21="Ignition",
        alone21="127 AU",
        burn21="Tank inspection",
        stern21="Main drive",
        depart21="Coast",
        prime20="1,200 mm",
    )
    v7.review.proof(
        MASTER,
        CUT,
        labels,
        OUT / "boards.jpg",
        5,
        edition="CUT  21",
        offsets={"alone21": 112, "burn21": 58, "depart21": 22},
    )
    # Compare every untouched shot against the earlier cut, including the two
    # interior clips and bridge screen extracted from longer source reels.
    before = list(v7.review.proxy(prev.MASTER))
    after = list(v7.review.proxy(MASTER))
    for k, _, _, a, b in edit.timeline(prev.CUT):
        if k in LENGTH:
            continue
        offset = ADDED if a >= at(prev.CUT, "outpost18") else 0
        err = max(
            ImageStat.Stat(ImageChops.difference(before[i], after[i + offset])).mean[0]
            for i in range(a, b)
        )
        assert err < 1.6, (k, err)
    print("All 94 retained shots match the previous edit", flush=True)


if __name__ == "__main__":
    for key in sys.argv[1:] or LENGTH:
        develop(key)
    if len(sys.argv) == 1:
        build()
