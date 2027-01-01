"""Film 11. Native 24 fps. Cut around the loss of contact at D4."""

from pathlib import Path
import sys
import wave
from array import array
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/coverage"))
import cut10 as old
from cut10 import edit, v6, v7, v8, v9, at, MOVIES

OUT = ROOT / "renders/voyage11"
CACHE = OUT / "cache"
REELS = OUT / "reels"
for directory in (CACHE, REELS):
    directory.mkdir(exist_ok=True, parents=True)
MASTER = MOVIES / "Orion-voyage-v11.mp4"
SCENE = MOVIES / "Orion-incident-v11.mp4"
SHIELD = MOVIES / "Orion-shield-v11.mp4"
TAKES = {
    "sector": [("sector", 84)],
    "alarm": [("pulseD4", 41), ("shelter", 50), ("localB", 67)],
    "descent": [("shaft", 71), ("landing", 64), ("door", 55)],
    "call": [("bracing", 25), ("press", 31), ("slip", 52)],
    "hold": [("latched", 27)],
    "ward": [("berths", 82), ("meter", 65), ("logD4", 69), ("lineB1", 47)],
}
CUT = list(old.CUT)


def replace(first, end, shots):
    names = [name for name, _, _ in CUT]
    CUT[names.index(first) : names.index(end)] = [(name, 0, n) for name, n in shots]


replace("bolt", "wave", TAKES["sector"])
replace("dose", "power", TAKES["alarm"][:1])
replace("order", "react", TAKES["alarm"][1:2])
replace("lower", "brace", TAKES["descent"][:1])
replace("rungs", "lift", TAKES["descent"][1:] + TAKES["call"] + TAKES["hold"] + TAKES["alarm"][2:])
replace("refuge", "wake", TAKES["ward"])
MARKERS = {**old.MARKERS, "pulseD4": "Radiation Alert", "berths": "Intensive Care"}
del MARKERS["dose"], MARKERS["refuge"]
LABELS = {
    **old.LABELS,
    "sector": "Shield sector A07",
    "pulseD4": "Gamma detector",
    "shelter": "Shelter order",
    "shaft": "Descent",
    "landing": "Last rung",
    "door": "D4 threshold",
    "bracing": "Reach",
    "press": "Call",
    "slip": "Loss of grip",
    "latched": "Call latched",
    "localB": "Bus B",
    "berths": "Four berths",
    "meter": "Infusion pump",
    "logD4": "Care log",
    "lineB1": "Bed B1",
}
OFFSETS = dict(old.OFFSETS, sector=67, pulseD4=33, press=18, localB=45, logD4=66, slip=45)
CLOCKS = {"shaft": (37, "D2"), "landing": (261, "D4"), "door": (307, "D4")}
for name in ("bracing", "press", "slip", "latched"):
    CLOCKS[name] = CLOCKS["door"]


def sound():
    with wave.open(str(old.OUT / "mix.wav"), "rb") as src:
        assert src.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", src.readframes(src.getnframes()))
    # Sink to room tone on the latched switch, then let the rescue bus answer.
    cut = at(old.CUT, "backup") * 4000
    hold = pcm[cut - 27 * 4000 : cut]
    for i, x in enumerate(hold):
        w = min(1, (i // 2) / 6200, ((len(hold) - 1 - i) // 2) / 6200)
        hold[i] = round(x * (1 - 0.8 * w))
    for j in range(9600):
        w = (j // 2) / 4800
        hold[j] = round(hold[j] * w + pcm[cut + j] * (1 - w))
    pcm[cut:cut] = hold
    # Tool seating ends at frame 49, 16 frames later than the old strike.
    # Extend the factory bed before spin-up and the rail travel after seating.
    for offset, n in [(49, 6), (-11, 16)]:
        k = (at(old.CUT, "bolt") + offset) * 4000
        loop = pcm[k - n * 4000 : k]
        for j in range(8000):
            w = (j // 2) / 4000
            loop[j] = round(loop[j] * w + pcm[k + j] * (1 - w))
        pcm[k:k] = loop
    # Pressure switch reaches the stop on the existing call cue. The
    # receiver's confirmation and the evacuation lift run on their own bus.
    assert at(CUT, "press") + 18 == at(CUT, "bracing") + 43
    with wave.open(str(old.OUT / "mix.wav"), "rb") as src:
        for first, end in [("wave", "backup"), ("lift", None)]:
            a = at(old.CUT, first)
            n = (at(old.CUT, end) if end else src.getnframes() // 2000) - a
            src.setpos(a * 2000)
            k = at(CUT, first) * 4000
            assert src.readframes(n * 2000) == pcm[k : k + n * 4000].tobytes()
    v7.save(OUT / "mix.wav", pcm)
    return pcm


def develop(folder):
    # The insert clocks show elapsed ship time, including ellipses across decks.
    ranges = TAKES[folder]
    if not any(n in CLOCKS for n, _ in ranges):
        return v7.takes(folder, ranges, work=OUT)
    plates = CACHE / f"{folder}-clock"
    plates.mkdir(exist_ok=True)
    j = 1
    for name, length in ranges:
        seconds, deck = CLOCKS[name]
        offset = at(CUT, name) - at(CUT, "door") if seconds == 307 else 0
        for frame in range(length):
            file = OUT / folder / f"{j:04d}.png"
            target = plates / file.name
            if not target.exists() or target.stat().st_mtime < max(
                file.stat().st_mtime, Path(__file__).stat().st_mtime
            ):
                tile = edit.clock_plate(seconds + (offset + frame) // 24, deck)
                with Image.open(file) as raw:
                    image = raw.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
                    image.paste(tile, (54, 34), tile)
                    image.save(target, compress_level=1)
            j += 1
    return v7.takes(plates, ranges, work=OUT)


def source(first, tail):
    return v6.cache_section("source-" + first, at(edit.CUT, first), at(edit.CUT, tail), cache=CACHE)


def excerpt(dst, files, pcm, first, tail):
    a, b = at(CUT, first), at(CUT, tail)
    part = pcm[a * 4000 : b * 4000]
    for j in range(12000):
        gain = (j // 2) / 6000
        part[j] = round(part[j] * gain)
        part[-1 - j] = round(part[-1 - j] * gain)
    v7.publish(dst, files, part, 0, b - a, work=OUT)
    return dst, a, b - a


def board():
    for path, first, tail, name, cols in [
        (SCENE, "ladder", "stern", "incident", 4),
        (SHIELD, "shield", "clamp", "shield", 3),
    ]:
        shots = [
            (n, l, h) for n, l, h, t, _ in edit.timeline(CUT) if at(CUT, first) <= t < at(CUT, tail)
        ]
        v8.review.proof(
            path, shots, LABELS, OUT / (name + ".jpg"), cols, edition="CUT  11", offsets=OFFSETS
        )
    v8.review.proof(MASTER, CUT, LABELS, OUT / "boards.jpg", 4, edition="CUT  11", offsets=OFFSETS)


def assemble():
    total = edit.lists(OUT, CUT, MARKERS)
    pcm = sound()
    assert len(pcm) == total * 4000
    develop("sector")
    opening = [source("shield", "bolt"), REELS / "sector.mp4", source("wave", "clamp")]
    clips = [excerpt(SHIELD, opening, pcm, "shield", "clamp")]
    lead = source("clamp", "pair")
    quiet = source("ladder", "dose")
    power = source("power", "order")
    turn = source("react", "lower")
    falls = source("brace", "rungs")
    rescue = source("lift", "refuge")
    if "--prep" in sys.argv:
        return
    for name in TAKES:
        if name != "sector":
            develop(name)

    def reel(name):
        return REELS / (name + ".mp4")

    cache = v8.OUT / "cache"
    action = [
        quiet,
        reel("pulseD4"),
        power,
        reel("shelter"),
        turn,
        reel("shaft"),
        falls,
        reel("landing"),
        reel("door"),
        reel("bracing"),
        reel("press"),
        reel("slip"),
        reel("latched"),
        reel("localB"),
        rescue,
        reel("berths"),
        reel("meter"),
        reel("logD4"),
        reel("lineB1"),
        cache / "stir.mp4",
        v9.REELS / "awake.mp4",
        cache / "turn.mp4",
    ]
    clips.append(excerpt(SCENE, action, pcm, "ladder", "stern"))
    # Carry the exact, approved voyage reels from the tanker to the home movie.
    original = old.CACHE / (old.MASTER.stem + ".ffconcat")
    files = [
        old.CACHE / line.split("'")[1]
        for line in original.read_text().splitlines()
        if line.startswith("file ")
    ]
    names = [p.stem for p in files]
    flight = files[names.index("transfer") : names.index("incident")]
    v6.mux(
        MASTER,
        [*opening, lead, *flight, *action, cache / "cutoff.mp4"],
        OUT / "mix.wav",
        OUT / "chapters.txt",
        total,
        work=OUT,
    )
    v7.verify(total, clips, cut=CUT, markers=MARKERS, master=MASTER)
    board()
    v7.archive(OUT, CUT, 11, sources=(old.REELS, v9.REELS, v9.OUT, v8.REELS))
    print(len(CUT), "shots verified")


if __name__ == "__main__":
    assemble()
