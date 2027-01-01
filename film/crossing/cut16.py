"""Preserve the Cut 15 mix and shot timings, including the later laser sequence."""

from array import array
from pathlib import Path
import sys
import wave
from cameras import WIDE, WINDOW

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/boom"))
import cut15 as prev
from cut15 import MOVIES, N, edit, v6, v7, at

OUT = ROOT / "renders/voyage16"
REELS = OUT / "reels"
SWAP = {"court14": "outpost16", "window14": "pane16", "scope13": "scope16", "flight13": "flight16"}
CUT = [(SWAP.get(k, k), a, b) for k, a, b in prev.CUT]
MARKS = {SWAP.get(k, k): v for k, v in prev.MARKS.items()}
MASTER = MOVIES / "Orion-voyage-v16.mp4"


def sources():
    return [REELS / (SWAP[p.stem] + ".mp4") if p.stem in SWAP else p for p in prev.sources()]


def build():
    REELS.mkdir(exist_ok=True, parents=True)
    total = edit.lists(OUT, CUT, MARKS)
    # Use the original text-free PNGs to reverse the tracking side of the pass.
    v7.takes(ROOT / "renders/voyage13/graded/flight", [("flight16", 202)], work=OUT, grade="hflip")
    if "--flight" in sys.argv:
        return
    files = sources()
    names = [p.stem for p in files]
    with wave.open(str(prev.OUT / "mix.wav"), "rb") as mix:
        assert mix.getparams()[:3] == (2, 2, 48000) and mix.getnframes() == total * 2000
        pcm = array("h", mix.readframes(mix.getnframes()))
    clips = []
    for label, first, last in [
        ("lunar", "outpost16", "watch"),
        ("watch", "limb", "escort"),
        ("single", "outpost16", "scope16"),
    ]:
        a, b = at(CUT, first), at(CUT, last)
        reels = files[names.index(first) : names.index(last)]
        if label == "single":
            reels = [REELS / "single16.mp4"]
            assert b - a == WIDE + WINDOW
        audio = pcm[a * N : b * N]
        prev.fade(audio, [0, len(audio)])
        movie = MOVIES / f"Orion-{label}-v16.mp4"
        v7.publish(movie, reels, audio, 0, b - a, work=OUT)
        if label != "single":
            clips.append((movie, a, b - a))
    v6.mux(MASTER, files, prev.OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=MARKS, master=MASTER)
    v7.review.proof(
        clips[0][0],
        [
            ("Outpost", 0, 36),
            ("Clear of the dish", 36, WIDE),
            ("At the glass", 0, 48),
            ("Looking right", 48, WINDOW),
            ("Acquisition", 0, 72),
            ("Broadside", 72, 168),
            ("Above the ridge", 0, 84),
            ("Highlands", 84, 202),
        ],
        {},
        OUT / "lunar.jpg",
        2,
        edition="MOON  16",
        unit="VIEWS",
        offsets={"At the glass": 4, "Looking right": 80, "Acquisition": 6, "Above the ridge": 8},
    )
    print("Verified", total, "frames and", len(CUT), "shots")


if __name__ == "__main__":
    build()
