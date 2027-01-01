"""Insert the D1 and D6 angles into the V21 launch and keep the original engine sync."""

from array import array
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
import wave

import json
from PIL import ImageChops, Image, ImageDraw

from timing import BEFORE, AFTER, BREAK, FRAMES, CONTACT, STARTS

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/departure"))
import cut21 as prev
from cut21 import MOVIES, N, edit, v6, v7, at, fade

OUT = ROOT / "renders/voyage22"
REELS = OUT / "reels"
MASTER = MOVIES / "Orion-voyage-v22.mp4"
LAUNCH = MOVIES / "Orion-launch-v22.mp4"
SOUND = OUT / "mix.wav"
CUT = []
for item in prev.CUT:
    if item[0] == "ignite21":
        CUT.extend((k, 0, n) for k, n in BEFORE)
        CUT.append(item)
        CUT.extend((k, 0, n) for k, n in AFTER)
    else:
        CUT.append(item)

LABELS = dict(
    release21="Station 04",
    desks22="D1 • Flight desks",
    taps22="Two taps",
    yan22="Yan hears Ilya",
    optics22="D6 • Camera service",
    mara22="Mara",
    ignite21="Main engine start",
    lens22="Through the glasses",
    home22="Earth",
)
A = at(CUT, "release21")
B = at(CUT, "outpost18")
SHORT = [item for item in CUT if item[0] in LABELS]
assert [k for k, _, _ in SHORT] == list(LABELS)


def cabin():
    # The fan stays on through the whole scene. Very little reaches us from
    # the drive until we cut back inside. The two metal contacts lead the look.
    rng = Random(22)
    low = [0.0, 0.0]
    fabric = [0.0, 0.0]
    out = array("h")
    for j in range(FRAMES * 2000):
        t = j / 48000
        rustle = exp(-(((t - 5.08) / 0.28) ** 2))
        thrust = min(1, max(0, (t - BREAK / 24) * 9))
        tap = 0
        for f, level in zip(CONTACT, (1, 0.82)):
            u = t - (f - 1) / 24
            if 0 <= u < 0.24:
                tap += level * (
                    5200 * exp(-48 * u) * sin(tau * 264 * u)
                    + 2450 * exp(-29 * u) * sin(tau * 1024 * u)
                    + 6200 * exp(-370 * u) * rng.uniform(-1, 1)
                )
        for c in range(2):
            low[c] += 0.012 * (rng.uniform(-1, 1) - low[c])
            fabric[c] += 0.34 * (rng.uniform(-1, 1) - fabric[c])
            fan = (
                78 * sin(tau * 58 * t + 0.1 * c)
                + 63 * sin(tau * 117.2 * t)
                + low[c] * (3300 + 4200 * thrust)
            )
            pulse = thrust * (214 * sin(tau * 38.1 * t) + 136 * sin(tau * 75.8 * t))
            out.append(
                round(
                    fan + pulse + tap * (1 - 0.18 * c) + fabric[c] * (95 + rustle * (450 + 410 * c))
                )
            )
    fade(out, [0, BREAK * N, len(out)], 3600)
    return out


def mix(total):
    with wave.open(str(prev.SOUND), "rb") as w:
        assert w.getparams()[:3] == (2, 2, 48000)
        pcm = array("h", w.readframes(w.getnframes()))
    room = cabin()
    a, b = (at(prev.CUT, k) * N for k in ("ignite21", "outpost18"))
    # Keep both exterior cues untouched. V21 already fades the station and ignition tails.
    pcm[b:b] = room[BREAK * N :]
    pcm[a:a] = room[: BREAK * N]
    assert len(pcm) == total * N
    v7.save(SOUND, pcm)
    return pcm


def glasses(image, anchor, frame):
    """Only the POV sees the AR card. Its leader terminates on the cartridge corner."""
    image = image.convert("RGB").resize((1440, 600), Image.Resampling.LANCZOS)
    card = Image.new("RGBA", image.size)
    pen = ImageDraw.Draw(card)
    x, y = anchor
    left, top = 1028, 84
    aqua = "#89efdc"
    pen.line(
        [(x + 11, y), (left + 105, y), (left + 135, y - 30), (left + 135, top + 132)],
        fill=aqua,
        width=2,
    )
    pen.ellipse((x - 8, y - 8, x + 8, y + 8), outline=aqua, width=2)
    pen.rounded_rectangle((left, top, left + 326, top + 132), radius=10, fill=(4, 16, 24, 201))
    pen.rectangle((left, top + 12, left + 3, top + 120), fill=aqua)
    pen.text((left + 21, top + 15), "AR   /   OPTICS  08", font=edit.face(20, True), fill=aqua)
    pen.text((left + 21, top + 44), "Mount locked", font=edit.face(32), fill="#f7fcff")
    # Illustrative samples at 4 Hz in the local test cradle.
    pen.text(
        (left + 21, top + 96),
        f"23.4 °C    {frame%6/24:.2f} s ago",
        font=edit.face(19, True),
        fill="#c9dbe5",
    )
    alpha = min(1, (frame + 1) / 6, (AFTER[0][1] - frame) / 8)
    image.paste(card, (0, 0), card.getchannel("A").point(lambda a: a * alpha))
    return image


def develop_ar():
    folder = OUT / "ar"
    folder.mkdir(exist_ok=True)
    anchor = json.loads((OUT / "anchor.json").read_text())
    for i in range(AFTER[0][1]):
        name = f"{STARTS['lens22']+i:04d}.png"
        with Image.open(OUT / "decks" / name) as image:
            glasses(image, anchor, i).save(folder / name, compress_level=1)


def build():
    REELS.mkdir(exist_ok=True, parents=True)
    total = edit.lists(OUT, CUT, prev.MARKS)
    assert total == 7358 + FRAMES and B - A == 600
    pcm = mix(total)
    shots = v7.takes("decks", BEFORE, work=OUT)
    develop_ar()
    shots += v7.takes("ar", AFTER[:1], work=OUT, start=STARTS["lens22"])
    shots += v7.takes("decks", AFTER[1:], work=OUT, start=STARTS["home22"])
    files = prev.sources()
    i = next(i for i, p in enumerate(files) if p.stem == "ignite21")
    files[i : i + 1] = shots[: len(BEFORE)] + [files[i]] + shots[len(BEFORE) :]
    short = files[i - 1 : i - 1 + len(SHORT)]
    assert [p.stem for p in short] == list(LABELS)
    track = pcm[A * N : B * N]
    fade(track, [0, len(track)])
    v7.publish(LAUNCH, short, track, 0, B - A, work=OUT)
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, [(LAUNCH, A, B - A)], cut=CUT, markers=prev.MARKS, master=MASTER)
    original = list(v7.review.proxy(prev.MASTER))
    current = list(v7.review.proxy(MASTER))
    # "wake" is used twice, so compare occurrences in edit order.
    added = {k for k, _ in BEFORE + AFTER}
    retained = [row for row in edit.timeline(CUT) if row[0] not in added]
    for old, new in zip(edit.timeline(prev.CUT), retained, strict=True):
        assert old[:3] == new[:3]
        k, _, _, a, b = old
        start = new[3]
        assert all(
            not ImageChops.difference(original[j], current[start + j - a]).getbbox()
            for j in range(a, b)
        ), k
    print("All 100 original shots match V21 at proxy resolution", flush=True)
    for path, cut, name, columns in [(LAUNCH, SHORT, "launch", 3), (MASTER, CUT, "boards", 5)]:
        v7.review.proof(
            path,
            cut,
            LABELS,
            OUT / (name + ".jpg"),
            columns,
            edition="CUT  22",
            offsets={"taps22": 18, "yan22": 23, "ignite21": 68},
        )


if __name__ == "__main__":
    build()
