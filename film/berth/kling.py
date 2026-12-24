"""Reproduce the shot 03 or shot 06 comparison. A paid request requires --submit."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import restyle

MEDIA = restyle.ROOT / "renders"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submit", action="store_true")
    shot = parser.add_mutually_exclusive_group()
    shot.add_argument("--sun", action="store_true", help="animate the enhanced Cycles frame for shot 06")
    shot.add_argument("--sun-pair", action="store_true", help="supply both enhanced endpoints of shot 06")
    args = parser.parse_args()
    end = None
    if args.sun or args.sun_pair:
        source = MEDIA / "sun/Orion-sun-photo.png"
        record = source.parent / "Orion-sun-kling45.json"
        if args.sun_pair:
            end = source.parent / "Orion-sun-photo-end.png"
            record = source.parent / "Orion-sun-kling45-pair.json"
        model = "kling/v4.5-preview/image-to-video"
        body = {"prompt": (HERE / "sun-kling.txt").read_text().strip(), "duration": 6, "resolution": "1080p"}
    else:
        source = MEDIA / "berth/03/start.png"
        record = source.parent / "kling45.json"
        model = "kling/v4.5-preview/reference-to-video"
        motion = (HERE / "prompts/03/take2.txt").read_text().strip()
        body = {
            "prompt": "Use @Image1 for the opening composition, astronaut, raised left glove, "
                      "suit details, lighting and orbital setting. " + motion,
            "duration": 5,
            "resolution": "1080p",
            "aspect_ratio": "21:9",
        }
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if end:
        digest = {source.name: digest, end.name: hashlib.sha256(end.read_bytes()).hexdigest()}
    print(model, source, digest, body, sep="\n", flush=True)
    if not args.submit:
        return
    marker = record.with_suffix(".attempt")
    if marker.exists() or record.exists() or record.with_suffix(".mp4").exists():
        sys.exit("Already attempted. Resume a recorded job using film/restyle.py --resume.")
    secret = restyle.key()
    client = restyle.fal_client.SyncClient(key=secret)
    url = client.upload_file(source)
    if args.sun or args.sun_pair:
        body["start_image_url"] = url
        if end:
            body["end_image_url"] = client.upload_file(end)
    else:
        body["image_urls"] = [url]
    with restyle.session(secret) as http:
        with marker.open("x") as lock:
            lock.write(json.dumps(digest) if end else digest)
        job = restyle.submit(http, model, body)
        record.write_text(json.dumps({**job, "model": model, "input": body, "sha256": digest}, indent=2))
        print("Saved", record, flush=True)
        restyle.collect(http, record)


if __name__ == "__main__":
    main()
