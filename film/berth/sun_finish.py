"""Encode Cycles frames, optionally submit one video and render the comparison."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import restyle
from cut import ffmpeg

OUT = restyle.ROOT / "renders/sun"
CLIP = OUT / "Orion-sun.mp4"
STILL = OUT / "frames/0001.png"
RECORD = OUT / "Orion-sun-h3.json"
MODEL = restyle.MODELS["h3"]


def check(path):
    stream = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_streams",
                "-of",
                "json",
                path,
            ]
        )
    )["streams"][0]
    print(path.name, stream["width"], stream["height"], stream["nb_frames"], stream["r_frame_rate"])
    if stream["r_frame_rate"] != "24/1" or int(stream["nb_frames"]) < 144:
        raise ValueError(f"{path} requires at least 144 frames at 24 fps")
    return int(stream["nb_frames"])


def encode():
    for frame in range(1, 145):
        if not (OUT / f"frames/{frame:04d}.png").exists():
            sys.exit(f"Missing Cycles frame {frame}")
    ffmpeg(
        "-framerate",
        "24",
        "-start_number",
        "1",
        "-i",
        OUT / "frames/%04d.png",
        "-frames:v",
        "144",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-crf",
        "12",
        "-movflags",
        "+faststart",
        CLIP,
    )
    check(CLIP)


def submit():
    check(CLIP)
    marker = RECORD.with_suffix(".attempt")
    if marker.exists() or RECORD.exists() or RECORD.with_suffix(".mp4").exists():
        sys.exit("Already attempted. Use film/restyle.py --resume with the recorded job.")
    prompt = (HERE / "sun-motion.txt").read_text().strip()
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (CLIP, STILL)}
    secret = restyle.key()
    client = restyle.fal_client.SyncClient(key=secret)
    body = {
        "video_url": client.upload_file(CLIP),
        "reference_image_urls": [client.upload_file(STILL)],
        "resolution": "1080P",
        "prompt": prompt,
    }
    with restyle.session(secret) as http:
        with marker.open("x") as f:
            json.dump(hashes, f)
        job = restyle.submit(http, MODEL, body)
        RECORD.write_text(json.dumps({**job, "input": body, "model": MODEL, "sha256": hashes}, indent=2))
        print("Saved", RECORD, flush=True)
        restyle.collect(http, RECORD)


def compare(include_kling=False, pair=False):
    from PIL import Image, ImageDraw, ImageFont

    filters, inputs = [], []
    clips = [(CLIP, "Blender   /   Cycles"), (RECORD.with_suffix(".mp4"), "MiniMax H3 Max   /   3D to Video")]
    target = OUT / "Orion-sun-compare.mp4"
    if pair:
        clips[1:] = [
            (OUT / "Orion-sun-kling45.mp4", "Kling 4.5   /   First frame"),
            (OUT / "Orion-sun-kling45-pair.mp4", "Kling 4.5   /   First and last frames"),
        ]
        target = OUT / "Orion-sun-compare-pair.mp4"
    elif include_kling:
        clips.append((OUT / "Orion-sun-kling45.mp4", "ImageGen   /   Kling 4.5 Preview   /   Image to Video"))
        target = OUT / "Orion-sun-compare-kling45.mp4"
    # Some Kling takes include a sample at exactly 6 s. Hold the shorter clips for that frame.
    counts = [check(src) for src, _ in clips]
    frames = min(145, max(counts)) if pair else 144
    for i, (src, title) in enumerate(clips):
        label = OUT / f"{target.stem}-title-{i}.png"
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24)
        bar = Image.new("RGB", (1296, 48), "#12171d")
        draw = ImageDraw.Draw(bar)
        draw.text((22, 24), title, font=font, anchor="lm", fill="#f7f6f2")
        draw.text((1274, 24), "ORION    /    06", font=font, anchor="rm", fill="#b6c4ce")
        bar.save(label)
        inputs += ["-i", src, "-loop", "1", "-framerate", "24", "-i", label]
        filters += [
            f"[{2*i}:v]scale=1296:540:force_original_aspect_ratio=decrease:force_divisible_by=2:out_color_matrix=bt709,"
            f"pad=1296:540:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            f"tpad=stop_mode=clone:stop={max(0, frames - counts[i])}[v{i}]",
            f"[{2*i+1}:v]setsar=1,format=yuv420p[h{i}]",
        ]
    stack = "".join(f"[h{i}][v{i}]" for i in range(len(clips)))
    filters.append(f"{stack}vstack=inputs={len(clips)*2}:shortest=1[out]")
    ffmpeg(
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[out]",
        "-frames:v",
        str(frames),
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-colorspace",
        "bt709",
        "-movflags",
        "+faststart",
        target,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--submit", action="store_true", help="upload the Blender video and still for one paid request"
    )
    action.add_argument("--compare", action="store_true", help="stack the two local clips")
    action.add_argument("--compare-kling", action="store_true", help="stack Cycles, MiniMax and Kling 4.5")
    action.add_argument("--compare-pair", action="store_true", help="stack Cycles and both Kling 4.5 takes")
    args = parser.parse_args()
    if args.submit:
        submit()
    elif args.compare or args.compare_kling or args.compare_pair:
        compare(include_kling=args.compare_kling, pair=args.compare_pair)
    else:
        encode()
