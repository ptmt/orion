"""Reproduce the shot 03 comparison. A paid request requires --submit."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import restyle

SHOT = restyle.ROOT / "renders/berth/03"
MODEL = "kling/v4.5-preview/reference-to-video"
RECORD = SHOT / "kling45.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submit", action="store_true")
    args = parser.parse_args()
    source = SHOT / "start.png"
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    motion = (HERE / "prompts/03/take2.txt").read_text().strip()
    body = {
        "prompt": "Use @Image1 for the opening composition, astronaut, raised left glove, "
                  "suit details, lighting and orbital setting. " + motion,
        "duration": 5,
        "resolution": "1080p",
        "aspect_ratio": "21:9",
    }
    print(MODEL, source, digest, body, sep="\n", flush=True)
    if not args.submit:
        return
    marker = RECORD.with_suffix(".attempt")
    if marker.exists() or RECORD.exists() or RECORD.with_suffix(".mp4").exists():
        sys.exit("Already attempted. Resume a recorded job using film/restyle.py --resume.")
    secret = restyle.key()
    body["image_urls"] = [restyle.fal_client.SyncClient(key=secret).upload_file(source)]
    with restyle.session(secret) as http:
        with marker.open("x") as lock:
            lock.write(digest)
        job = restyle.submit(http, MODEL, body)
        RECORD.write_text(json.dumps({**job, "model": MODEL, "input": body, "sha256": digest}, indent=2))
        print("Saved", RECORD, flush=True)
        restyle.collect(http, RECORD)


if __name__ == "__main__":
    main()
