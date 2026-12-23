"""Synchronise the first five seconds. Keep both camera apertures intact."""

import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse
import os

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--photo", action="store_true", help="compare H3 Max before and after img2img")
photo = parser.parse_args().photo
os.chdir(Path(__file__).resolve().parents[3] / "renders/restyle/rigger")
if photo:
    clips = (
        ("minimax", "Blender  →  MiniMax H3 Max"),
        ("minimax-photo", "Blender  →  img2img  →  MiniMax H3 Max"),
    )
    target = "Orion-rigger-img2img-comparison.mp4"
else:
    clips = (("kling", "Kling 2.5 Turbo Pro"), ("minimax", "MiniMax H3 Max"))
    target = "Orion-rigger-comparison.mp4"


def font(name, size):
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/" + name + ".ttf", size)


inputs = []
filters = []
for i, (clip, name) in enumerate(clips):
    file = clip + ".mp4"
    attrs = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,duration,avg_frame_rate",
                "-of",
                "json",
                file,
            ]
        )
    )["streams"][0]
    width, height = attrs["width"], attrs["height"]
    heading = Image.new("RGB", (1440, 58), "#12171D")
    draw = ImageDraw.Draw(heading)
    draw.text((22, 29), name, fill="#F4F4F2", font=font("Arial Bold", 27), anchor="lm")
    draw.text(
        (1418, 29),
        f"ORION   /   RIGGER      •      {width} × {height}",
        fill="#BFC8D3",
        font=font("Arial", 21),
        anchor="rm",
    )
    title = clip + ("-ab-title.png" if photo else "-title.png")
    heading.save(title)
    inputs.extend(["-i", file, "-loop", "1", "-framerate", "24", "-i", title])
    filters.append(
        f"[{2*i}:v]setpts=PTS-STARTPTS,fps=24,scale=1440:600:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=1440:600:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v{i}]"
    )
    filters.append(f"[{2*i+1}:v]format=yuv420p,setsar=1[h{i}]")
filters.append("[h0][v0][h1][v1]vstack=inputs=4:shortest=1[out]")
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[out]",
        "-frames:v",
        "120",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        target,
    ],
    check=True,
)
