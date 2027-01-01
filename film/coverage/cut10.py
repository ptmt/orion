"""Conform Cut 10 at native speed, keeping all alarm and capture cues in sync."""

import subprocess as sp
import sys
import wave
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/close"))
import cut9 as v9
from cut9 import at, edit, v6, v7, v8, MOVIES

OUT = ROOT / "renders/voyage10"
CACHE = OUT / "cache"
REELS = OUT / "reels"
for directory in (CACHE, REELS):
    directory.mkdir(exist_ok=True, parents=True)
MASTER = MOVIES / "Orion-voyage-v10.mp4"
PREVIEW = MOVIES / "Orion-scenes-v10.mp4"
APPROACH = [("inbound", 88), ("reverse", 56), ("guide", 72), ("secure", 36)]
DECK = [
    ("gym", 6, 58),
    ("ward", 4, 76),
    ("mess", 0, 84),
    ("lake", 0, 75),
    ("memory", 0, 52),
]
# Replace each interval up to (but excluding) the following cut.
CUT = list(v9.CUT)


def replace(first, tail, shots):
    names = [name for name, _, _ in CUT]
    CUT[names.index(first) : names.index(tail)] = shots


replace("fleet", "apron", [("limb", 0, 132)])
replace("seats", "yanview", [("watch", 0, 132)])
replace("drift", "earth", [(name, 0, length) for name, length in APPROACH])
replace("gym", "ladder", DECK)
MARKERS = {**v9.MARKERS, "inbound": v9.MARKERS["drift"]}
del MARKERS["drift"]
LABELS = {row[0]: row[2] for row in v6.PLAN}
LABELS.update(
    limb="Above Earth",
    apron="Far side station",
    track="Acquisition",
    orbit="Low pass",
    watch="Last light",
    yanview="Yan",
    ilyaview="Ilya",
    awake="First light",
    inbound="Final approach",
    reverse="Reverse angle",
    guide="Port capture",
    secure="Starboard capture",
)
OFFSETS = dict(
    limb=94,
    apron=10,
    track=115,
    orbit=39,
    watch=39,
    yanview=49,
    ilyaview=55,
    awake=31,
    inbound=22,
    reverse=31,
    guide=69,
    secure=17,
)


def soundtrack():
    with wave.open(str(v9.OUT / "mix.wav"), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))

    # Prelap the tablet over the empty cabin. Loop only steady room or hull
    # sound under the longer views, plus two precisely spaced treadmill steps.
    def pad(name, offset, frames, fade=3):
        at_sample = (at(v9.CUT, name) + offset) * 4000
        length, overlap = frames * 4000, fade * 4000
        start = at_sample - length
        extra = pcm[start:at_sample]
        for j in range(overlap):
            weight = (j // 2) / (overlap // 2)
            extra[j] = round(extra[j] * weight + pcm[at_sample + j] * (1 - weight))
        pcm[at_sample:at_sample] = extra

    # All splice addresses refer to cut 9, so work backwards. Keep the end
    # of the home movie in sync with its last footstep and the ladder cut.
    pad("lake", 26, 25)
    pad("mess", 36, 26)
    pad("ward", 44, 24)
    pad("gym", 21, 16, 2)
    pad("ridge", 20, 22)
    pad("fleet", 52, 32, 5)
    pad("fleet", 48, 35, 5)
    # Compare interleaved samples, including both mechanical lock transients.
    with wave.open(str(v9.OUT / "mix.wav"), "rb") as source:
        for old, new, tail in [("drift", "inbound", "earth"), ("ladder", "ladder", None)]:
            start = at(CUT, new)
            stop = at(CUT, tail) if tail else len(pcm) // 4000
            source.setpos(at(v9.CUT, old) * 2000)
            assert source.readframes((stop - start) * 2000) == pcm[start * 4000 : stop * 4000].tobytes()
    v7.save(OUT / "mix.wav", pcm)
    return pcm


def section(name, first, tail):
    return v6.cache_section(name, at(edit.CUT, first), at(edit.CUT, tail), cache=CACHE)


def decks():
    files = []
    for name, start, end in DECK:
        src = edit.REELS / (name + ".mp4")
        dest = CACHE / (name + ".mp4")
        if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
            sp.run(
                [
                    *edit.FF,
                    "-ss",
                    str(start / 24),
                    "-i",
                    src,
                    "-frames:v",
                    str(end - start),
                    *edit.ENC,
                    dest,
                ],
                check=True,
            )
        edit.check(dest, end - start)
        files.append(dest)
    return files


def segment(first, tail):
    names = [name for name, _, _ in CUT]
    return CUT[names.index(first) : names.index(tail)]


def selected(groups, pcm):
    # The first extract is a continuous passage over the orbital/lunar cut.
    work = OUT / "scenes"
    shots = []
    files = []
    checks = []
    marks = {}
    sound = array("h")
    for first, tail, title, takes in groups:
        a, b = at(CUT, first), at(CUT, tail)
        part = pcm[a * 4000 : b * 4000]
        fade = 4800
        for i in range(fade * 2):
            gain = (i // 2) / fade
            part[i] = round(part[i] * gain)
            part[-1 - i] = round(part[-1 - i] * gain)
        marks[first] = title
        checks.append((a, len(sound) // 4000, b - a))
        shots.extend(segment(first, tail))
        files.extend(takes)
        sound.extend(part)
    total = edit.lists(work, shots, marks, "Orion | Selected Scenes")
    v7.save(work / "mix.wav", sound)
    v6.mux(PREVIEW, files, work / "mix.wav", work / "chapters.txt", total, work=work)
    v8.review.validate(PREVIEW, total, [(at(shots, k), v) for k, v in marks.items()])
    v8.review.proof(
        PREVIEW, shots, LABELS, work / "boards.jpg", 3, edition="CUT  10   /   SELECTS", offsets=OFFSETS
    )
    return checks


def assemble():
    total = edit.lists(OUT, CUT, MARKERS)
    pcm = soundtrack()
    assert len(pcm) == total * 4000
    opening = section("opening", "shield", "pair")
    transfer = section("transfer", "pair", "fleet")
    tour = section("tour", "burn", "gym")
    incident = section("incident", "ladder", "wake")
    rooms = decks()
    if "--prep" in sys.argv:
        return
    limb = v7.takes("limb", [("limb", 132)], work=OUT)
    watch = v7.takes("watch", [("watch", 132)], work=OUT)
    orbit = [transfer, *limb, v9.OUT / "apron.mp4", v9.OUT / "track.mp4", v8.take("orbit"), *watch]
    approach = v7.takes("approach", APPROACH, work=OUT)
    faces = [v9.REELS / (n + ".mp4") for n, _ in v8.FACES]

    def outward(first, tail):
        return [v8.take(n) for n, _, _ in segment(first, tail)]

    cache = v8.OUT / "cache"
    files = [
        opening,
        *orbit,
        *faces,
        *outward("escort", "inbound"),
        *approach,
        *outward("earth", "burn"),
        tour,
        *rooms,
        incident,
        cache / "stir.mp4",
        v9.REELS / "awake.mp4",
        cache / "turn.mp4",
        cache / "cutoff.mp4",
    ]
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    checks = selected(
        [
            ("pair", "yanview", "Earth and Moon", orbit),
            ("inbound", "earth", "Scout Capture", approach),
            ("gym", "ladder", "Off Watch", rooms),
        ],
        pcm,
    )
    v7.verify(total, [], cut=CUT, markers=MARKERS, master=MASTER)
    from PIL import ImageChops

    movie = list(v8.review.proxy(MASTER))
    preview = list(v8.review.proxy(PREVIEW))
    for a, b, n in checks:
        assert all(not ImageChops.difference(movie[a + i], preview[b + i]).getbbox() for i in range(n))
    v8.review.proof(MASTER, CUT, LABELS, OUT / "boards.jpg", 4, edition="CUT  10", offsets=OFFSETS)
    v7.archive(OUT, CUT, 10, sources=(v9.REELS, v9.OUT, v8.REELS))
    print(len(CUT), "shots verified")


if __name__ == "__main__":
    assemble()
