"""Start both edits on the same action and let their next cuts fall naturally."""

import subprocess as sp
from PIL import Image, ImageDraw
from cut10 import CACHE, CUT, MASTER, OUT, at, edit, v8, v9

MOVIE = OUT / "Orion-camera-compare.mp4"
SCENES = [
    ("fleet", "limb", "EARTH ORBIT", 132),
    ("seats", "watch", "LUNAR WATCH", 132),
    ("drift", "inbound", "SCOUT CAPTURE", 252),
]


def section(
    old,
    new,
    title,
    n,
    *,
    previous=v9.MASTER,
    current=MASTER,
    cuts=(v9.CUT, CUT),
    cache=CACHE,
    version=10,
):
    slate = Image.new("RGB", (1440, 1320), "#090e13")
    draw = ImageDraw.Draw(slate)
    args = []
    for i, (movie, cut, name) in enumerate([(previous, cuts[0], old), (current, cuts[1], new)]):
        y = 30 + 660 * i
        draw.text(
            (34, y),
            f"ORION    /    CUT   {version-1+i:02d}",
            font=edit.face(22, True),
            anchor="lm",
            fill="#f0c692",
        )
        draw.text((1406, y), f"{title}    /    24 FPS", font=edit.face(18), anchor="rm", fill="#c9d4db")
        args.extend(["-reinit_filter", "0", "-ss", str(at(cut, name) / 24), "-i", movie])
    path = cache / f"compare-{new}.png"
    slate.save(path)
    temp = path.with_suffix(".mp4")
    sp.run(
        [
            *edit.FF,
            "-loop",
            "1",
            "-framerate",
            "24",
            "-i",
            path,
            *args,
            "-filter_complex",
            "[1:v]setpts=N/(24*TB)[a];[2:v]setpts=N/(24*TB)[b];"
            "[0:v][a]overlay=y=60[old];[old][b]overlay=y=720,setpts=N/(24*TB)[pair]",
            "-map",
            "[pair]",
            "-map_chapters",
            "-1",
            "-frames:v",
            str(n),
            *edit.ENC,
            temp,
        ],
        check=True,
    )
    assert len(list(v8.review.proxy(temp))) == n
    return temp


def compare(scenes, target, *, cache=CACHE, **options):
    order = cache / "comparison.ffconcat"
    order.write_text(
        "ffconcat version 1.0\n"
        + "".join(f"file '{section(*row,cache=cache,**options).name}'\n" for row in scenes)
    )
    sp.run(
        [*edit.FF, "-f", "concat", "-i", order, "-c:v", "copy", "-movflags", "+faststart", target],
        check=True,
    )
    assert len(list(v8.review.proxy(target))) == sum(n for *_, n in scenes)
    print(target)


if __name__ == "__main__":
    compare(SCENES, MOVIE)
