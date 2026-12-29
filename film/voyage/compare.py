"""Show matching frames from the fourth and fifth cuts, side by side."""

import subprocess as sp
from PIL import Image, ImageDraw
from edit import OUT, REELS, FF, ENC, FPS, face

TAKES = [
    ("optics", 10, 65, "Mara   /   Workshop"),
    ("react", 0, 53, "Li Yan   /   Alarm"),
    ("brace", 2, 45, "Deck 05   /   Losing balance"),
    ("dizzy", 0, 54, "Ilya   /   Galley"),
    ("stumble", 2, 50, "Mara   /   Before the fall"),
    ("call", 24, 58, "Li Yan   /   Calling for help"),
    ("wake", 0, 126, "Mara   /   Waking up"),
]


def make():
    old = OUT.parent / "voyage4/reels"
    target = OUT / "Orion-portraits.mp4"
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb24"]
    with sp.Popen(
        [*FF, *raw, "-s", "1736x708", "-r", str(FPS), "-i", "-", *ENC, target], stdin=sp.PIPE
    ) as writer:
        for name, a, b, label in TAKES:
            canvas = Image.new("RGB", (1736, 708), "#11161d")
            draw = ImageDraw.Draw(canvas)
            draw.text(
                (40, 34), "04    /    PREVIOUS CUT", font=face(20, True), fill="#afbeca", anchor="lm"
            )
            draw.text((888, 34), "05    /    NEW CUT", font=face(20, True), fill="#f3bd82", anchor="lm")
            draw.text((1696, 34), label, font=face(23), fill="#eef1f4", anchor="rm")
            command = [*FF]
            for root in (old, REELS):
                command.extend(["-ss", str(a / FPS), "-i", root / (name + ".mp4")])
            # Match both hands below the legacy sign in the fourth cut.
            view = "crop=662:480:450:120,scale=828:600" if name == "call" else "crop=828:600"
            command.extend(
                [
                    "-filter_complex",
                    f"[0:v]{view}[left];[1:v]{view}[right];[left][right]hstack",
                    "-frames:v",
                    str(b - a),
                    *raw,
                    "-",
                ]
            )
            with sp.Popen(command, stdout=sp.PIPE) as reader:
                for i in range(a, b):
                    strip = Image.frombytes("RGB", (1656, 600), reader.stdout.read(1656 * 600 * 3))
                    canvas.paste(strip.crop((0, 0, 828, 600)), (32, 70))
                    canvas.paste(strip.crop((828, 0, 1656, 600)), (876, 70))
                    writer.stdin.write(canvas.tobytes())
                if reader.wait():
                    raise RuntimeError(name)
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError("Comparison encode failed")


if __name__ == "__main__":
    make()
