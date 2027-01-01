"""Conform the lift, window and return on the current lunar-window edit."""

from array import array
from pathlib import Path
from math import sin, tau, exp, pi
from random import Random
import sys
import wave
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/window"))
import cut14 as prev
from cut14 import MOVIES, N, at, edit, v6, v7

OUT = ROOT / "renders/voyage15"
REELS = OUT / "reels"
MASTER = MOVIES / "Orion-voyage-v15.mp4"
LASER = MOVIES / "Orion-laser-v15.mp4"
EPISODE = MOVIES / "Orion-deflection-v15.mp4"
PARKED = {"escort", "unlock", "launch", "wing", "miss", "alone"}
TAKES = [("raise15", 96), ("iris15", 72), ("stow15", 96)]
SWAP = {"turret": "raise15", "shutter": "iris15"}
MARKS = prev.MARKS.copy()
MARKS["raise15"] = MARKS.pop("turret")
CUT = []
for key, lo, hi in prev.CUT:
    if key == "quiet":
        continue
    if key == "update":
        CUT.append(("stow15", 0, 96))
    CUT.append((SWAP.get(key, key), lo, hi))


def sources():
    files = []
    for path in prev.prev.sources():
        key = path.stem
        if key == "rise13":
            files.extend(prev.OUT / "reels" / (k + ".mp4") for k, _, _ in prev.STATION)
        elif key in PARKED or key in SWAP:
            files.append(REELS / (SWAP.get(key, key) + ".mp4"))
        elif key != "quiet":
            if key == "update":
                files.append(REELS / "stow15.mp4")
            files.append(path)
    return files


def develop():
    # Match the outbound English chapter plate. Keep the master frames text-free.
    edit.LABELS["raise15"] = ("FORWARD OPTICS     /     M-17", "Laser deflection")
    title = edit.label("raise15")
    cache = OUT / "cache/raise"
    cache.mkdir(parents=True, exist_ok=True)
    for f in range(1, 97):
        src = OUT / "boom" / f"{f:04d}.png"
        dst = cache / src.name
        if dst.exists() and dst.stat().st_mtime > max(
            src.stat().st_mtime, Path(__file__).stat().st_mtime
        ):
            continue
        with Image.open(src) as raw:
            frame = raw.convert("RGB")
            alpha = min(1, (f - 1) / 9, (96 - f) / 12)
            frame.paste(title, (0, 0), title.getchannel("A").point(lambda x: x * alpha))
            frame.save(dst, compress_level=1)
    v7.takes(cache, TAKES[:1], work=OUT)
    v7.takes("boom", TAKES[1:], work=OUT, start=97)


def fade(sound, edges, span=2400):
    for i in edges:
        for j in range(span):
            gain = sin(pi * j / (2 * span)) ** 2
            for b in (i + 2 * j, i - 2 * j - 2):
                if 0 <= b < len(sound):
                    for channel in (b, b + 1):
                        sound[channel] = round(sound[channel] * gain)


def return_sound():
    # Stereo structure-borne cues. The first catch is the pair of covers.
    # Motor speed follows the derivative of the same quintic as the lift.
    rng = Random(15)
    out = array("h")
    phase = rumble = 0
    for i in range(96 * 2000):
        frame = i / 2000
        u = min(1, max(0, (frame - 17) / 70))
        velocity = 16 * u * u * (1 - u) ** 2
        phase += tau * (77 + 120 * velocity) / 48000
        rumble += 0.024 * (rng.uniform(-1, 1) - rumble)
        value = (1.1 + 0.75 * velocity) * 3100 * rumble
        value += velocity * (1370 * sin(phase) + 377 * sin(phase * 3.23))
        if frame < 15:
            value += 750 * sin(pi * frame / 15) ** 2 * sin(tau * 286 * i / 48000)
        for start, gain in [(15, 5300), (87, 9500), (88.3, 3300)]:
            t = (frame - start) / 24
            if 0 <= t < 0.42:
                value += gain * (
                    exp(-25 * t) * sin(tau * 104 * t)
                    + 0.47 * exp(-52 * t) * sin(tau * 429 * t)
                    + 0.6 * exp(-212 * t) * rng.uniform(-1, 1)
                )
        out.extend((round(0.93 * value), round(1.05 * value)))
    return out


def mix(total):
    with wave.open(str(prev.OUT / "mix.wav"), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    start, quiet, end = [at(prev.CUT, k) * N for k in ("update", "quiet", "inbound")]
    pcm[start:end] = return_sound() + pcm[start:quiet]
    fade(pcm, [at(CUT, k) * N for k in ("stow15", "update", "inbound")], 640)
    assert len(pcm) == total * N
    v7.save(OUT / "mix.wav", pcm)
    return pcm


def build():
    total = edit.lists(OUT, CUT, MARKS)
    files = sources()
    names = [p.stem for p in files]
    start = at(CUT, "raise15")
    end = at(CUT, "inbound")
    shots = [row[:3] for row in edit.timeline(CUT) if start <= row[3] < end]
    episode = files[names.index("raise15") : names.index("inbound")]
    assert [p.stem for p in episode] == [k for k, _, _ in shots]
    assert all(p.exists() or p.stem in dict(TAKES) for p in files)
    pcm = mix(total)
    if "--mix" in sys.argv:
        return
    develop()
    for k in PARKED:
        edit.check(REELS / (k + ".mp4"), next(hi - lo for name, lo, hi in CUT if name == k))
    demo = array("h")
    for k, n in TAKES:
        f = at(CUT, k)
        demo.extend(pcm[f * N : (f + n) * N])
    fade(demo, [0, 168 * N, len(demo)])
    v7.publish(LASER, [REELS / (k + ".mp4") for k, n in TAKES], demo, 0, 264, work=OUT)
    excerpt = pcm[start * N : end * N]
    fade(excerpt, [0, len(excerpt)])
    v7.publish(EPISODE, episode, excerpt, 0, end - start, work=OUT)
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, [(EPISODE, start, end - start)], cut=CUT, markers=MARKS, master=MASTER)
    clip = list(v7.review.proxy(LASER))
    movie = list(v7.review.proxy(EPISODE))
    j = 0
    for key, n in TAKES:
        i = at(CUT, key) - start
        for offset in range(n):
            assert not ImageChops.difference(clip[j + offset], movie[i + offset]).getbbox()
        j += n
    assert j == len(clip)
    board()
    print("Laser and deflection verified", j, end - start)


def board():
    v7.review.proof(
        LASER,
        [
            (key, 0, b - a)
            for key, a, b in [
                ("Behind the shield", 0, 20),
                ("Lift", 20, 64),
                ("Above the rim", 64, 96),
                ("Doors", 96, 132),
                ("Window", 132, 168),
                ("Closed", 168, 204),
                ("Descent", 204, 221),
                ("Occlusion", 221, 236),
                ("Parked", 236, 264),
            ]
        ],
        {},
        OUT / "laser.jpg",
        3,
        edition="LASER    /    15",
        unit="VIEWS",
    )


if __name__ == "__main__":
    build()
