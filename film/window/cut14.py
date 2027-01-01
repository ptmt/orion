"""Replace only the station view. Keep the scope cue, flight and crew on their source frames."""

from array import array
from math import cos, pi
from pathlib import Path
from random import Random
import sys
import wave
from framing import WIDE, WINDOW

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/motion"))
import cut13 as prev
from cut13 import MOVIES, at, edit, v6, v7

OUT = ROOT / "renders/voyage14"
STATION = [("court14", 0, WIDE), ("window14", 0, WINDOW)]
CUT = [s for shot in prev.CUT for s in (STATION if shot[0] == "rise13" else [shot])]
MARKS = prev.MARKERS.copy()
MARKS["court14"] = MARKS.pop("rise13")
N = 4000  # Interleaved 48 kHz stereo samples per frame.


def mix(total):
    with wave.open(str(prev.OUT / "mix.wav"), "rb") as track:
        assert track.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", track.readframes(track.getnframes()))
    start = at(CUT, "court14") * N
    old_end = at(prev.CUT, "scope13") * N
    end = at(CUT, "scope13") * N
    assert start == at(prev.CUT, "rise13") * N
    assert len(pcm) + end - old_end == total * N

    # Low, diffuse ventilation comes in just before the cut indoors. Crossfade
    # to the mount recording before its motor starts five frames before the scope.
    bed = array("h", [0]) * (end - start)
    rng = Random(14)
    for channel in (0, 1):
        for step, volume in [(891, 245), (146, 82), (27, 20)]:
            last = 0
            for sample in range(0, len(bed) // 2, step):
                new = rng.gauss(0, volume)
                for k in range(min(step, len(bed) // 2 - sample)):
                    bed[2 * (sample + k) + channel] += round(last + (new - last) * k / step)
                last = new

    def ease(t):
        return 0.5 - 0.5 * cos(pi * min(1, max(0, t)))

    for j in range(0, len(bed), 2):
        t = j / N
        level = 0.15 + 0.85 * ease((t - WIDE + 6) / 17)
        left = 1 - ease(t / 14)
        right = ease((t - WIDE - WINDOW + 22) / 14)
        for k in [j, j + 1]:
            bed[k] = round(
                left * pcm[start + k]
                + (1 - left - right) * level * bed[k]
                + right * pcm[old_end - len(bed) + k]
            )
    pcm[start:old_end] = bed
    assert len(pcm) == total * N
    v7.save(OUT / "mix.wav", pcm)
    return pcm


def build():
    total = edit.lists(OUT, CUT, MARKS)
    files = prev.sources()
    pos = [p.stem for p in files].index("rise13")
    files[pos : pos + 1] = [OUT / "reels" / (key + ".mp4") for key, _, _ in STATION]
    names = [p.stem for p in files]
    pcm = mix(total)
    clips = []
    for label, first, last in [("lunar", "court14", "watch"), ("watch", "limb", "escort")]:
        reels = files[names.index(first) : names.index(last)]
        a, b = at(CUT, first), at(CUT, last)
        audio = pcm[a * N : b * N]
        for j in range(12000):
            for k in (j, -1 - j):
                audio[k] = round(audio[k] * (j // 2) / 6000)
        movie = MOVIES / f"Orion-{label}-v14.mp4"
        v7.publish(movie, reels, audio, 0, b - a, work=OUT)
        clips.append((movie, a, b - a))
        print(movie, b - a, "frames", flush=True)
    shots = [
        (name, lo, hi)
        for name, lo, hi, a, b in edit.timeline(CUT)
        if at(CUT, "limb") <= a < at(CUT, "escort")
    ]
    labels = dict(prev.LABELS, court14="Lunar station", window14="At the window")
    offsets = dict(prev.OFFSETS, court14=16, window14=8)
    v7.review.proof(
        movie, shots, labels, OUT / "lunar.jpg", 2, edition="WATCH  14", offsets=offsets
    )
    if "--master" in sys.argv:
        master = MOVIES / "Orion-voyage-v14.mp4"
        v6.mux(master, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
        v7.verify(total, clips, cut=CUT, markers=MARKS, master=master)


if __name__ == "__main__":
    build()
