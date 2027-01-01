"""One 45 s draft. Default is local preview. --resume never submits a job."""
import argparse
import json
from pathlib import Path
import sys
import time

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import restyle

MODEL = "kling/v4.5-preview/reference-to-video"
OUT = restyle.ROOT / "renders/watch-handover"
D1 = OUT.parent / "d1/study-05"
IMAGES = [D1 / f"{n:02}.png" for n in (6, 7, 1, 5)] + [
    OUT / f"{name}.png" for name in ("wing", "port", "starboard")
]


def collect(http, record):
    movie = record.with_suffix(".mp4")
    job = json.loads(record.read_text())
    if not all(job[k].startswith(restyle.QUEUE) for k in ("status_url", "response_url")):
        sys.exit("Unexpected job host")
    previous = None
    while True:
        reply = http.get(job["status_url"])
        reply.raise_for_status()
        state = reply.json()
        if state["status"] != previous:
            previous = state["status"]
            print(previous, flush=True)
        if previous == "COMPLETED":
            break
        time.sleep(10)
    result = http.get(job["response_url"])
    if result.is_error:
        sys.exit(f"Job failed: HTTP {result.status_code} {result.text[:300]}")
    data = result.json()
    record.with_suffix(".draft").write_text(json.dumps({
        k: data.get(k) for k in ("draft_id", "draft_expires_at", "usage")
    }))
    url = data["video"]["url"]
    if not url.startswith("https://"):
        sys.exit("Unexpected media URL")
    tmp = movie.with_suffix(".part")
    with restyle.httpx.stream("GET", url, follow_redirects=True, timeout=180) as stream:
        stream.raise_for_status()
        with tmp.open("wb") as file:
            for chunk in stream.iter_bytes():
                file.write(chunk)
    tmp.replace(movie)
    print(movie)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scene = parser.add_mutually_exclusive_group()
    scene.add_argument("--anime", action="store_true", help="use the eight anime panels for Through the Rail")
    scene.add_argument("--lunar", action="store_true", help="use the lunar flyby scene and its own job record")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit", action="store_true")
    mode.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    folder, images, script = OUT, IMAGES, HERE / "scene.txt"
    if args.lunar:
        folder = OUT.parent / "lunar-watch"
        script = HERE.parent / "lunar-watch/scene.txt"
        names = ("approach", "seats", "yan", "ilya", "portrait", "monitor", "night", "friends")
        images = [folder / f"{name}.png" for name in names]
    elif args.anime:
        folder = OUT / "anime"
        script = HERE / "anime.txt"
        names = ("profile", "grip", "face", "shaft", "wing", "port", "starboard", "tap")
        images = [folder / f"{name}.png" for name in names]
    record = folder / ("lunar-watch.json" if args.lunar else "through-the-rail.json")
    movie = record.with_suffix(".mp4")
    if args.resume:
        if not record.exists() or movie.exists():
            parser.error("Need an existing job without a downloaded movie")
        with restyle.session(restyle.key()) as http:
            return collect(http, record)

    prompt = script.read_text().strip()
    body = dict(prompt=prompt, duration=45, resolution="480p", aspect_ratio="21:9")
    for n, path in enumerate(images, 1):
        with Image.open(path) as im:
            w, h = im.size
            im.verify()
        if min(w, h) < 300 or not .4 <= w / h <= 2.5 or path.stat().st_size > 30_000_000:
            parser.error(f"Invalid reference {path}")
        if f"@Image{n}" not in prompt:
            parser.error(f"Unmapped reference {n}")
        print(n, path.name, w, h)
    print(MODEL, len(prompt), "characters, 45 s, 480p, estimated USD 2.97", flush=True)
    if not args.submit:
        return
    marker = record.with_suffix(".attempt")
    if marker.exists() or record.exists() or movie.exists():
        parser.error("Already attempted. Use --resume for a recorded job.")
    secret = restyle.key()
    client = restyle.fal_client.SyncClient(key=secret)
    with restyle.session(secret) as http:
        body["image_urls"] = [client.upload_file(path) for path in images]
        with marker.open("x") as lock:
            lock.write("One 45 s draft at 480p")
        job = restyle.submit(http, MODEL, body)
        record.write_text(json.dumps({**job, "model": MODEL, "input": body}, indent=2))
        print("Job saved", flush=True)
        collect(http, record)


if __name__ == "__main__":
    main()
