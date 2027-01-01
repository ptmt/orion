"""Conform Cut 23. Play the engine cue inside D1 and cut outside under steady thrust."""

from array import array
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
import wave

from PIL import Image, ImageChops, ImageDraw

from drop import PROPS, START, LENGTH, BURN, FPS, thrust

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/horizon"))
import cut22 as prev
from cut22 import MOVIES, N, edit, v6, v7, at, fade

OUT = ROOT / "renders/voyage23"
REELS = OUT / "reels"
MASTER = MOVIES / "Orion-voyage-v23.mp4"
LAUNCH = MOVIES / "Orion-launch-v23.mp4"
DETAIL = MOVIES / "Orion-gravity-v23.mp4"
SOUND = OUT / "mix.wav"
MARKS = prev.prev.MARKS
CUT, LABELS = [], {}
for item in prev.CUT:
    name = item[0]
    if name == "ignite21":
        CUT.extend([("gravity23", 0, LENGTH), ("drive23", 0, BURN)])
        LABELS.update(gravity23="D1 • First weight", drive23="Under thrust")
    elif name == "home22":
        CUT.append(("home23", 0, 60))
        LABELS["home23"] = "D1 • Under way"
    else:
        CUT.append(item)
        if name in prev.LABELS:
            LABELS[name] = prev.LABELS[name]

SHORT = [item for item in CUT if item[0] in LABELS]
A, I, B = (at(CUT, k) for k in ("release21", "gravity23", "outpost18"))


def sound(engine):
    # The original hull pickup starts at ignition. The fan and low rumble
    # continue through the exterior cut. All contacts use subframe timing.
    rng = Random(23)
    samples = (LENGTH + BURN) * N // 2
    lane = [0.0] * samples
    for part, pitch, level, ring in zip(PROPS, (116, 333, 764), (5100, 3400, 6100), (42, 59, 39)):
        hits = part.hits()
        for hit, speed in hits:
            first = round(48000 * (START / FPS + hit))
            gain = level * speed / hits[0][1]
            for j in range(11000):
                t = j / 48000
                lane[first + j] += gain * (
                    exp(-ring * t) * sin(tau * pitch * t)
                    + 0.62 * exp(-2 * ring * t) * sin(tau * pitch * 2.71 * t)
                    + exp(-195 * t) * rng.uniform(-1, 1)
                )
    result = array("h")
    low = [0.0, 0.0]
    hull = 0.0
    for i, click in enumerate(lane):
        t = i / 48000 - START / FPS
        exterior = min(1, max(0, 0.5 + 6 * (t - (LENGTH - START) / FPS)))
        hull += 0.025 * (rng.uniform(-1, 1) - hull)
        rumble = thrust(t) * (
            424 * sin(tau * 38.1 * t) + 211 * sin(tau * 75.8 * t) + hull * (3600 + exterior * 7400)
        )
        for side in range(2):
            low[side] += 0.012 * (rng.uniform(-1, 1) - low[side])
            fan = 78 * sin(tau * 58 * t + 0.1 * side) + 63 * sin(tau * 117.2 * t) + low[side] * 3300
            j = 2 * i + side - START * N
            start = engine[j] if 0 <= j < len(engine) else 0
            result.append(
                round(
                    fan * (1 - exterior)
                    + start * (0.85 - 0.49 * thrust(t))
                    + rumble
                    + click * (0.83 + 0.17 * side)
                )
            )
    fade(result, [0, len(result)], 3600)
    print("New mix peak", max(map(abs, result)), flush=True)
    return result


def mix(total):
    with wave.open(str(prev.SOUND), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    first, end = [at(prev.CUT, name) * N for name in ("ignite21", "lens22")]
    assert first == I * N and end - first == 96 * N
    pcm[first:end] = sound(pcm[first + FPS * N : end])
    assert len(pcm) == total * N
    v7.save(SOUND, pcm)
    return pcm


def board():
    # Keep the instrument readable in a side-by-side inspection of the same view.
    frames = [
        (17, "Free drift"),
        (49, "Ignition"),
        (65, "Thrust builds"),
        (71, "Log down"),
        (77, "Tape rebounds"),
        (108, "At rest"),
    ]
    sheet = Image.new("RGB", (1488, 1138), "#0a1119")
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (18, 19),
        "O R I O N     /     D1     /     MAIN ENGINE START",
        font=edit.face(24, True),
        fill="#ecc084",
    )
    for j, (f, name) in enumerate(frames):
        x, y = 16 + (j % 2) * 736, 72 + (j // 2) * 354
        with Image.open(OUT / "gravity" / f"{f:04d}.png") as im:
            sheet.paste(im.resize((720, 300), Image.Resampling.LANCZOS), (x, y))
        draw.text(
            (x + 4, y + 309),
            f"T{(f - 1 - START) / FPS:+.2f} s",
            font=edit.face(18, True),
            fill="#efb365",
        )
        draw.text((x + 132, y + 307), name, font=edit.face(22), fill="#e8f0f3")
    sheet.save(OUT / "gravity.jpg", quality=96, subsampling=0)


def verify(total):
    v7.verify(
        total, [(LAUNCH, A, B - A), (DETAIL, I, LENGTH)], cut=CUT, markers=MARKS, master=MASTER
    )
    original = list(v7.review.proxy(prev.MASTER))
    current = list(v7.review.proxy(MASTER))
    old = [row for row in edit.timeline(prev.CUT) if row[0] not in {"ignite21", "home22"}]
    new = [row for row in edit.timeline(CUT) if row[0] not in {"gravity23", "drive23", "home23"}]
    for src, dst in zip(old, new, strict=True):
        assert src[:3] == dst[:3]
        for i in range(src[4] - src[3]):
            assert not ImageChops.difference(
                original[src[3] + i], current[dst[3] + i]
            ).getbbox(), src
    print(f"All {len(old)} retained shots match Cut 22 at proxy resolution", flush=True)


def build():
    REELS.mkdir(exist_ok=True, parents=True)
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 7766 and B - A == 672
    pcm = mix(total)
    drive = v7.takes(
        prev.prev.OUT / "graded/ignite", [("drive23", BURN)], work=OUT, start=97 - BURN
    )
    gravity = v7.takes("gravity", [("gravity23", LENGTH)], work=OUT)
    files = prev.prev.sources()
    i = next(i for i, p in enumerate(files) if p.stem == "ignite21")
    before = [prev.REELS / (k + ".mp4") for k, _ in prev.BEFORE]
    after = [prev.REELS / "lens22.mp4"] + v7.takes("returning", [("home23", 60)], work=OUT)
    files[i : i + 1] = before + gravity + drive + after
    short = files[i - 1 : i - 1 + len(SHORT)]
    assert [p.stem for p in short] == list(LABELS)
    for path, reels, a, b in [(DETAIL, gravity, I, I + LENGTH), (LAUNCH, short, A, B)]:
        track = pcm[a * N : b * N]
        fade(track, [0, len(track)])
        v7.publish(path, reels, track, 0, b - a, work=OUT)
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    board()
    verify(total)
    for path, cut, name, columns in [(LAUNCH, SHORT, "launch", 2), (MASTER, CUT, "boards", 5)]:
        v7.review.proof(
            path,
            cut,
            LABELS,
            OUT / (name + ".jpg"),
            columns,
            edition="CUT  23",
            offsets={"taps22": 18, "yan22": 23, "gravity23": 65},
        )


if __name__ == "__main__":
    build()
