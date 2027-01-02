"""Conform Cut 28 from clean plates, retained H.264 reels and the freight unit."""

import csv
from pathlib import Path
import subprocess as sp
import sys
import wave
from PIL import ImageChops
from shots import SETS, spans

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fit"))
import cut26 as old
from cut26 import edit, cast, v6, v7, ENC, MOVIES

RENDER = old.OUT.parent
OUT = RENDER / "voyage28"
REELS = OUT / "reels"
MASTER = MOVIES / "Orion-voyage-v28.mp4"
SCENE = MOVIES / "Orion-assembly-v28.mp4"
NEW = {n: (OUT / unit, a, b, label) for unit in SETS for n, a, b, label in spans(unit)}
INSERT = [(k, 0, b - a + 1) for k, (_, a, b, _) in NEW.items()]
CUT = old.CUT[:9] + INSERT + old.CUT[9:]
MARKS = {**old.MARKS, "tie": "Shield Delivery"}
LABELS = {
    **old.LABELS,
    **{k: label for k, (*_, label) in NEW.items()},
    "bay17": "Tank cradle",
    "id17": "Tank 06B",
    "seat17": "Cradle lock",
    "pair": "Tanker approach",
}
EVENTS = list(edit.timeline(CUT))
AT = {k: a for k, _, _, a, b in EVENTS}
assert len(AT) == len(CUT) == 133 and AT["tie"] == 556 and AT["bay17"] == 1686

# The old reels include editorial artwork. Go back to unlettered photography.
CLEAN = {
    "hall": (old.OUT / "table", 1),
    "upright": (old.OUT / "survey", 45),
    "pair": (RENDER / "voyage2/frames/pair", 1),
    "bow17": (RENDER / "voyage17/boom", 1),
    "wake": (cast.OUT / "wake", 1),
    "alone21": (RENDER / "voyage21/graded/alone", 1),
    **{
        k + "21": (RENDER / "voyage21/frames" / k, 1)
        for k in ("release", "burn", "stern", "depart")
    },
    **{k: (OUT / "outbound/reels" / (k + ".mp4"), 0) for k in ("escort", "recoil")},
}
assert set(CLEAN) <= AT.keys()


def source(k):
    if k in NEW:
        return NEW[k][:2]
    if k in CLEAN:
        return CLEAN[k]
    return (old.REELS if k in old.ROLLS else cast.REELS) / (k + ".mp4"), 0


def develop(k, n):
    path, first = source(k)
    if k not in NEW and k not in CLEAN:
        assert path.is_file(), path
        return path
    dst = REELS / (k + ".mp4")
    tmp = dst.with_suffix(".part.mp4")
    vf = ["scale=1920:800:flags=lanczos", "setsar=1"]
    if first:
        images = [path / f"{i:04d}.png" for i in range(first, first + n)]
        stamp = max(p.stat().st_mtime for p in images)
        inputs = [
            "-framerate",
            "24",
            "-start_number",
            str(first),
            "-i",
            path / "%04d.png",
        ]
        if k == "pair":
            vf.append("eq=contrast=1.05:saturation=0.82")
        vf.append("vignette=PI/6")
        if k == "hall":
            vf.append("fade=in:n=10")
    else:
        inputs = ["-i", path]
        stamp = path.stat().st_mtime
    if dst.exists() and dst.stat().st_mtime >= max(
        stamp, Path(__file__).stat().st_mtime
    ):
        edit.check(dst, n)
        return dst
    sp.run(
        [*edit.FF, *inputs, "-frames:v", str(n), "-vf", ",".join(vf), *ENC, tmp],
        check=True,
    )
    edit.check(tmp, n)
    tmp.replace(dst)
    print(k, n, flush=True)
    return dst


def publish(files, total):
    with wave.open(str(OUT / "mix.wav"), "rb") as sound:
        assert sound.getparams()[:4] == (2, 3, 48000, total * 2000)
        pcm = sound.readframes(sound.getnframes())
    raw = sp.check_output(
        [*edit.FF, "-i", RENDER / "voyage27/mix.wav", "-f", "s24le", "-"]
    )
    assert pcm[: 12000 * AT["tie"]] + pcm[12000 * AT["bay17"] :] == raw
    end = AT["valve"]
    opening = CUT[: next(i for i, row in enumerate(CUT) if row[0] == "valve")]
    with wave.open(str(OUT / "opening.wav"), "wb") as file:
        file.setparams((2, 3, 48000, 0, "NONE", ""))
        file.writeframes(pcm[: end * 12000])
    v6.mux(
        SCENE,
        files[: len(opening)],
        OUT / "opening.wav",
        None,
        end,
        work=OUT,
        bitrate="320k",
    )
    v7.review.validate(SCENE, end, [])
    v7.review.proof(
        SCENE,
        opening,
        LABELS,
        OUT / "freight.png",
        4,
        edition="SHIELD DELIVERY",
        offsets={
            "register": 14,
            "flush": 11,
            "torque": 57,
            "shell": 47,
            "extract": 56,
            "clearance": 45,
            "rim": 13,
            "lock": 44,
        },
    )
    v6.mux(
        MASTER,
        files,
        OUT / "mix.wav",
        OUT / "chapters.txt",
        total,
        work=OUT,
        bitrate="320k",
    )
    v7.verify(total, [(SCENE, 0, end)], cut=CUT, markers=MARKS, master=MASTER)
    current = v7.review.proxy(MASTER)
    original = v7.review.proxy(MOVIES / "Orion-voyage-v27.mp4")
    for k, _, _, a, b in EVENTS:
        for i in range(a, b):
            after = next(current)
            if k in NEW:
                continue
            before = next(original)
            if k not in CLEAN:
                assert not ImageChops.difference(before, after).getbbox(), (k, i)
    assert next(current, None) is None and next(original, None) is None
    v7.review.proof(
        MASTER,
        CUT,
        LABELS,
        OUT / "boards.jpg",
        5,
        edition="CUT  28",
        offsets={"gravity23": 65, "pulseD4": 33, "power": 24, "react": 13},
    )
    print("Checked retained picture, excerpt, chapter timing and original PCM ranges.")


def build():
    REELS.mkdir(parents=True, exist_ok=True)
    total = edit.lists(OUT, CUT, MARKS)
    assert total == 9222
    with (OUT / "sources.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["shot", "in", "out", "source", "first"])
        for k, _, _, a, b in EVENTS:
            path, first = source(k)
            rows.writerow([k, a, b, "../" + str(path.relative_to(RENDER)), first])
    if "--clean" in sys.argv:
        for k, _, n in CUT:
            if k not in NEW:
                develop(k, n)
        return
    publish([develop(k, n) for k, _, n in CUT], total)


if __name__ == "__main__":
    build()
