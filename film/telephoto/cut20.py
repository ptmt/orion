"""Change the prime in Cut 19 and preserve a matching Cut 18 tracking alternate."""

from array import array
from pathlib import Path
import subprocess as sp
import sys
import wave
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/inspection"))
import cut19 as prev
from cut19 import MOVIES, N, edit, v6, v7, at, fade
from cut17 import SOUND

OUT = ROOT / "renders/voyage20"
PRIME = OUT / "reels/prime20.mp4"
MASTER = MOVIES / "Orion-voyage-v20.mp4"
CUT = [("prime20" if k == "prime18" else k, a, b) for k, a, b in prev.CUT]


def compare(original, take):
    # Keep every column. Both views lose the same empty sky above and below.
    inputs = []
    for label, stop, speed in [("400", 4, "500"), ("1,200", 8, "1,000")]:
        strip = Image.new("RGB", (1440, 52), "#0c141d")
        pen = ImageDraw.Draw(strip)
        pen.text((32, 25), label + " mm", font=edit.face(24, True), fill="#ffbe74", anchor="lm")
        pen.text(
            (1408, 25),
            f"f/{stop}    1/{speed} s    36 mm sensor",
            font=edit.face(18, True),
            fill="#b3c5cd",
            anchor="rm",
        )
        path = OUT / f"label-{stop}.png"
        strip.save(path)
        inputs.extend(["-loop", "1", "-framerate", "24", "-i", path])
    dest = MOVIES / "Orion-lenses-v20.mp4"
    graph = (
        "[0:v]crop=1440:352:0:104[top];[1:v]crop=1440:352:0:104[bottom];"
        "[2:v]format=yuv420p[a];[3:v]format=yuv420p[b];"
        "[a][top][b][bottom]vstack=inputs=4:shortest=1,setsar=1[v]"
    )
    sp.run(
        [
            *edit.FF,
            "-i",
            original,
            "-i",
            take,
            *inputs,
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "1:a",
            "-c:a",
            "copy",
            "-c:v",
            "libx264",
            "-crf",
            "12",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            dest,
        ],
        check=True,
    )
    print(dest, flush=True)


def build():
    edit.check(PRIME, 168)
    files = prev.sources()
    idx = [p.stem for p in files].index("prime18")
    original, files[idx] = files[idx], PRIME
    names = [p.stem for p in files]
    total = edit.lists(OUT, CUT, prev.MARKS)
    assert total == 7094 and at(CUT, "prime20") == 854 and at(CUT, "limb17") == 1022
    with wave.open(str(SOUND), "rb") as mix:
        assert mix.getparams()[:3] == (2, 2, 48000) and mix.getnframes() == total * 2000
        pcm = array("h", mix.readframes(mix.getnframes()))
    clips = []

    def excerpt(label, first, last, tracking=False):
        a, b = at(CUT, first), at(CUT, last)
        reels = files[names.index(first) : names.index(last)]
        if tracking:
            assert [p.stem for p in reels[-3:]] == ["limb17", "hull17", "course17"]
            reels[-3:] = [original.with_name("port18.mp4")]
        audio = pcm[a * N : b * N]
        fade(audio, [0, len(audio)])
        movie = MOVIES / f"Orion-{label}-v20.mp4"
        v7.publish(movie, reels, audio, 0, b - a, work=OUT)
        if not tracking:
            clips.append((movie, a, b - a))
        print(movie, b - a, "frames", flush=True)
        return movie

    prime = excerpt("prime", "prime20", "limb17")
    compare(original, prime)
    excerpt("surface", "outpost18", "limb17")
    excerpt("lunar", "outpost18", "watch")
    excerpt("tracking", "outpost18", "watch", tracking=True)
    v6.mux(MASTER, files, SOUND, OUT / "chapters.txt", total, work=OUT)
    v7.verify(total, clips, cut=CUT, markers=prev.MARKS, master=MASTER)


if __name__ == "__main__":
    build()
