"""Frame-matched, five-second latch comparison with one shared soundtrack."""

import subprocess as sp
from PIL import Image, ImageDraw
from assemble import OUT, DOCK, v6, edit, review


def compare():
    length = v6.SECURE - v6.RECALL
    skip = next(b - a for name, a, b in v6.NEW if name == "recall")
    n = length - skip
    # Leave the common wide shot out. Start at the first replacement frame.
    target = OUT / "Orion-capture-compare.mp4"
    layout = Image.new("RGB", (1440, 1320), "#090f16")
    draw = ImageDraw.Draw(layout)
    for y, title, caption in [
        (0, "06   /   BOW CAMERAS", "Two feeds"),
        (660, "07   /   CYCLES", "Approach   ·   Port   ·   Starboard"),
    ]:
        draw.text((28, y + 30), title, font=edit.face(22, True), anchor="lm", fill="#eab376")
        draw.text((1412, y + 30), caption, font=edit.face(22), anchor="rm", fill="#e6edf4")
    layout.save(OUT / "labels.png")
    sp.run(
        [
            *edit.FF,
            "-i",
            OUT / "labels.png",
            "-ss",
            str(skip / 24),
            "-i",
            v6.DOCK,
            "-ss",
            str(skip / 24),
            "-i",
            DOCK,
            "-filter_complex",
            "[0:v]loop=loop=-1:size=1:start=0,setpts=N/(24*TB),fps=24[bg];"
            "[bg][1:v]overlay=0:60:shortest=1[old];[old][2:v]overlay=0:720:shortest=1[v]",
            "-map",
            "[v]",
            "-map",
            "2:a",
            "-frames:v",
            str(n),
            "-t",
            str(n / 24),
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            target,
        ],
        check=True,
    )
    assert len(list(review.proxy(target))) == n
    print(target)


if __name__ == "__main__":
    compare()
