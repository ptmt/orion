"""Three standalone vertical transmissions. Reuse the film mix, including the crew off mic."""

from pathlib import Path
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont
from timeline import OUT, AT, MOVIE, LINES
from picture import FF, ENC, negative

# Each edit pairs the front camera with what Kai is showing his audience.
MOMENTS = {
    "001": (
        "ORBIT",
        "Where’s the front door?",
        [("hello", 120), ("tube", 72), ("passage", 72), ("hatch", 72)],
    ),
    "002": ("DAY 01", "Our whole school is up!", [("school", 96), ("link", 108), ("desks22", 60)]),
    "072": ("DAY 72", "A selfie with the Sun?", [("sister", 114), ("sun", 108), ("open", 192)]),
}

FONT = Path("/System/Library/Fonts")
BODY = ImageFont.truetype(str(FONT / "Supplemental/DIN Alternate Bold.ttf"), 46)
TAG = ImageFont.truetype(str(FONT / "Menlo.ttc"), 25)
SIZE = (720, 1280)


def caption(draw, message, y, font, color):
    lines = []
    for word in message.split():
        if not lines or font.getlength(lines[-1] + " " + word) > 586:
            lines.append(word)
        else:
            lines[-1] += " " + word
    step = font.size + 10
    for i, line in enumerate(lines):
        yy = y + (i - len(lines) + 1) * step
        w = font.getlength(line) / 2
        draw.rounded_rectangle(
            (346 - w, yy - step / 2, 374 + w, yy + step / 2), 7, fill=(4, 13, 22, 209)
        )
        draw.text((360, yy), line, font=font, fill=color, anchor="mm")


def plates(k, n):
    if k in {"hello", "school", "sister"}:
        frame = Image.open(OUT / (k + ".png")).convert("RGB")
        yield from [frame] * n
        return
    if k == "hatch":
        # The whole inscription must fit, including both ends of the coaming.
        frame = Image.new("RGB", SIZE, "#06111c")
        for y, src in [(0, "tube"), (426, "hatch"), (852, "seal")]:
            im = Image.open(OUT / (src + ".png"))
            frame.paste(im.crop((289, 0, 1631, 800)).resize((720, 428)), (0, y))
        yield from [frame] * n
        return
    path = OUT / "reels" / (k + ".mp4")
    if not path.exists():
        path = negative(k)
    with sp.Popen(
        [
            *FF,
            "-i",
            path,
            "-vf",
            "crop=450:800:734:0,scale=720:1280:flags=lanczos",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    ) as p:
        for i in range(n):
            yield Image.frombytes("RGB", SIZE, p.stdout.read(720 * 1280 * 3))
        assert p.wait() == 0


def render(number, day, question, shots):
    count = sum(n for _, n in shots)
    label = f"KAI BROOKS    /    {number}    /    {day}"
    path = MOVIE.with_name(f"Orion-Kai-{number}-v29.mp4")
    temp = OUT / (number + ".rgb.mp4")
    with sp.Popen(
        [
            *FF,
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "720x1280",
            "-framerate",
            "24",
            "-i",
            "-",
            *ENC,
            temp,
        ],
        stdin=sp.PIPE,
    ) as dst:
        for k, n in shots:
            for i, base in enumerate(plates(k, n)):
                frame = base.copy()
                d = ImageDraw.Draw(frame, "RGBA")
                if k != "open":
                    caption(d, label, 100, TAG, "#94f4e3")
                if k == shots[0][0]:
                    caption(d, question, 211, BODY, "#ffc273")
                for key, offset, who, lo, hi, text in LINES:
                    if key not in [s for s, _ in shots]:
                        continue
                    delta = AT[k] + i - AT[key] - offset
                    if 0 <= delta < round((hi - lo) * 24):
                        caption(d, text.replace("|", " "), 1040, BODY, "white")
                dst.stdin.write(frame.tobytes())
        dst.stdin.close()
        assert dst.wait() == 0
    inputs = []
    sections = []
    for i, (k, n) in enumerate(shots):
        inputs.extend(["-ss", str(AT[k] / 24), "-t", str(n / 24), "-i", OUT / "mix.wav"])
        sections.append(f"[{i+1}:a]afade=t=in:d=0.01,afade=t=out:st={n/24-.025}:d=0.025[a{i}]")
    parts = "".join(f"[a{i}]" for i in range(len(shots)))
    sections.append(parts + f"concat=n={len(shots)}:v=0:a=1[a]")
    sp.run(
        [
            *FF,
            "-i",
            temp,
            *inputs,
            "-filter_complex",
            ";".join(sections),
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            path,
        ],
        check=True,
    )
    sp.run([*FF, "-i", path, "-f", "null", "-"], check=True)
    print(number, count, flush=True)


if __name__ == "__main__":
    for number, args in MOMENTS.items():
        render(number, *args)
