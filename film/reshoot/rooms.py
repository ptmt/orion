"""Shoot the existing character and retrieval animation against the fitted set."""

from pathlib import Path
import sys
import csv
from base64 import b64decode
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "renders/voyage24"
sys.path.insert(0, str(HERE.parent / "voyage"))
import interior


def shoot():
    proof = "--proof" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome",
            args=["--disable-background-networking", "--enable-unsafe-swiftshader"],
        )
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda e: print(e, flush=True))
        page.on(
            "console",
            lambda m: print(m.text[:1600], flush=True) if m.type == "error" else None,
        )
        page.set_content(
            interior.build(
                True,
                geometry_hook=(HERE / "rooms.js").read_text(),
                set_file=OUT / "ascent.bin",
            )
        )
        page.evaluate("w=>cabin.prepare(w)", 720 if proof else 1440)
        routes = page.evaluate("cabin.routes")
        with (OUT.parent / "voyage23/edit.csv").open() as f:
            for row in csv.DictReader(f):
                key = row["reel"]
                if key not in routes or names and key not in names:
                    continue
                a, b = int(row["in"]), int(row["out"])
                folder = OUT / ("tests" if proof else "rooms") / key
                folder.mkdir(parents=True, exist_ok=True)
                print(key, a, b, flush=True)
                frames = [(a + b) // 2] if proof else range(a, b)
                if proof and key == "power":
                    frames = [0, 12, 31]
                for i in frames:
                    path = folder / f"{i:04d}.jpg"
                    if path.exists() and not proof:
                        continue
                    data = b64decode(
                        page.evaluate("([k,f])=>cabin.render(k,f)", [key, i])
                    )
                    assert len(data) > 2500, (key, i)
                    path.write_bytes(data)
        browser.close()


if __name__ == "__main__":
    shoot()
