"""One trial per model. The same still and prompt go to both endpoints."""

import json
import sys
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "renders/restyle/rigger"
sys.path.insert(0, str(ROOT / "film"))
import restyle

image = ROOT / "references/Orion-rigger.png"
prompt = Path(__file__).with_name("prompt.txt").read_text().strip()
digest = hashlib.sha256(image.read_bytes()).hexdigest()
requests = {
    "kling": ("fal-ai/kling-video/v2.5-turbo/pro/image-to-video", {"duration": "5"}),
    "minimax": (
        "minimax/h3-max/image-to-video",
        {"resolution": "768P", "duration": 5, "generate_audio": False, "prompt_expansion_mode": "disabled"},
    ),
}
if sys.argv[1:] != ["--submit"]:
    print(digest, image, prompt, requests, sep="\n")
    sys.exit(0)

HERE.mkdir(parents=True, exist_ok=True)
secret = restyle.key()
with restyle.session(secret) as http:
    with (HERE / "attempt.txt").open("x") as lock:
        lock.write(digest)
    url = restyle.fal_client.SyncClient(key=secret).upload_file(image)
    for name, (endpoint, settings) in requests.items():
        args = dict(settings, image_url=url, prompt=prompt)
        record = HERE / (name + ".json")
        print("Sending", name, flush=True)
        try:
            job = restyle.submit(http, endpoint, args)
        except SystemExit as exc:
            print(name, str(exc)[:240], flush=True)
            continue
        record.write_text(json.dumps({**job, "model": endpoint, "input": args, "sha256": digest}, indent=2))
        print("Queued", record.name, flush=True)
