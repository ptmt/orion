"""Cut 26. Replace the first two reels, then return to Mara's recording."""

from array import array
import csv
from math import exp, sin, tau
from pathlib import Path
from random import Random
import subprocess as sp
import sys
import wave

from PIL import Image, ImageChops, ImageDraw, ImageFilter
from plan import SHOTS, spans

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cast"))
import cut25 as cast
from cut25 import edit, v6, v7, SIZE, MOVIES, N, ENC

OUT = cast.OUT.parent / "voyage26"
REELS = OUT / "reels"
SCENE = MOVIES / "Orion-assembly-v26.mp4"
MASTER = MOVIES / "Orion-voyage-v26.mp4"
ROLLS = {k: (unit, a, b, title) for unit in SHOTS for k, a, b, title in spans(unit)}
assert [k for k, *_ in cast.CUT[:4]] == ["shield", "sector", "wave", "bay17"]
CUT = [(k, 0, b - a + 1) for k, (_, a, b, _) in ROLLS.items()] + cast.CUT[2:]
MARKS = {k: v for k, v in cast.MARKS.items() if k != "shield"}
MARKS["hall"] = "Shield Fit Check"
LABELS = {
    **cast.prev.prev.LABELS,
    "wave": "Mara on the shop floor",
    "return": "Mara wakes",
    **{k: label for k, (*_, label) in ROLLS.items()},
}
AT = {k: a for k, _, _, a, b in edit.timeline(CUT)}
OLD = {k: a for k, _, _, a, b in edit.timeline(cast.CUT)}
END = AT["bay17"]
edit.W, edit.H = SIZE


def title(k):
    if k == "hall":
        tag, line = "EARTH   /   SHIELD FIT CHECK", "O R I O N"
    elif k == "upright":
        tag, line = "BOW SHIELD   /   19.5 m", "Alignment survey"
    else:
        return None
    # Keep the workers and the supports visible along the lower edge.
    plate = Image.new("RGBA", SIZE)
    ImageDraw.Draw(plate).ellipse((-480, -330, 700, 260), fill=(0, 5, 12, 168))
    plate = plate.filter(ImageFilter.GaussianBlur(105))
    draw = ImageDraw.Draw(plate)
    draw.rectangle((98, 89, 132, 92), fill="#ffab60")
    draw.text((149, 90), tag, font=edit.face(24, True), anchor="lm", fill="#ffcd94")
    draw.text((97, 147), line, font=edit.face(52), anchor="lm", fill="#f8fbff")
    return plate


def develop(k):
    if k not in ROLLS:
        return cast.REELS / (k + ".mp4")
    unit, first, last, _ = ROLLS[k]
    src = [OUT / unit / f"{i:04d}.png" for i in range(first, last + 1)]
    dst = REELS / (k + ".mp4")
    tmp = dst.with_suffix(".part.mp4")
    mtime = max(p.stat().st_mtime for p in [*src, Path(__file__), HERE / "plan.py"])
    if dst.exists() and dst.stat().st_mtime >= mtime:
        edit.check(dst, len(src))
        return dst
    plate = title(k)
    cmd = [
        *edit.FF,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x800",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        "vignette=PI/6",
        *ENC,
        tmp,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for i, path in enumerate(src):
            with Image.open(path) as raw:
                assert raw.size == SIZE and raw.format == "PNG", path
                frame = raw.convert("RGB")
            if plate:
                opacity = max(0, min(1, (i - 5) / 10, (len(src) - 4 - i) / 10))
                frame.paste(
                    plate, (0, 0), plate.getchannel("A").point(lambda x: x * opacity)
                )
            if k == "hall" and i < 10:
                frame = frame.point(lambda x: x * i / 10)
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(k)
    edit.check(tmp, len(src))
    tmp.replace(dst)
    print(k, len(src), flush=True)
    return dst


def sound():
    # Keep the original synchronized nut runner and the footfalls beside Mara.
    with wave.open(str(cast.prev.SOUND), "rb") as src:
        assert src.getparams()[:3] == (2, 2, 48000)
        old = array("h", src.readframes(src.getnframes()))
    pcm = array("h", [0]) * (AT["wave"] * N)
    # Bridge the two time cuts with a crossfaded loop of hall ventilation.
    for i in range(len(pcm)):
        j = i % (56 * N)
        w = min(1, j / (6 * N))
        pcm[i] = round(w * old[12 * N + j] + (1 - w) * old[68 * N + j])

    def lay(start, a, b, fade_out=True):
        for i in range((b - a) * N):
            w = min(1, i / (3 * N))
            if fade_out:
                w = min(w, ((b - a) * N - 1 - i) / (3 * N))
            j = start * N + i
            pcm[j] = round(old[a * N + i] * w + pcm[j] * (1 - w))

    lay(AT["torque"] - 12, OLD["sector"] - 12, OLD["wave"] + 5)
    lay(AT["wave"] - 8, OLD["wave"] - 8, OLD["wave"], fade_out=False)
    rng = Random(26)

    def motor(start, frames, hz, gain):
        phase = 0
        count = frames * 2000
        for i in range(count):
            t = i / 48000
            speed = sin(i * tau / (2 * count))
            phase += tau * hz * (0.62 + 0.38 * speed) / 48000
            val = (
                gain
                * speed
                * (sin(phase) + 0.23 * sin(phase * 4.06) + rng.uniform(-0.29, 0.29))
            )
            for side in range(2):
                j = start * N + 2 * i + side
                pcm[j] += round(val * (1 + (0.5 - side) * 0.43 * sin(t)))

    def latch(f, hz, gain):
        for i in range(24000):
            t = i / 48000
            val = gain * (
                exp(-18 * t) * sin(tau * hz * t)
                + 0.47 * exp(-29 * t) * sin(tau * hz * 2.71 * t)
                + exp(-211 * t) * rng.uniform(-0.8, 0.8)
            )
            for delay, level in [(0, 1), (2130, 0.18), (4900, 0.07)]:
                j = f * N + 2 * (i + delay)
                pcm[j] += round(val * level)
                pcm[j + 1] += round(val * level * 0.89)

    motor(4, 211, 89, 760)
    latch(215, 97, 4300)
    motor(AT["datum"] + 3, 34, 308, 680)
    latch(AT["datum"] + 36, 426, 1490)
    latch(AT["report"] + 14, 729, 1200)
    cast.fade(pcm, [0])
    pcm.extend(old[OLD["wave"] * N :])
    return pcm


def build(excerpt):
    REELS.mkdir(parents=True, exist_ok=True)
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 8092 and END == 556 and len(CUT) == 114
    with (OUT / "sources.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["shot", "in", "out", "source", "first"])
        for k, _, _, a, b in edit.timeline(CUT):
            if k in ROLLS:
                unit, first, *_ = ROLLS[k]
                rows.writerow([k, a, b, unit, first])
            else:
                rows.writerow([k, a, b, "../voyage25/reels/" + k + ".mp4", 0])
    opening = CUT[: len(ROLLS) + 1]
    files = [develop(k) for k, *_ in opening]
    pcm = sound()
    assert len(pcm) == total * N
    preview = pcm[: END * N]
    cast.fade(preview, [len(preview)])
    v7.publish(SCENE, files, preview, 0, END, work=OUT)
    v7.review.proof(
        SCENE,
        opening,
        LABELS,
        OUT / "hangar.png",
        3,
        edition="SHIELD FIT CHECK",
        offsets={"register": 14, "flush": 11, "torque": 57},
    )
    if excerpt:
        return
    files.extend(develop(k) for k, *_ in CUT[len(opening) :])
    v7.save(OUT / "mix.wav", pcm)
    v6.mux(MASTER, files, OUT / "mix.wav", OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, [(SCENE, 0, END)], cut=CUT, markers=MARKS, master=MASTER)
    current = v7.review.proxy(MASTER)
    original = v7.review.proxy(cast.MASTER)
    for _ in range(AT["wave"]):
        next(current)
    for _ in range(OLD["wave"]):
        next(original)
    for i, (before, after) in enumerate(zip(original, current, strict=True)):
        assert ImageChops.difference(before, after).getbbox() is None, i
    v7.review.proof(
        MASTER,
        CUT,
        LABELS,
        OUT / "boards.jpg",
        5,
        edition="CUT  26",
        offsets={"gravity23": 65, "pulseD4": 33, "power": 24, "react": 13},
    )
    print("Verified 114 shots and the retained picture from Mara's wave onward.")


if __name__ == "__main__":
    build("--excerpt" in sys.argv)
