"""Conform the two native Cycles sequences into a separate cut using the V6 masters."""

from array import array
from math import exp, sin, tau
from pathlib import Path
from random import Random
import subprocess as sp
import sys
import wave
import zipfile

from PIL import ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/outbound"))
import conform as v6
from conform import edit
import review

OUT = ROOT / "renders/voyage7"
REELS = OUT / "reels"
MOVIES = ROOT / "references"
MASTER = MOVIES / "Orion-voyage-v7.mp4"
LUNAR = MOVIES / "Orion-lunar-v7.mp4"
DOCK = MOVIES / "Orion-docking-v7.mp4"
WATCH = [("seats", 72), ("ridge", 38), ("glance", 22)]
CAPTURE = [("align", 44), ("port", 40), ("stbd", 36)]
EXTRA = sum(n for name, n in WATCH)
assert sum(n for _, n in CAPTURE) == dict((name, b - a) for name, a, b in v6.NEW)["dock"]
MARKERS = {**edit.CHAPTERS, **v6.MARKS}
CUT = []
for item in v6.CUT:
    if item[0] == "dock":
        CUT.extend((name, 0, n) for name, n in CAPTURE)
    else:
        CUT.append(item)
    if item[0] == "pass":
        CUT.extend((name, 0, n) for name, n in WATCH)


def takes(folder, ranges, *, work=OUT, start=1, grade=None):
    paths = []
    for name, n in ranges:
        frames = [work / folder / f"{i:04d}.png" for i in range(start, start + n)]
        dst = work / "reels" / f"{name}.mp4"
        if grade or not dst.exists() or max(p.stat().st_mtime for p in frames) > dst.stat().st_mtime:
            tmp = dst.with_suffix(".part.mp4")
            sp.run(
                [
                    *edit.FF,
                    "-framerate",
                    "24",
                    "-start_number",
                    str(start),
                    "-i",
                    work / folder / "%04d.png",
                    "-frames:v",
                    str(n),
                    "-vf",
                    "scale=1440:600:flags=lanczos,setsar=1,vignette=PI/6"
                    + ("," + grade if grade else ""),
                    *edit.ENC,
                    tmp,
                ],
                check=True,
            )
            edit.check(tmp, n)
            tmp.replace(dst)
        edit.check(dst, n)
        paths.append(dst)
        start += n
    return paths


def save(path, data):
    with wave.open(str(path), "wb") as w:
        w.setparams((2, 2, 48000, 0, "NONE", ""))
        w.writeframes(data.tobytes())


def soundtrack():
    with wave.open(str(v6.OUT / "mix.wav"), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    cut = v6.LAST * 4000
    # Carry the last exterior ambience into the cabin, with a quiet cloth
    # rustle as the left shoulder moves. Preserve both V6 servo cues exactly.
    rng = Random(91)
    room = array("h")
    samples = EXTRA * 2000
    low = [0.0, 0.0]
    fabric = [0.0, 0.0]
    for i in range(samples):
        t = i / 48000
        rustle = exp(-(((t - 1.42) / 0.26) ** 2)) + 0.55 * exp(-(((t - 3.1) / 0.22) ** 2))
        for side in range(2):
            low[side] += 0.017 * (rng.uniform(-1, 1) - low[side])
            fabric[side] += 0.26 * (rng.uniform(-1, 1) - fabric[side])
            hum = 93 * sin(tau * 57.2 * t + 0.13 * side) + 44 * sin(tau * 113.7 * t)
            value = low[side] * 3600 + hum + fabric[side] * (135 + (1280 - 570 * side) * rustle)
            if i < 12000:
                w = i / 12000
                value = value * w + pcm[cut - 2 - i * 2 + side] * (1 - w)
            elif samples - i <= 12000:
                w = (samples - 1 - i) / 12000
                value = value * w + pcm[cut + 2 * (samples - 1 - i) + side] * (1 - w)
            room.append(round(value))
    audio = pcm[:cut] + room + pcm[cut:]
    save(OUT / "mix.wav", audio)
    return audio


def publish(path, files, pcm, first, last, *, work=OUT):
    audio = work / (path.stem + ".wav")
    save(audio, pcm[first * 4000 : last * 4000])
    v6.mux(path, files, audio, None, last - first, work=work)
    review.validate(path, last - first, [])


def verify(total, clips, *, cut=CUT, markers=MARKERS, master=MASTER):
    events = list(edit.timeline(cut))
    marks = [(a, markers[name]) for name, _, _, a, _ in events if name in markers]
    review.validate(master, total, marks)
    full = list(review.proxy(master))
    assert len(full) == total
    for name, _, _, a, b in events:
        assert any(ImageChops.difference(full[a], x).getbbox() for x in full[a + 1 : b]), name
    for path, start, n in clips:
        clip = list(review.proxy(path))
        assert len(clip) == n
        err = max(
            ImageStat.Stat(ImageChops.difference(x, full[start + i])).mean[0] for i, x in enumerate(clip)
        )
        print(path.name, n, "frames, max edit difference", err)
        assert err < 0.1


def archive(work=OUT, cut=CUT, version=7, *, sources=()):
    filename = work / f"Orion-edit-v{version}.zip"
    with zipfile.ZipFile(filename, "w") as z:
        for name in sorted({i[0] for i in cut}):
            take = next(
                p / (name + ".mp4")
                for p in (work / "reels", work, *sources, REELS, v6.REELS, v6.OUT, v6.OLD / "reels")
                if (p / (name + ".mp4")).is_file()
            )
            z.write(take, "reels/" + take.name)
        for name in ["edit.csv", "Orion.edl", "chapters.txt", "mix.wav", "boards.jpg"]:
            z.write(work / name, name)
    with zipfile.ZipFile(filename) as z:
        assert z.testzip() is None


def main():
    REELS.mkdir(parents=True, exist_ok=True)
    capture = takes("capture", CAPTURE)
    audio = soundtrack()
    dock_at = v6.LAST + EXTRA + v6.RECALL
    dock_n = v6.SECURE - v6.RECALL
    publish(DOCK, [v6.REELS / "recall.mp4", *capture], audio, dock_at, dock_at + dock_n)
    watch = takes("watch", WATCH)
    moon = [v6.OUT / "scope.mp4", v6.OUT / "pass.mp4", *watch]
    publish(LUNAR, [v6.CACHE / "station.mp4", *moon], audio, v6.STATION, v6.LAST + EXTRA)
    files = [v6.CACHE / "assembly.mp4", *moon]
    for name, _, _ in v6.NEW:
        files.extend(capture if name == "dock" else [v6.REELS / (name + ".mp4")])
    files.append(v6.CACHE / "flight.mp4")
    total = edit.lists(OUT, CUT, MARKERS)
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    verify(total, [(DOCK, dock_at, dock_n), (LUNAR, v6.STATION, v6.LAST + EXTRA - v6.STATION)])
    labels = {row[0]: row[2] for row in v6.PLAN}
    labels.update(
        seats="Lunar watch",
        ridge="Last ridge",
        glance="Night side",
        align="Final approach",
        port="Port capture",
        stbd="Starboard capture",
    )
    review.proof(MASTER, CUT, labels, OUT / "boards.jpg", 4, edition="CUT  07")
    archive()
    print(len(CUT), "shots verified")


if __name__ == "__main__":
    main()
