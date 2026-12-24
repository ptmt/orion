"""Generate lunar plates or the tracking shot on fal. Paid calls require --submit."""

import argparse
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import restyle

OUT = restyle.ROOT / "renders/lunar"
MODELS = {
    "nano": (
        "google/nano-banana-3/edit",
        ["base.png"],
        dict(resolution="2K", output_format="png"),
    ),
    "kling": (
        "kling/v4.5-preview/reference-to-video",
        ["nano.png"],
        dict(resolution="1080p", duration=10),
    ),
    "zenith-kling": (
        "kling/v4.5-preview/reference-to-video",
        [f"zenith/sun-{i}.png" for i in (1, 49, 88, 145, 250)],
        dict(resolution="1080p", duration=11),
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("take", choices=MODELS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit", action="store_true")
    mode.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    take = args.take
    model, sources, settings = MODELS[take]
    body = dict(
        settings, aspect_ratio="16:9", prompt=(HERE / f"{take}.txt").read_text().strip()
    )
    print(model, sources, body, flush=True)
    record = OUT / f"{take}.json"
    if not (args.submit or args.resume):
        return
    if args.resume and not record.exists():
        parser.error("No job to resume")
    if args.submit and (record.exists() or record.with_suffix(".attempt").exists()):
        parser.error("Already attempted. Use --resume for a recorded job.")
    secret = restyle.key()
    with restyle.session(secret) as http:
        if args.submit:
            client = restyle.fal_client.SyncClient(key=secret)
            body["image_urls"] = [
                client.upload_file(OUT / source) for source in sources
            ]
            with record.with_suffix(".attempt").open("x") as marker:
                marker.write(model)
            job = restyle.submit(http, model, body)
            record.write_text(
                json.dumps({**job, "model": model, "input": body}, indent=2)
            )
        if take != "nano":
            return restyle.collect(http, record)
        job = json.loads(record.read_text())
        if not all(
            job[k].startswith(restyle.QUEUE) for k in ("status_url", "response_url")
        ):
            sys.exit("Unexpected job host")
        while True:
            reply = http.get(job["status_url"])
            reply.raise_for_status()
            status = reply.json()
            print(status["status"], flush=True)
            if status["status"] == "COMPLETED":
                break
            time.sleep(5)
        reply = http.get(job["response_url"])
        reply.raise_for_status()
        result = reply.json()
        print(result.get("usage"))
        image = restyle.httpx.get(
            result["images"][0]["url"], follow_redirects=True, timeout=120
        )
        image.raise_for_status()
        record.with_suffix(".png").write_bytes(image.content)


if __name__ == "__main__":
    main()
