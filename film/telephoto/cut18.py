"""Replace only the four lunar takes in Cut 16, retaining the stereo master."""

from array import array
from pathlib import Path
import sys
import wave

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/crossing"))
import cut16 as prev
from cut16 import MOVIES, N, edit, v6, v7, at
from cut15 import fade

OUT = ROOT / "renders/voyage18"
REELS = OUT / "reels"
SWAP = {"outpost16": "outpost18", "pane16": "pane18", "scope16": "prime18", "flight16": "port18"}
CUT = [(SWAP.get(key, key), lo, hi) for key, lo, hi in prev.CUT]
MARKS = {SWAP.get(k, k): v for k, v in prev.MARKS.items()}
MASTER = MOVIES / "Orion-voyage-v18.mp4"
SOUND = prev.prev.OUT / "mix.wav"


def sources():
    return [REELS / (SWAP[p.stem] + ".mp4") if p.stem in SWAP else p for p in prev.sources()]


def build():
    files = sources()
    names = [p.stem for p in files]
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7094 and names[names.index("pane18") + 1 : names.index("watch")] == [
        "prime18",
        "port18",
    ]
    with wave.open(str(SOUND), "rb") as mix:
        assert mix.getparams()[:3] == (2, 2, 48000) and mix.getnframes() == total * 2000
        pcm = array("h", mix.readframes(mix.getnframes()))
    clips = []

    def excerpt(label, first, last):
        a, b = at(CUT, first), at(CUT, last)
        reels = files[names.index(first) : names.index(last)]
        audio = pcm[a * N : b * N]
        fade(audio, [0, len(audio)])
        movie = MOVIES / f"Orion-{label}-v18.mp4"
        v7.publish(movie, reels, audio, 0, b - a, work=OUT)
        clips.append((movie, a, b - a))
        print(movie, b - a, "frames", flush=True)
        return movie

    edit.check(REELS / "prime18.mp4", 168)
    excerpt("surface", "outpost18", "port18")
    if "--surface" in sys.argv:
        return
    v7.takes("graded/flight", [("port18", 202)], work=OUT)
    lunar = excerpt("lunar", "outpost18", "watch")
    excerpt("watch", "limb", "escort")
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    board(lunar)
    print("Verified", total, "frames and", len(CUT), "shots")


def board(lunar):
    views = [
        ("Outpost", 0, 72),
        ("Through the window", 0, 144),
        ("Acquisition", 0, 48),
        ("400 mm", 48, 168),
        ("Behind the tanks", 0, 64),
        ("Port side", 64, 130),
        ("Forward shield", 130, 175),
        ("Highlands", 175, 202),
    ]
    v7.review.proof(
        lunar,
        views,
        {name: name for name, _, _ in views},
        OUT / "lunar.jpg",
        2,
        edition="MOON  18",
        unit="VIEWS",
        offsets={"Through the window": 5, "Acquisition": 13, "400 mm": 96, "Behind the tanks": 6},
    )


if __name__ == "__main__":
    build()
