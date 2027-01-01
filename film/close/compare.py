"""Frame-matched comparisons at the original 1440 × 600 per angle."""

from PIL import Image, ImageDraw
from cut9 import OUT, v8, edit
import subprocess as sp


def compare(name, title, folder, takes):
    target = OUT / f"Orion-{name}-compare.mp4"
    labels = Image.new("RGB", (1440, 1320), "#090e13")
    draw = ImageDraw.Draw(labels)
    for y, version in [(0, 8), (660, 9)]:
        draw.text(
            (34, y + 30),
            f"ORION    /    CUT   {version:02d}",
            anchor="lm",
            font=edit.face(22, True),
            fill="#f0c692",
        )
        draw.text(
            (1406, y + 30), f"{title}    /    24 FPS", anchor="rm", font=edit.face(18), fill="#c9d4db"
        )
    labels.save(OUT / f"{name}-labels.png")
    inputs = []
    for number, base in [(8, v8.OUT), (9, OUT)]:
        order = OUT / f"{name}-{number}.ffconcat"
        lines = ["ffconcat version 1.0"]
        for slug, n in takes:
            file = base / folder / f"{slug}.mp4"
            edit.check(file, n)
            lines.append(f"file '{file}'")
        order.write_text("\n".join(lines) + "\n")
        inputs.extend(["-f", "concat", "-safe", "0", "-i", order])
    count = sum(n for _, n in takes)
    sp.run(
        [
            *edit.FF,
            "-loop",
            "1",
            "-framerate",
            "24",
            "-i",
            OUT / f"{name}-labels.png",
            *inputs,
            "-filter_complex",
            "[0:v][1:v]overlay=y=60:shortest=1[old];[old][2:v]overlay=y=720:shortest=1[v]",
            "-map",
            "[v]",
            "-frames:v",
            str(count),
            *edit.ENC,
            target,
        ],
        check=True,
    )
    assert len(list(v8.review.proxy(target))) == count
    print(target, count)


if __name__ == "__main__":
    compare("faces", "PORTRAITS", "reels", [*v8.FACES, ("awake", 47)])
    compare("lunar", "LUNAR FLYBY", "", v8.MOON[:2])
