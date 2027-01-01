"""Frame-accurate conform. Source ranges are half open, at 24 fps."""

from pathlib import Path
import os, sys, subprocess as sp, wave
from array import array
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/tension"))
import cut12 as old
from cut12 import edit, v6, v7, v8, v9, at, MOVIES

OUT = ROOT / "renders/voyage13"
CACHE, REELS = OUT / "cache", OUT / "reels"
for folder in [CACHE, REELS]:
    folder.mkdir(parents=True, exist_ok=True)
MASTER = MOVIES / "Orion-voyage-v13.mp4"
TANK = [("tandem", 49), ("mark06B", 23), ("saddle", 72)]
FLIGHT = [("rise13", 38), ("scope13", 168), ("flight13", 202)]
RETAKES = {
    "grip12": "grip13",
    "reach12": "reach13",
    "send12": "send13",
    "fall12": "fall13",
    "wrist12": "wrist13",
    "sent12": "sent13",
    "railB1": "rail13",
    "armB1": "arm13",
}
CUT = []
for key, lo, hi in old.CUT:
    if key == "clamp":
        CUT.extend((n, 0, b) for n, b in TANK)
    elif key == "apron":
        CUT.extend((n, 0, b) for n, b in FLIGHT)
    elif key not in ("weld", "track", "orbit"):
        CUT.append((RETAKES.get(key, key), lo, hi))
MARKERS = {
    ("tandem" if k == "clamp" else "rise13" if k == "apron" else k): v for k, v in old.MARKS.items()
}
LABELS = dict(
    old.LABELS,
    **{v: old.LABELS[k] for k, v in RETAKES.items()},
    tandem="Two handlers",
    mark06B="Tank 06B",
    saddle="Seated",
    rise13="From the surface",
    scope13="Overhead",
    flight13="Highlands",
)
OFFSETS = dict(
    old.OFFSETS,
    tandem=20,
    mark06B=13,
    saddle=58,
    rise13=18,
    scope13=144,
    flight13=34,
    rail13=33,
    reach13=5,
    send13=22,
    sent13=29,
    arm13=46,
)
CLIPS = [("tank", "tandem", "pair"), ("lunar", "rise13", "watch"), ("incident", "ladder", "stern")]


def develop(name, ranges, start, clock=None):
    if clock is not None:
        plates = CACHE / (name + "-clock")
        plates.mkdir(exist_ok=True)
        for i in range(sum(n for k, n in ranges)):
            src = OUT / name / f"{start+i:04d}.png"
            dst = plates / f"{i+1:04d}.png"
            if dst.exists() and dst.stat().st_mtime > max(
                src.stat().st_mtime, Path(__file__).stat().st_mtime
            ):
                continue
            with Image.open(src) as raw:
                pic = raw.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
                tile = edit.clock_plate(clock[0] + (clock[1] + i) // 24, "D4")
                pic.paste(tile, (54, 34), tile)
                pic.save(dst, compress_level=1)
        name, start = plates, 1
    v7.takes(name, ranges, work=OUT, start=start)


def mix(n):
    python = os.getenv(
        "ORION_NUMPY_PYTHON",
        "/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13",
    )
    sp.run([python, Path(__file__).with_name("effects.py")], check=True)
    with wave.open(str(OUT / "mix.wav"), "rb") as f:
        assert f.getnframes() == n * 2000
        return array("h", f.readframes(n * 2000))


def sources():
    order = old.CACHE / (old.MASTER.stem + ".ffconcat")
    files = [
        old.CACHE / line.split("'")[1]
        for line in order.read_text().splitlines()
        if line.startswith("file ")
    ]

    def insert(first, until, items):
        names = [p.stem for p in files]
        files[names.index(first) : names.index(until)] = [
            REELS / (k + ".mp4") for k, length in items
        ]

    insert("source-clamp", "transfer", TANK)
    insert("apron", "watch", FLIGHT)
    return [REELS / (RETAKES[p.stem] + ".mp4") if p.stem in RETAKES else p for p in files]


def build():
    total = edit.lists(OUT, CUT, MARKERS)
    assert total == 6892 and at(CUT, "watch") == 1046 and at(CUT, "ladder") == 4869
    pcm = mix(total)
    if "--mix" in sys.argv:
        return
    develop("graded/flight", FLIGHT[2:], 1)
    if "--flight" not in sys.argv:
        develop("tank", TANK, 1)
    if "--flight" not in sys.argv and "--opening" not in sys.argv:
        develop("grip", [("grip13", 25)], 111, (261, 39))
        develop(
            "contact",
            [(RETAKES[k], n) for k, n in old.CONTACT],
            1,
            (307, at(CUT, "reach13") - at(CUT, "door")),
        )
        develop("bedside", [("rail13", 39)], 1)
        develop("bedside", [("arm13", 57)], 109)
    files = sources()
    names = [p.stem for p in files]
    clips = []
    boards = []
    for part, first, end in CLIPS:
        if "--flight" in sys.argv and part != "lunar":
            continue
        if "--opening" in sys.argv and part == "incident":
            continue
        a, b = at(CUT, first), at(CUT, end)
        first_file, last_file = {
            "tank": ("tandem", "transfer"),
            "lunar": ("rise13", "watch"),
            "incident": ("source-ladder", "cutoff"),
        }[part]
        reels = files[names.index(first_file) : names.index(last_file)]
        audio = pcm[a * 4000 : b * 4000]
        for j in range(12000):
            for k in (j, -1 - j):
                audio[k] = round(audio[k] * (j // 2) / 6000)
        movie = MOVIES / f"Orion-{part}-v13.mp4"
        v7.publish(movie, reels, audio, 0, b - a, work=OUT)
        clips.append((movie, a, b - a))
        boards.append(
            (
                movie,
                [r[:3] for r in edit.timeline(CUT) if a <= r[3] < b],
                part,
                4 if part == "incident" else 3,
            )
        )
    if "--opening" in sys.argv or "--flight" in sys.argv:
        return
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKERS, master=MASTER)
    for movie, shots, name, cols in [*boards, (MASTER, CUT, "boards", 4)]:
        v8.review.proof(
            movie, shots, LABELS, OUT / (name + ".jpg"), cols, edition="CUT  13", offsets=OFFSETS
        )
    prev = old.prev
    v7.archive(
        OUT, CUT, 13, sources=(old.REELS, prev.REELS, prev.old.REELS, v9.REELS, v9.OUT, v8.REELS)
    )
    print(len(CUT), "shots", total, "frames")


if __name__ == "__main__":
    build()
