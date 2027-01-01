"""Cut 8. Keep cut 7 intact, including its clean seats and lunar monitor takes."""

import sys
from pathlib import Path
from array import array
import wave
from random import Random
from math import tau, sin

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/inserts"))
import assemble as v7
from assemble import v6, edit, review, MOVIES

OUT = ROOT / "renders/voyage8"
REELS = OUT / "reels"
REELS.mkdir(exist_ok=True, parents=True)
MASTER = MOVIES / "Orion-voyage-v8.mp4"
SCENES = MOVIES / "Orion-scenes-v8.mp4"
LUNAR = MOVIES / "Orion-lunar-v8.mp4"
DOCK = MOVIES / "Orion-docking-v8.mp4"
PORTRAIT = MOVIES / "Orion-portraits-v8.mp4"
WAKE = MOVIES / "Orion-awakening-v8.mp4"
FACES = [("yanview", 56), ("ilyaview", 64)]
THRUST = [("drift", 44), ("trim", 44), ("counter", 56), ("settle", 48)]
LATCH = [("pin01", 24), ("stbd", 36)]
MOON = [("apron", 156), ("track", 216), ("orbit", 84), ("seats", 72), ("ridge", 38), *FACES]
MARKERS = {**v7.MARKERS, "apron": "Lunar Flyby", "drift": "Outbound"}
CUT = []
for item in v7.CUT:
    name = item[0]
    if name == "surface":
        CUT.extend((n, 0, length) for n, length in MOON)
    elif name == "recall":
        CUT.extend((n, 0, length) for n, length in THRUST + LATCH)
    elif name == "iris":
        CUT.append(("awake", 0, item[2] - item[1]))
    elif name not in ("scope", "pass", "seats", "ridge", "glance", "align", "port", "stbd"):
        CUT.append(item)


def at(cut, name):
    return next(a for n, _, _, a, _ in edit.timeline(cut) if n == name)


def take(name):
    return next(
        d / (name + ".mp4") for d in (REELS, OUT, v7.REELS, v6.REELS) if (d / (name + ".mp4")).is_file()
    )


def sound():
    # Keep telescope motor and hard contacts locked to their original picture cues.
    with wave.open(str(v7.OUT / "mix.wav"), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    rng = Random(519)

    def room(start, end, count):
        tone = array("h")
        low = [0.0, 0.0]
        fade = 7200
        for i in range(count * 2000):
            for ch in range(2):
                low[ch] += 0.013 * (rng.uniform(-1, 1) - low[ch])
                y = low[ch] * 4300 + 94 * sin(tau * 57.2 * i / 48000 + 0.08 * ch)
                j = count * 2000 - 1 - i
                if i < fade:
                    y += (1 - i / fade) * (pcm[start * 4000 - 2 - 2 * i + ch] - y)
                if j < fade:
                    y += (1 - j / fade) * (pcm[end * 4000 + 2 * j + ch] - y)
                tone.append(round(y))
        return tone

    # Splice from the end back so all source addresses remain in cut 7 time.
    recall = at(v7.CUT, "recall")
    latch = at(v7.CUT, "stbd") - 24
    pcm[recall * 4000 : latch * 4000] = room(recall, latch, sum(n for _, n in THRUST))
    for name, delta in [("glance", 98), ("pass", 71), ("scope", 38)]:
        split = at(v7.CUT, name) - 12
        pcm[split * 4000 : split * 4000] = room(split, split, delta)
    v7.save(OUT / "mix.wav", pcm)
    return pcm


def lunar(audio):
    v7.takes("graded/orbit", [("orbit", 84)], work=OUT)
    v7.takes("portrait", FACES, work=OUT)
    files = [take(n) for n, _ in MOON]
    for path, (_, length) in zip(files, MOON):
        edit.check(path, length)
    end = at(CUT, "escort")
    v7.publish(LUNAR, files, audio, at(CUT, "apron"), end, work=OUT)
    v7.publish(PORTRAIT, files[-4:], audio, at(CUT, "seats"), end, work=OUT)
    return files


def original(name, lo, hi):
    return v6.cache_section(name, lo, hi, cache=OUT / "cache")


def medbay(audio):
    # Keep both ends of the original push-in, including the day card and fade.
    a = at(edit.CUT, "wake")
    _, _, _, b, c = next(row for row in v6.ORIGINAL if row[0] == "iris")
    d = at(edit.CUT, "stern")
    files = [
        original("stir", a, b),
        # Match the cooler infirmary light in the surrounding wide shots.
        *v7.takes(
            "awake", [("awake", c - b)], work=OUT, grade="eq=saturation=0.76:gamma=1.04:gamma_b=1.035"
        ),
        original("turn", c, d),
    ]
    v7.publish(WAKE, files, audio, at(CUT, "wake"), at(CUT, "stern"), work=OUT)
    return [original("flight", v6.LAST, a), *files, original("cutoff", d, v6.ORIGINAL[-1][-1])]


def highlights(audio, moon, docking, recovery):
    """Consecutive extracts for review, with a brief audio fade at each join."""
    events = list(edit.timeline(CUT))
    frames = []
    pcm = array("h")
    clips = []
    marks = {"apron": "Lunar Flyby", "seats": "Yan and Ilya", "drift": "Scout Capture", "stir": "Mara"}
    for path, first, last in [
        (LUNAR, "apron", "escort"),
        (DOCK, "drift", "earth"),
        (WAKE, "wake", "stern"),
    ]:
        start, end = at(CUT, first), at(CUT, last)
        clips.append((path, len(pcm) // 4000, end - start))
        for n, lo, hi, a, _ in events:
            if start <= a < end:
                # The two handles of the same wide take surround the macro.
                if n == "wake":
                    n = "stir" if lo == 0 else "turn"
                    lo, hi = 0, hi - lo
                frames.append((n, lo, hi))
        part = audio[start * 4000 : end * 4000]
        for i in range(9600):
            gain = (i // 2) / 4800
            part[i] = round(part[i] * gain)
            part[-1 - i] = round(part[-1 - i] * gain)
        pcm.extend(part)
    work = OUT / "highlights"
    count = edit.lists(work, frames, marks, "Orion | Selected Scenes")
    v7.save(work / "mix.wav", pcm)
    v6.mux(
        SCENES, [*moon, *docking, *recovery], work / "mix.wav", work / "chapters.txt", count, work=work
    )
    v7.verify(count, clips, cut=frames, markers=marks, master=SCENES)


def main():
    audio = sound()
    moon = lunar(audio)
    if "--lunar" in sys.argv:
        return
    v7.takes("rcs", THRUST + LATCH, work=OUT)
    docking = [take(n) for n, _ in THRUST + LATCH]
    v7.publish(DOCK, docking, audio, at(CUT, "drift"), at(CUT, "earth"), work=OUT)
    files = [original("assembly", 0, v6.STATION), *moon]
    for name, _, _ in v6.NEW:
        if name == "recall":
            files.extend(docking)
        elif name != "dock":
            files.append(take(name))
    flight, *recovery, cutoff = medbay(audio)
    files.extend([flight, *recovery, cutoff])
    highlights(audio, moon, docking, recovery)
    total = edit.lists(OUT, CUT, MARKERS)
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    clips = [
        (path, at(CUT, start), at(CUT, end) - at(CUT, start))
        for path, start, end in [
            (LUNAR, "apron", "escort"),
            (DOCK, "drift", "earth"),
            (PORTRAIT, "seats", "escort"),
            (WAKE, "wake", "stern"),
        ]
    ]
    v7.verify(total, clips, cut=CUT, markers=MARKERS, master=MASTER)
    board(MASTER, OUT, 8)
    v7.archive(OUT, CUT, 8)
    print(len(CUT), "shots verified")


def board(master, work, version):
    labels = {row[0]: row[2] for row in v6.PLAN}
    labels.update(
        apron="Far side station",
        track="Acquisition",
        orbit="Low pass",
        seats="Lunar watch",
        ridge="Last ridge",
        yanview="Yan",
        ilyaview="Ilya",
        awake="First light",
        drift="Final approach",
        trim="Trim jets",
        counter="Counterpulse",
        settle="Alignment",
        pin01="Port capture",
        stbd="Starboard capture",
    )
    # Show the station in the wide shot, open eyes and actual valve openings.
    offsets = dict(
        apron=10,
        track=115,
        orbit=39,
        yanview=49,
        ilyaview=55,
        awake=31,
        drift=22,
        trim=8,
        counter=32,
        pin01=21,
        stbd=17,
    )
    review.proof(
        master, CUT, labels, work / "boards.jpg", 4, edition=f"CUT  {version:02d}", offsets=offsets
    )


if __name__ == "__main__":
    main()
