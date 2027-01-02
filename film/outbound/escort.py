"""Render a five-second shutter test, preserving the original outbound reels."""

import argparse
import subprocess as sp
import base64
import time
from PIL import Image, ImageDraw, ImageFont
from render import ROOT, HERE, PLAN, FPS, assets, studio, probe

OUT = ROOT / "renders/escort-shutter/near10"
FRAMES = FPS * dict((row[0], row[1]) for row in PLAN)["escort"]
CONTROL = OUT.parent / "sharp"
PLATES = [CONTROL, OUT / "sharp", OUT / "90", OUT / "180"]
ORIGINAL = ROOT / "renders/voyage28/outbound/reels/escort.mp4"
REFS = ROOT / "references"


def render():
    resources = assets(
        True, True, (HERE / "exposure.js").read_text() + (HERE / "escort.js").read_text()
    )
    for folder in PLATES:
        folder.mkdir(parents=True, exist_ok=True)
    with studio(resources, 3840) as (page, errors):
        start = time.monotonic()
        for i in range(FRAMES):
            pictures = page.evaluate("args => film.bracket(args)", [i, FRAMES])
            if errors:
                raise RuntimeError(errors)
            for folder, picture in zip(PLATES, pictures, strict=True):
                (folder / f"{i:04d}.png").write_bytes(base64.b64decode(picture))
            if i % 10 == 0 or i == FRAMES - 1:
                print(i + 1, "frames", round(time.monotonic() - start, 1), "seconds", flush=True)


FF = ["ffmpeg", "-v", "error", "-y"]
ENC = ["-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]


def comparison():
    # Keep both the original edit and the header-free Cut 28 reel intact.
    assert probe(ORIGINAL) == f"1440,600,{FPS}/1,{FRAMES}"
    before = OUT.parent / "before"
    before.mkdir(exist_ok=True, parents=True)
    sp.run(
        [
            *FF,
            "-i",
            ORIGINAL,
            "-vf",
            "scale=1920:800:flags=lanczos",
            "-start_number",
            "0",
            before / "%04d.png",
        ],
        check=True,
    )
    phases = [
        (
            "Before and after",
            before,
            PLATES[3],
            "Original",
            "1,440 × 600   /   Instantaneous",
            "New render",
            "3,840 × 1,600   /   180° shutter",
        ),
        (
            "Depth precision",
            CONTROL,
            PLATES[1],
            "Original depth range",
            "Near plane   0.015 m",
            "Adjusted depth range",
            "Near plane   10 m",
        ),
        (
            "Shutter angle",
            PLATES[2],
            PLATES[3],
            "90° shutter",
            "1/96 s   /   4 samples",
            "180° shutter",
            "1/48 s   /   8 samples",
        ),
    ]
    mono = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 21)
    bold = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 33, index=1)
    video = REFS / "Orion-escort-compare.mp4"
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS)]
    with sp.Popen([*FF, *raw, "-i", "-", *ENC, video], stdin=sp.PIPE) as encoder:
        for index, (title, left, right, a, b, c, d) in enumerate(phases, 1):
            frame = Image.new("RGB", (1920, 1080), "#0e151d")
            draw = ImageDraw.Draw(frame)
            draw.text(
                (34, 32),
                f"ORION   /   ESCORT     {index:02}   {title.upper()}",
                font=mono,
                fill="#edb475",
                anchor="lm",
            )
            draw.text(
                (1886, 32), "24 FPS    /    REAL TIME", font=mono, fill="#99adbf", anchor="rm"
            )
            for x, label, detail in [(0, a, b), (960, c, d)]:
                draw.text((x + 34, 85), label, font=bold, fill="#f3f5f7", anchor="lm")
                draw.text((x + 926, 85), detail, font=mono, fill="#b9c9d6", anchor="rm")
            draw.text((34, 558), "HABITAT   /   2× DETAIL", font=mono, fill="#edb475", anchor="lm")
            if index == 2:
                draw.text(
                    (1886, 558),
                    "BOTH   /   3,840 × 1,600   /   INSTANTANEOUS",
                    font=mono,
                    fill="#b9c9d6",
                    anchor="rm",
                )
            for i in range(FRAMES):
                for x, folder in [(0, left), (960, right)]:
                    with Image.open(folder / f"{i:04d}.png") as picture:
                        assert picture.size == (1920, 800)
                        frame.paste(picture.resize((960, 400), Image.Resampling.LANCZOS), (x, 124))
                        crop = picture.crop((650, 264, 1130, 504))
                        frame.paste(crop.resize((960, 480), Image.Resampling.BICUBIC), (x, 600))
                draw.line((959, 124, 959, 1080), fill="#43505d", width=2)
                if i == 60:
                    frame.save(OUT.parent / f"comparison-{index}.png")
                encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Comparison encode failed")
    assert probe(video) == f"1920,1080,{FPS}/1,{FRAMES*len(phases)}"
    for folder in PLATES[1:]:
        clip = REFS / f"Orion-escort-{folder.name}.mp4"
        sp.run(
            [
                *FF,
                "-framerate",
                str(FPS),
                "-i",
                folder / "%04d.png",
                "-frames:v",
                str(FRAMES),
                *ENC,
                clip,
            ],
            check=True,
        )
        assert probe(clip) == f"1920,800,{FPS}/1,{FRAMES}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--encode-only", action="store_true")
    if not parser.parse_args().encode_only:
        render()
    comparison()
