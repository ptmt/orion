"""Conform Cut 12 in native frames. All ranges in the edit list exclude the end."""

from pathlib import Path
import subprocess as sp
import sys
import wave
from array import array
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/emergency"))
import cut11 as prev
from cut11 import edit, v6, v7, v8, v9, at, MOVIES

OUT = ROOT / "renders/voyage12"
CACHE, REELS = OUT / "cache", OUT / "reels"
for folder in [CACHE, REELS]:
    folder.mkdir(exist_ok=True, parents=True)
MASTER = MOVIES / "Orion-voyage-v12.mp4"
CLIP = MOVIES / "Orion-incident-v12.mp4"
CONTACT = [("reach12", 21), ("send12", 34), ("fall12", 27), ("wrist12", 26), ("sent12", 38)]
BEDS = [("railB1", 39), ("weeks12", 69), ("armB1", 57), ("povB1", 46)]
MARKS = dict(prev.MARKERS)
LABELS = dict(
    prev.LABELS,
    grip12="Losing grip",
    reach12="Within reach",
    send12="Contact",
    fall12="Loss of balance",
    wrist12="Deck level",
    sent12="Call stored",
    railB1="Through the rail",
    weeks12="Three weeks",
    armB1="The line",
    povB1="From B1",
)
OFFSETS = dict(prev.OFFSETS, send12=22, weeks12=64, povB1=39, railB1=31, sent12=30)
# Remove some of the long tails between incidents. Keep the impact in each.
TRIMS = {
    "run": (0, 67),
    "pause": (6, 65),
    "dizzy": (9, 58),
    "stumble": (8, 53),
    "mara": (0, 64),
    "landing": (0, 39),
    "berths": (0, 52),
    "meter": (9, 56),
}
CUT = []
for name, lo, hi in prev.CUT:
    if name in TRIMS:
        lo, hi = TRIMS[name]
    if name == "bracing":
        CUT.extend((shot, 0, n) for shot, n in CONTACT)
    elif name in ["press", "slip", "latched"]:
        continue
    elif name == "logD4":
        CUT.extend((shot, 0, n) for shot, n in BEDS[1:3])
    elif name != "lineB1":
        CUT.append((name, lo, hi))
    if name == "landing":
        CUT.append(("grip12", 0, 25))
    if name == "berths":
        CUT.append(("railB1", 0, 39))
    if name == "awake":
        CUT.append(("povB1", 0, 46))


def excerpt(name):
    return REELS / (name + ".mp4")


def trim(name, src, offset=0, grade=None):
    a, b = TRIMS[name]
    target = CACHE / (name + ".mp4")
    vf = ["setsar=1"]
    if grade:
        vf.append(grade)
    sp.run(
        [
            *edit.FF,
            "-ss",
            str((offset + a) / 24),
            "-i",
            src,
            "-frames:v",
            str(b - a),
            "-vf",
            ",".join(vf),
            *edit.ENC,
            target,
        ],
        check=True,
    )
    edit.check(target, b - a)
    return target


def old_shots():
    source = prev.CACHE / "source-brace.mp4"
    for name in ["brace", "run", "pause", "dizzy", "ilya", "spoon", "stumble", "mara"]:
        t = at(prev.CUT, name) - at(prev.CUT, "brace")
        if name in TRIMS:
            trim(name, source, t, "eq=contrast=1.025:saturation=0.93:brightness=0.006")
        else:
            n = next(hi - lo for k, lo, hi in prev.CUT if k == name)
            dest = CACHE / (name + ".mp4")
            sp.run(
                [*edit.FF, "-ss", str(t / 24), "-i", source, "-frames:v", str(n), *edit.ENC, dest],
                check=True,
            )
            edit.check(dest, n)
    for name in ["landing", "berths", "meter"]:
        trim(name, prev.REELS / (name + ".mp4"))


def clocks(folder, segments, start, base, offset):
    plates = CACHE / (folder + "-clock")
    plates.mkdir(exist_ok=True)
    for j in range(sum(n for name, n in segments)):
        file = OUT / folder / f"{j+start:04d}.png"
        with Image.open(file) as raw:
            img = raw.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
            tile = edit.clock_plate(base + (offset + j) // 24, "D4")
            img.paste(tile, (54, 34), tile)
            img.save(plates / f"{j+1:04d}.png", compress_level=1)
    return v7.takes(plates, segments, work=OUT)


def musicless_mix():
    # Blender ships with NumPy. Keep it separate from the Pillow/FFmpeg environment.
    import os

    python = os.getenv(
        "ORION_NUMPY_PYTHON",
        "/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13",
    )
    sp.run([python, Path(__file__).with_name("sound.py")], check=True)
    with wave.open(str(OUT / "mix.wav"), "rb") as src:
        return array("h", src.readframes(src.getnframes()))


def build():
    total = edit.lists(OUT, CUT, MARKS)
    pcm = musicless_mix()
    assert len(pcm) == 4000 * total
    if "--mix" in sys.argv:
        return
    old_shots()
    if "--prep" in sys.argv:
        return
    clocks("contact", CONTACT, 1, 307, at(CUT, "reach12") - at(CUT, "door"))
    clocks("grip", [("grip12", 25)], 111, 261, 39)
    v7.takes("bedside", BEDS, work=OUT)
    order = prev.CACHE / (prev.MASTER.stem + ".ffconcat")
    old = [
        prev.CACHE / line.split("'")[1]
        for line in order.read_text().splitlines()
        if line.startswith("file ")
    ]
    names = [p.stem for p in old]
    lead = old[: names.index("source-ladder")]
    first = old[names.index("source-ladder") : names.index("source-brace")]
    falls = [
        CACHE / (n + ".mp4")
        for n in ("brace", "run", "pause", "dizzy", "ilya", "spoon", "stumble", "mara")
    ]
    action = [
        *first,
        *falls,
        CACHE / "landing.mp4",
        excerpt("grip12"),
        prev.REELS / "door.mp4",
        *(excerpt(n) for n, _ in CONTACT),
        prev.REELS / "localB.mp4",
        prev.CACHE / "source-lift.mp4",
        CACHE / "berths.mp4",
        excerpt("railB1"),
        CACHE / "meter.mp4",
        excerpt("weeks12"),
        excerpt("armB1"),
        v8.OUT / "cache/stir.mp4",
        v9.REELS / "awake.mp4",
        excerpt("povB1"),
        v8.OUT / "cache/turn.mp4",
    ]
    a, b = at(CUT, "ladder"), at(CUT, "stern")
    sound = pcm[a * 4000 : b * 4000]
    for j in range(12000):
        for k in (j, -1 - j):
            sound[k] = round(sound[k] * (j // 2) / 6000)
    v7.publish(CLIP, action, sound, 0, b - a, work=OUT)
    v6.mux(
        MASTER, [*lead, *action, old[-1]], OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT
    )
    v7.verify(total, [(CLIP, a, b - a)], cut=CUT, markers=MARKS, master=MASTER)
    for movie, shots, dest in [
        (CLIP, [r[:3] for r in edit.timeline(CUT) if a <= r[3] < b], "incident"),
        (MASTER, CUT, "boards"),
    ]:
        v8.review.proof(
            movie, shots, LABELS, OUT / (dest + ".jpg"), 4, edition="CUT  12", offsets=OFFSETS
        )
    v7.archive(OUT, CUT, 12, sources=(prev.REELS, prev.old.REELS, v9.REELS, v9.OUT, v8.REELS))
    print(len(CUT), "shots;", b - a, "incident frames", flush=True)


if __name__ == "__main__":
    build()
