"""Synchronised 11-second telescope comparison. Both rows start 6.5 s into the edit."""

from pathlib import Path
from subprocess import run
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parents[2] / "renders/lunar/zenith"
labels = Image.new("RGBA", (1280, 1440))
draw = ImageDraw.Draw(labels)
face = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
for y, name in [(0, "BLENDER   /   CYCLES"), (720, "KLING   4.5")]:
    draw.line((42, y + 46, 75, y + 46), fill="#C49162", width=3)
    draw.text((88, y + 46), name, fill="#A6AAB0", font=face, anchor="lm")
draw.line((0, 720, 1280, 720), fill="#292C30")
labels.save(out / "labels.png")
run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        "finder-daylight.mp4",
        "-i",
        "finder-kling.mp4",
        "-i",
        "labels.png",
        "-filter_complex",
        "[0:v]scale=1280:720[a];[1:v]scale=1280:720[b];[a][b]vstack=2[rows];[rows][2:v]overlay=0:0",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "comparison.mp4",
    ],
    check=True,
    cwd=out,
)
