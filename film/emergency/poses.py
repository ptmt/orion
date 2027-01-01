"""Bake the existing motion into world-space vertices for Blender shape keys."""

from base64 import b64decode
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "voyage"))
from interior import build

OUT = HERE.parents[1] / "renders/voyage11/poses"
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", args=["--disable-background-networking"])
    page = browser.new_page(offline=True)
    page.set_content(build(False, geometry_hook=(HERE / "pose.js").read_text()))
    page.evaluate("capture()")
    for take, ids, frames in [
        ("refuge", [0, 1, 2, 3], [35]),
        ("rungs", [3], list(range(0, 64, 2)) + [63]),
        ("lower", [3], list(range(6, 77, 2))),
        ("reach", [3], list(range(0, 108, 2)) + [107]),
    ]:
        dest = OUT / take
        dest.mkdir(exist_ok=True, parents=True)
        for j, i in enumerate(frames):
            xyz, colors, faces = map(
                b64decode, page.evaluate("args=>sample(args)", [take, i, ids, j == 0])
            )
            if not j:
                count = len(xyz)
                assert count > 0 and len(colors) * 3 == count * 4
                (dest / "rgba.bin").write_bytes(colors)
                (dest / "faces.bin").write_bytes(faces)
                print(take, count // 12, len(faces) // 12, flush=True)
            assert len(xyz) == count
            (dest / f"{i:03d}.xyz").write_bytes(xyz)
    browser.close()
