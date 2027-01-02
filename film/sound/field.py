"""Fetch the public HQ previews for the CC0 field recordings used in Cut 27."""

from concurrent.futures import ThreadPoolExecutor
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "renders/voyage27/field"


def fetch(url):
    return subprocess.check_output(
        ["curl", "-fsSL", "--proto", "=https", "--max-time", "150", url]
    )


def download(item):
    name, (artist, number) = item
    target = OUT / (name + ".mp3")
    if target.exists():
        return
    page = fetch(f"https://freesound.org/people/{artist}/sounds/{number}/").decode()
    if "creativecommons.org/publicdomain/zero/1.0/" not in page:
        raise ValueError(f"Check license for {name}")
    url = re.search(
        rf"https://cdn\.freesound\.org/previews/\d+/{number}_\d+-hq\.mp3", page
    )
    if not url:
        raise ValueError(f"Missing preview for {name}")
    data = fetch(url.group())
    target.write_bytes(data)
    print(name, len(data), flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(download, json.loads((HERE / "field.json").read_text()).items()))
