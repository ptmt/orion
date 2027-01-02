"""Bake the contact solver to point samples, with no browser image capture."""

from pathlib import Path
from base64 import b64decode
from playwright.sync_api import sync_playwright
import sys, json, csv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "voyage"))
from interior import build

R = HERE.parents[1] / "renders"
OUT = R / "voyage25/motion"
OUT.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel="chrome", args=["--disable-background-networking"]
    )
    page = browser.new_page(offline=True)
    page.set_content(build(False, geometry_hook=(HERE / "motion.js").read_text()))
    page.evaluate("setupMotion()")
    sample = "args=>motionFrame(args)"
    legacy = page.evaluate(sample, ["refuge", 35, True, True])[2]
    (OUT / "legacy.json").write_text(json.dumps(legacy))
    print("legacy", legacy[-1][2] + legacy[-1][3], flush=True)
    with (R / "voyage24/sources.csv").open() as f:
        for row in csv.DictReader(f):
            if row["type"] != "jpg":
                continue
            k = row["shot"]
            name = "return" if k == "wake" and int(row["first_frame"]) else k
            if len(sys.argv) > 1 and name not in sys.argv[1:]:
                continue
            folder = OUT / name
            folder.mkdir(exist_ok=True)
            count = int(row["timeline_out"]) - int(row["timeline_in"])
            poses = []
            print(name, count, flush=True)
            if (folder / "camera.json").exists():
                continue
            for i in range(count):
                config, xyz, groups, rgba, tri = page.evaluate(
                    sample, [k, int(row["first_frame"]) + i, i == 0, False]
                )
                poses.append(config)
                data = b64decode(xyz)
                if i == 0:
                    length = len(data)
                    assert length * 4 == 3 * len(b64decode(rgba))
                    (folder / "groups.json").write_text(json.dumps(groups))
                    (folder / "color").write_bytes(b64decode(rgba))
                    (folder / "faces").write_bytes(b64decode(tri))
                assert len(data) == length, (k, i)
                if data:
                    (folder / f"{i+1:04}.xyz").write_bytes(data)
            (folder / "camera.json").write_text(json.dumps(poses))
    browser.close()
