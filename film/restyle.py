"""Turn a render into film footage with a model on fal. Nothing is uploaded or billed without --submit.

python3 film/restyle.py references/Orion-ascent.mp4 --prompt "..."            # Check the request
python3 film/restyle.py references/Orion-ascent.mp4 --prompt "..." --submit   # Paid run
python3 film/restyle.py --resume renders/restyle/<name>.json                  # Fetch a submitted job

--model picks luma (default), h3 (MiniMax H3 Max 3D to Video) or ltx (LTX 2.3 Render to Real).
--model refs needs no video. It makes a new shot from the prompt and --images with H3 Max.
FAL_KEY comes from the environment or the ignored .env file in the repository root.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

import fal_client
import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "renders/restyle"
QUEUE = "https://queue.fal.run/"
MODELS = {
    "luma": "luma/agent/ray/v3.2/video-to-video",
    "h3": "minimax/h3-max/3d-to-video",
    "ltx": "fal-ai/ltx-2.3-quality/render-to-real",
    "refs": "minimax/h3-max/reference-to-video",
}
# USD for 5 seconds, from the model pages on 2026-12-22. H3 varies with its reference tokens.
# LTX is for a 2.4:1 frame, billed per megapixel.
PRICE = {
    "luma": {"540p": 0.72, "720p": 1.08, "1080p": 2.16},
    "h3": {"480P": 1.20, "768P": 1.35, "1080P": 1.75},
    "ltx": {"480p": 0.16, "720p": 0.36},
    "refs": {"480P": 0.25, "768P": 0.40, "1080P": 0.80},
}
STRENGTH = [f"{mode}_{n}" for mode in ("adhere", "flex", "reimagine") for n in (1, 2, 3)]


def options():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("video", nargs="?", type=Path)
    p.add_argument("--model", choices=MODELS, default="luma")
    p.add_argument("--prompt", help="text, or @file to read it from a file")
    p.add_argument("--at", type=float, default=0, help="start of the clip in the source, seconds")
    p.add_argument("--duration", type=int, choices=(5, 10), default=5)
    p.add_argument("--resolution", help="luma 540p, h3 768P and ltx 720p by default")
    p.add_argument("--strength", help="luma: adhere_1 to reimagine_3. ltx: light, strong, strong-v2")
    p.add_argument("--start-image", type=Path, help="first frame for luma and ltx, look reference for h3")
    p.add_argument("--images", type=Path, nargs="+", default=[], help="Image 1, Image 2... for refs")
    p.add_argument("--end-image", type=Path, help="last frame for refs")
    p.add_argument("--submit", action="store_true", help="upload the clip and start the paid job")
    p.add_argument("--resume", type=Path, help="job record of an earlier submission")
    a = p.parse_args()
    if a.resume:
        return a
    if a.model == "refs":
        if a.video or len(a.images) > 4 or not (a.images or a.start_image):
            p.error("refs takes up to four --images, a --start-image or both, and no video")
        if a.end_image and not a.start_image:
            p.error("--end-image needs --start-image")
    elif a.images or a.end_image:
        p.error("--images and --end-image only work with --model refs")
    if not a.prompt or not (a.video or a.model == "refs"):
        p.error("a video and --prompt are required")
    if a.prompt.startswith("@"):
        a.prompt = Path(a.prompt[1:]).read_text().strip()
    if not 1 <= len(a.prompt) <= 6000:
        p.error("the prompt must be 1 to 6000 characters")
    a.resolution = a.resolution or {"luma": "540p", "h3": "768P", "ltx": "720p", "refs": "768P"}[a.model]
    if a.resolution not in PRICE[a.model]:
        p.error(f"{a.model} supports {', '.join(PRICE[a.model])}")
    levels = {"luma": STRENGTH, "h3": [], "ltx": ["light", "strong", "strong-v2"], "refs": []}[a.model]
    if a.strength and a.strength not in levels:
        p.error(f"--strength for {a.model}: {', '.join(levels) or 'not supported'}")
    if a.model == "ltx" and a.duration == 10:
        p.error("ltx takes 5 seconds here")
    if a.at < 0:
        p.error("--at cannot be negative")
    for path in (a.video, a.start_image, a.end_image, *a.images):
        if path and not path.is_file():
            p.error(f"no such file: {path}")
    return a


def key():
    load_dotenv(ROOT / ".env")
    value = os.environ.get("FAL_KEY")
    if not value:
        sys.exit("FAL_KEY is missing. Add it to .env in the repository root.")
    return value


def session(secret):
    return httpx.Client(headers={"Authorization": f"Key {secret}"}, timeout=120)


def trim(source, start, seconds, target):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", str(source), "-t", str(seconds),
         "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "aac", str(target)],
        check=True,
    )
    if not target.is_file() or target.stat().st_size < 2000:
        sys.exit(f"No frames in {source} from {start} s")


def request(a):
    """Everything except the uploaded files."""
    if a.model == "h3":
        return {"prompt": a.prompt, "resolution": a.resolution}
    if a.model == "refs":
        return {
            "prompt": a.prompt,
            "resolution": a.resolution,
            "duration": a.duration,
            "aspect_ratio": "adaptive" if a.start_image else "21:9",
            "generate_audio": False,
            "prompt_expansion_mode": "disabled",
        }
    if a.model == "ltx":
        return {
            "prompt": "3DREAL. " + a.prompt,
            "resolution": a.resolution,
            "intensity": a.strength or "light",
            "num_frames": 121,
            "frames_per_second": 24,
            "generate_audio": False,
        }
    body = {"prompt": a.prompt, "resolution": a.resolution, "duration": f"{a.duration}s"}
    if a.strength:
        body["edit_strength"] = a.strength
    return body


def submit(http, model, arguments):
    # The SDK repeats a failed POST, which could start a second paid job. Send it once.
    try:
        reply = http.post(QUEUE + model, json=arguments)
    except httpx.TransportError as e:
        sys.exit(f"The submission result is unknown ({type(e).__name__}). Check "
                 "https://fal.ai/dashboard before sending it again.")
    if reply.is_error:
        sys.exit(f"fal refused the request, HTTP {reply.status_code}: {reply.text}")
    job = reply.json()
    return {k: job[k] for k in ("request_id", "status_url", "response_url", "cancel_url")}


def collect(http, record):
    job = json.loads(record.read_text())
    for name in ("status_url", "response_url", "cancel_url"):
        url = urlsplit(job[name])
        if (url.scheme, url.netloc) != ("https", "queue.fal.run"):
            sys.exit(f"Unexpected {name} in {record}")
    fields = ("request_id", "response_url", "status_url", "cancel_url")
    handle = fal_client.SyncRequestHandle(**{k: job[k] for k in fields}, client=http)
    last = None
    for status in handle.iter_events(interval=5):
        if type(status) is not last:
            last = type(status)
            print(last.__name__, flush=True)
    if status.error:
        sys.exit(f"Job {job['request_id']} failed: {status.error_type}: {status.error}")
    try:
        result = handle.get()
    except fal_client.FalClientHTTPError as e:
        sys.exit(f"Job {job['request_id']} failed: {e}")
    movie = record.with_suffix(".mp4")
    part = movie.with_suffix(".part")
    # A separate client keeps the key away from the file host.
    with httpx.stream("GET", result["video"]["url"], follow_redirects=True, timeout=120) as r:
        r.raise_for_status()
        with part.open("wb") as f:
            for block in r.iter_bytes():
                f.write(block)
    part.replace(movie)
    print(movie)


def main():
    a = options()
    if a.resume:
        with session(key()) as http:
            collect(http, a.resume)
        return
    model, arguments = MODELS[a.model], request(a)
    print(json.dumps(arguments, ensure_ascii=False, indent=2))
    source = f"{a.video} from {a.at:g} s" if a.video else ", ".join(str(p) for p in (a.start_image, a.end_image, *a.images) if p)
    cost = PRICE[a.model][a.resolution] * a.duration / 5
    print(f"{model}\n{source}, about ${cost:.2f}")
    if not a.submit:
        print("Not sent. Add --submit to upload the clip and start the paid job.")
        return

    secret = key()
    client = fal_client.SyncClient(key=secret)
    if a.images:
        arguments["reference_image_urls"] = [client.upload_file(p) for p in a.images]
    if a.end_image:
        arguments["end_image_url"] = client.upload_file(a.end_image)
    if a.video:
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp) / "clip.mp4"
            trim(a.video, a.at, a.duration, clip)
            arguments["video_url"] = client.upload_file(clip)
    if a.start_image:
        image = client.upload_file(a.start_image)
        if a.model == "h3":
            arguments["reference_image_urls"] = [image]
        else:
            arguments["image_url" if a.model in ("ltx", "refs") else "start_image_url"] = image
    with session(secret) as http:
        job = submit(http, model, arguments)
        OUT.mkdir(parents=True, exist_ok=True)
        record = OUT / f"{(a.video or a.start_image or a.images[0]).stem}-{a.model}-{time.strftime('%m%d-%H%M%S')}.json"
        record.write_text(json.dumps({**job, "model": model, "input": arguments},
                                     ensure_ascii=False, indent=2) + "\n")
        print(f"Request {job['request_id']}, saved in {record}")
        collect(http, record)


if __name__ == "__main__":
    main()
