"""One H3 Max image-to-video job. Use film/restyle.py --resume to retrieve it again."""

from pathlib import Path
import hashlib
import json
import sys

root = Path(__file__).resolve().parents[3]
here = root / "renders/restyle/rigger"
sys.path.insert(0, str(root / "film"))
import restyle

image = root / "references/Orion-rigger-photo.png"
sha = hashlib.sha256(image.read_bytes()).hexdigest()
endpoint = "minimax/h3-max/image-to-video"
args = {
    "prompt": Path(__file__).with_name("prompt.txt").read_text().strip(),
    "resolution": "768P",
    "duration": 5,
    "generate_audio": False,
    "prompt_expansion_mode": "disabled",
}
original = json.loads((here / "minimax.json").read_text())
assert (
    original["model"] == endpoint and {k: v for k, v in original["input"].items() if k != "image_url"} == args
)
record = here / "minimax-photo.json"
print(image, sha, endpoint, "5 seconds 768P", flush=True)
if sys.argv[1:] != ["--submit"]:
    sys.exit(0)

secret = restyle.key()
if record.exists():
    sys.exit("Job already recorded")
with restyle.session(secret) as http:
    with (here / "photo.attempt").open("x") as lock:
        lock.write(sha)
    args["image_url"] = restyle.fal_client.SyncClient(key=secret).upload_file(image)
    job = restyle.submit(http, endpoint, args)
    record.write_text(json.dumps({**job, "input": args, "model": endpoint, "sha256": sha}, indent=2))
    print("Queued", record.name, flush=True)
    restyle.collect(http, record)
