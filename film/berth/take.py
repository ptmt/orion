"""One recorded H3 Max take. Dry run by default, resume with film/restyle.py."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import restyle

MODEL = "minimax/h3-max/image-to-video"
MEDIA = restyle.ROOT / "renders/berth"
SECONDS = {1: 6, 2: 5, 3: 5, 4: 7, 5: 6, 6: 7}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shot", type=int, choices=SECONDS)
    parser.add_argument("take", type=int, choices=range(1, 6))
    parser.add_argument("--submit", action="store_true")
    args = parser.parse_args()
    folder = MEDIA / f"{args.shot:02}"
    stem = f"take{args.take}"
    record = folder / (stem + ".json")
    prompts = Path(__file__).parent / "prompts" / folder.name
    prompt = prompts / (stem + ".txt")
    if not prompt.exists():
        prompt = prompts / "prompt.txt"
    source = folder / (stem + ".png")
    if not source.exists():
        source = folder / "start.png"
    body = dict(prompt=prompt.read_text().strip(), duration=SECONDS[args.shot],
                resolution="1080P", generate_audio=False, prompt_expansion_mode="disabled")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    print(source, prompt.name, body["duration"], "seconds", body["resolution"], flush=True)
    if not args.submit:
        return
    if record.exists() or record.with_suffix(".mp4").exists():
        sys.exit("Take already exists")
    secret = restyle.key()
    with restyle.session(secret) as http:
        body["image_url"] = restyle.fal_client.SyncClient(key=secret).upload_file(source)
        # Keep the marker even on transport errors to prevent duplicate paid jobs.
        with record.with_suffix(".attempt").open("x") as lock:
            lock.write(digest)
        job = restyle.submit(http, MODEL, body)
        record.write_text(json.dumps({**job, "input": body, "model": MODEL, "sha256": digest}, indent=2))
        print("Saved", record, flush=True)
        restyle.collect(http, record)


if __name__ == "__main__":
    main()
