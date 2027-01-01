"""Time the dialogue against the anime boards without a remote generation."""
import re
import subprocess as sp
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "voyage"))
from edit import face

DIR = HERE.parents[1] / "renders/lunar-watch"
PANELS = ("approach", "seats", "ilya", "yan", "friends", "yan", "approach",
          "yan", "portrait", "monitor", "yan", "ilya", "friends", "night")
SHOT = re.compile(r'^(\d+\.\d+)-(\d+\.\d+) \| (\d+)\. (.*)$', re.M)
shots = SHOT.findall((HERE / "scene.txt").read_text())
assert len(PANELS) == len(shots)
# Keep captions below the frame, including on the very dark lunar shots.
for start, stop, number, desc in shots:
    quote = re.search(r'(YAN|ILYA),[^:]+: "([^"]+)"', desc)
    bar = Image.new("RGB", (976, 84), "#0b111c")
    draw = ImageDraw.Draw(bar)
    draw.text((22, 42), number + " / 14", font=face(16, True), fill="#8397ae", anchor="lm")
    if quote:
        who, words = quote.groups()
        draw.text((137, 42), who, font=face(18, True),
                  fill="#ffbe83" if who == "YAN" else "#97d4ed", anchor="lm")
        draw.text((232, 42), words, font=face(29), fill="#fff3df", anchor="lm")
    bar.save(DIR / f"bar-{number}.png")

def timeline(name, files):
    lines = ["ffconcat version 1.0"]
    for file, (start, stop, *_) in zip(files, shots, strict=True):
        lines.extend([f"file {file}", "option framerate 24", f"duration {float(stop)-float(start)}"])
    lines.extend([f"file {files[-1]}", "option framerate 24"])
    path = DIR / f"{name}.ffconcat"
    path.write_text("\n".join(lines)+"\n")
    return ["-f", "concat", "-safe", "0", "-i", path]

sp.run(["ffmpeg", "-v", "error", "-y",
        *timeline("stills", [s + ".png" for s in PANELS]),
        *timeline("lines", ["bar-" + s[2] + ".png" for s in shots]),
        "-filter_complex", "[0:v]fps=24,scale=976:-2:flags=lanczos,crop=976:600,setsar=1[art];"
        "[1:v]fps=24,setsar=1[bar];[art][bar]vstack=shortest=1",
        "-frames:v", "1080", "-pix_fmt", "yuv420p", "-c:v", "libx264",
        "-crf", "15", "-movflags", "+faststart", DIR / "dialogue-board.mp4"], check=True)
