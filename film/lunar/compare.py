"""Lay out four matched crops using FFmpeg and a typeset legend."""

from pathlib import Path
from subprocess import run
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[2]
out = root / "renders/lunar"
fonts = Path("/System/Library/Fonts/Supplemental")
normal = ImageFont.truetype(str(fonts / "Arial.ttf"), 25)
bold = ImageFont.truetype(str(fonts / "Arial Bold.ttf"), 34)
legend = Image.new("RGB", (554, 960), "#080e16")
draw = ImageDraw.Draw(legend)
for i, (title, desc) in enumerate(
    [
        ("1/500 с", "Почти точка   ·   0,009°"),
        ("1/48 с", "Кинокамера, 24 кадра/с   ·   0,098°"),
        ("1/2 с", "Длинная выдержка   ·   2,35°"),
        ("1/48 с   +   струя", "Художественная версия"),
    ]
):
    y = i * 240
    draw.text((40, y + 70), title, fill="#f3f5f8", font=bold)
    draw.text((40, y + 126), desc, fill="#99c9e6", font=normal)
    if i:
        draw.line((40, y, 512, y), fill="#35414b")
legend.save(out / "legend.png")
inputs = []
for k in (500, 48, 2):
    inputs.extend(["-i", str(out / f"shutter-{k}.png")])
inputs += [
    "-ss",
    "5",
    "-i",
    str(root / "references/Orion-lunar-plume.mp4"),
    "-i",
    str(out / "legend.png"),
]
filters = "".join(
    f"[{i}:v]crop=300:80:824:176,scale=900:240:flags=lanczos,format=rgb24[v{i}];"
    for i in range(4)
)
filters += "[v0][v1][v2][v3]vstack=inputs=4[stack];[4:v][stack]hstack=inputs=2"
run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *inputs,
        "-filter_complex",
        filters,
        "-frames:v",
        "1",
        str(out / "comparison.png"),
    ],
    check=True,
)
