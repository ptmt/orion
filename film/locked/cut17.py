"""Cut 17. Carry the original action and sound through the new angles."""

from array import array
from pathlib import Path
import sys
import wave
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/crossing"))
import cut16 as prev
from cut16 import MOVIES, N, edit, v6, v7, at
from cut15 import fade
from cut13 import LABELS

OUT = ROOT / "renders/voyage17"
REELS = OUT / "reels"
CACHE = OUT / "cache"
for d in (REELS, CACHE):
    d.mkdir(parents=True, exist_ok=True)
MASTER = MOVIES / "Orion-voyage-v17.mp4"
LASER = MOVIES / "Orion-laser-v17.mp4"
SOUND = prev.prev.OUT / "mix.wav"
# Source reels may span several cuts. Each replacement ends on its source out point.
SWAP = {
    "tandem": [("bay17", 49)],
    "mark06B": [("id17", 23)],
    "saddle": [("seat17", 72)],
    "flight16": [("limb17", 87), ("hull17", 49), ("course17", 66)],
    "raise15": [("bow17", 43), ("lift17", 58)],
    "iris15": [("glass17", 67)],
    "stow15": [("shut17", 23), ("park17", 73)],
    "grip13": [("grip17", 25)],
    "reach13": [("reach17", 21)],
    "send13": [("send17", 34)],
    "fall13": [("fall17", 27)],
    "wrist13": [("wrist17", 26)],
    "sent13": [("sent17", 38)],
    "rail13": [("rail17", 39)],
    "arm13": [("arm17", 57)],
}
# Cut 18 was staged in parallel. Keep its three surface views and the
# 400 mm prime, then switch to the new fixed cameras above the highlands.
SURFACE = {"outpost16": "outpost18", "pane16": "pane18", "scope16": "prime18"}
CUT = []
for key, lo, hi in prev.CUT:
    if key in SWAP:
        CUT.extend((k, 0, n) for k, n in SWAP[key])
    else:
        CUT.append((SURFACE.get(key, key), lo, hi))
MARKS = {SWAP[k][0][0] if k in SWAP else SURFACE.get(k, k): v for k, v in prev.MARKS.items()}


def group(*keys):
    return [take for key in keys for take in SWAP[key]]


OPTICS = group("raise15", "iris15", "stow15")
TANK = group("tandem", "mark06B", "saddle")
D4 = group("reach13", "send13", "fall13", "wrist13", "sent13")


def sources():
    files = []
    for p in prev.sources():
        if p.stem in SURFACE:
            files.append(ROOT / "renders/voyage18/reels" / (SURFACE[p.stem] + ".mp4"))
        elif p.stem in SWAP:
            files.extend(REELS / (k + ".mp4") for k, n in SWAP[p.stem])
        else:
            files.append(p)
    return files


def develop(folder, takes, first=1, clock=None, caption=False):
    if clock or caption:
        cache = CACHE / folder
        cache.mkdir(exist_ok=True)
        if caption:
            edit.LABELS["bow17"] = ("FORWARD OPTICS     /     M-17", "Laser deflection")
            title = edit.label("bow17")
        for i in range(sum(n for k, n in takes)):
            src = OUT / folder / f"{first+i:04d}.png"
            dst = cache / src.name
            if dst.exists() and dst.stat().st_mtime > max(
                src.stat().st_mtime, Path(__file__).stat().st_mtime
            ):
                continue
            with Image.open(src) as raw:
                pic = raw.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
                if clock:
                    tile = edit.clock_plate(clock[0] + (clock[1] + i) // 24, "D4")
                    pic.paste(tile, (54, 34), tile)
                if caption and i < 43:
                    alpha = min(1, i / 4, (42 - i) / 5)
                    pic.paste(title, (0, 0), title.getchannel("A").point(lambda x: x * alpha))
                pic.save(dst, compress_level=1)
        folder = cache
    v7.takes(folder, takes, work=OUT, start=first)


def excerpt(pcm, files, part, first, last, first_reel=None, last_reel=None):
    names = [p.stem for p in files]
    a, b = at(CUT, first), at(CUT, last)
    audio = pcm[a * N : b * N]
    fade(audio, [0, len(audio)])
    movie = MOVIES / f"Orion-{part}-v17.mp4"
    sequence = files[names.index(first_reel or first) : names.index(last_reel or last)]
    v7.publish(movie, sequence, audio, 0, b - a, work=OUT)
    return movie, a, b - a


def laser(pcm, files):
    develop("boom", OPTICS[:1], caption=True)
    develop("boom", OPTICS[1:], 44)
    demo = array("h")
    for k, n in OPTICS:
        f = at(CUT, k)
        demo.extend(pcm[f * N : (f + n) * N])
    fade(demo, [0, 168 * N, len(demo)])
    v7.publish(LASER, [REELS / (k + ".mp4") for k, n in OPTICS], demo, 0, 264, work=OUT)
    episode = excerpt(pcm, files, "deflection", "bow17", "inbound")
    frames = list(v7.review.proxy(LASER))
    movie = list(v7.review.proxy(episode[0]))
    j = 0
    for key, n in OPTICS:
        i = at(CUT, key) - episode[1]
        for offset in range(n):
            assert not ImageChops.difference(frames[j + offset], movie[i + offset]).getbbox()
        j += n
    assert j == len(frames)
    v7.review.proof(
        LASER,
        [(key, 0, n) for key, n in OPTICS],
        dict(bow17="Ship", lift17="Lift", glass17="Window", shut17="Shutters", park17="Return"),
        OUT / "laser.jpg",
        3,
        edition="LASER   /   17",
        offsets=dict(bow17=34, lift17=29, glass17=26, shut17=8, park17=31),
    )
    return episode


def build():
    total = edit.lists(OUT, CUT, MARKS)
    files = sources()
    assert total == 7094 and len(CUT) == 98
    before = list(edit.timeline(prev.CUT))
    after = list(edit.timeline(CUT))
    # Count both occurrences of wake and preserve every inherited edit point.
    assert [(SURFACE.get(k, k), lo, hi, a, b) for k, lo, hi, a, b in before if k not in SWAP] == [
        (k, lo, hi, a, b)
        for k, lo, hi, a, b in after
        if k not in {t[0] for group in SWAP.values() for t in group}
    ]
    with wave.open(str(SOUND), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000) and w.getnframes() == total * 2000
        pcm = array("h", w.readframes(w.getnframes()))
    if "--list" in sys.argv:
        return
    clips = [laser(pcm, files)]
    if "--laser" in sys.argv:
        return
    develop("tank", TANK)
    clips.append(excerpt(pcm, files, "tank", "bay17", "pair", last_reel="transfer"))
    if "--tank" in sys.argv:
        return
    develop("grip", SWAP["grip13"], 111, (261, 39))
    develop("contact", D4, 1, (307, at(CUT, "reach17") - at(CUT, "door")))
    develop("bedside", SWAP["rail13"])
    develop("bedside", SWAP["arm13"], 109)
    clips.append(excerpt(pcm, files, "incident", "ladder", "stern", "source-ladder", "cutoff"))
    if "--interior" in sys.argv:
        return
    develop("graded/flight", SWAP["flight16"])
    clips.append(excerpt(pcm, files, "lunar", "outpost18", "watch"))
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    labels = dict(LABELS)
    labels.update(
        outpost18="Outpost",
        pane18="At the window",
        prime18="400 mm",
        limb17="Over the limb",
        hull17="Passing tanks",
        course17="Above the highlands",
        bay17="Handlers",
        id17="Tank 06B",
        seat17="Seat confirmed",
        bow17="Bow",
        lift17="Mast",
        glass17="Aperture",
        shut17="Shutters",
        park17="Behind the rim",
    )
    for old, takes in SWAP.items():
        for k, n in takes:
            labels.setdefault(k, labels.get(old, k))
    offsets = dict(seat17=55, grip17=4, send17=22, fall17=11, rail17=30, park17=33, glass17=22)
    v7.review.proof(MASTER, CUT, labels, OUT / "boards.jpg", 4, edition="CUT  17", offsets=offsets)


if __name__ == "__main__":
    build()
