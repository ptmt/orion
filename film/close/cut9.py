"""Replacements on the locked 6,660-frame edit. Preserve all earlier masters."""

import sys
import wave
import shutil
from pathlib import Path
from array import array

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/reaction"))
import cut as v8
from cut import CUT, MARKERS, edit, v6, v7, at, MOVIES

OUT = ROOT / "renders/voyage9"
REELS = OUT / "reels"
REELS.mkdir(exist_ok=True, parents=True)
MASTER = MOVIES / "Orion-voyage-v9.mp4"
LUNAR = MOVIES / "Orion-lunar-v9.mp4"
WATCH = MOVIES / "Orion-portraits-v9.mp4"
MARA = MOVIES / "Orion-awakening-v9.mp4"
PREVIEW = MOVIES / "Orion-scenes-v9.mp4"


def excerpt(dst, files, pcm, first, last):
    a, b = at(CUT, first), at(CUT, last)
    v7.publish(dst, files, pcm, a, b, work=OUT)
    return dst, a, b - a


def assemble():
    shutil.copyfile(v8.OUT / "mix.wav", OUT / "mix.wav")
    with wave.open(str(OUT / "mix.wav"), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    moon = [OUT / "apron.mp4", OUT / "track.mp4", v8.take("orbit")]
    cache = v8.OUT / "cache"
    clips = [excerpt(LUNAR, moon, pcm, "apron", "seats")]
    if "--lunar" in sys.argv:
        return
    faces = v7.takes("portrait", v8.FACES, work=OUT)
    cabin = [v8.take("seats"), v8.take("ridge"), *faces]
    clips.append(excerpt(WATCH, cabin, pcm, "seats", "escort"))
    eye = v7.takes(
        "awake", [("awake", 47)], work=OUT, grade="eq=saturation=0.69:gamma=1.02:gamma_b=1.06"
    )
    recovery = [cache / "stir.mp4", *eye, cache / "turn.mp4"]
    clips.append(excerpt(MARA, recovery, pcm, "wake", "stern"))
    selected(pcm, clips, [*moon, *cabin, *recovery])
    files = [cache / "assembly.mp4", *moon, *cabin]
    for name, _, _ in v6.NEW:
        if name == "recall":
            files.extend(v8.take(n) for n, _ in v8.THRUST + v8.LATCH)
        elif name != "dock":
            files.append(v8.take(name))
    files.extend([cache / "flight.mp4", *recovery, cache / "cutoff.mp4"])
    total = edit.lists(OUT, CUT, MARKERS)
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, [*clips, (v8.DOCK, at(CUT, "drift"), 252)], cut=CUT, markers=MARKERS, master=MASTER)
    v8.board(MASTER, OUT, 9)
    v7.archive(OUT, CUT, 9, sources=(v8.REELS,))
    print(len(CUT), "shots verified")


def selected(audio, clips, files):
    work = OUT / "scenes"
    pcm = array("h")
    preview = []
    shots = []
    for path, a, n in clips:
        preview.append((path, len(pcm) // 4000, n))
        for name, lo, hi, t, _ in edit.timeline(CUT):
            if a <= t < a + n:
                if name == "wake":
                    name = "stir" if lo == 0 else "turn"
                    lo, hi = 0, hi - lo
                shots.append((name, lo, hi))
        pcm.extend(audio[a * 4000 : (a + n) * 4000])
    # Preserve the continuous sound across the exterior/monitor transition.
    join = preview[-1][1] * 4000
    for i in range(9600):
        for j in (i, -1 - i, join - 1 - i, join + i):
            pcm[j] = round(pcm[j] * (i // 2) / 4800)
    marks = {"apron": "Lunar Flyby", "seats": "Yan and Ilya", "stir": "Mara"}
    n = edit.lists(work, shots, marks, "Orion | Selected Scenes")
    v7.save(work / "mix.wav", pcm)
    v6.mux(PREVIEW, files, work / "mix.wav", work / "chapters.txt", n, work=work)
    v7.verify(n, preview, cut=shots, markers=marks, master=PREVIEW)


if __name__ == "__main__":
    assemble()
