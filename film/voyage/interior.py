"""Film the six-deck set offline with the same motions as the Gamma studio."""

from base64 import b64decode, b64encode
from pathlib import Path
import argparse
import json
from io import BytesIO
import subprocess
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "renders/voyage5"
SRC = HERE.parent / "gamma/three"
BUILD = ROOT / "renders/gamma/build"


def build(need_archive, *, geometry_hook="", set_file=BUILD / "ascent.bin"):
    frames = []
    if need_archive:
        for i in range(142, 194):
            buffer = BytesIO()
            with Image.open(ROOT / "renders/voyage4/frames/wave" / f"{i:04d}.png") as photo:
                photo.convert("RGB").resize((480, 200), Image.Resampling.LANCZOS).save(
                    buffer, format="JPEG", quality=96
                )
            frames.append(b64encode(buffer.getvalue()).decode())

    motion = (BUILD / "motion.json").read_text()
    g = json.loads((ROOT / "ship_model.json").read_text())["mission"]["acceleration_g"] * 9.80665
    if abs(json.loads(motion)["gravity"] - g) > 1e-6:
        raise ValueError("Refresh the motion cache in film/gamma/three")
    code = [f"const gravity={g}, motion={motion};"]
    code.extend(
        (SRC / f"{name}.js").read_text() for name in ("imports", "model", "set", "actors", "shots")
    )
    code.extend(
        (HERE / name).read_text()
        for name in ("portrait.js", "acting.js", "crew.js", "lighting.js", "incident.js", "cabin.js")
    )
    if geometry_hook:
        code.append(geometry_hook)
    js = subprocess.run(
        [BUILD / "node_modules/.bin/esbuild", "--bundle", "--minify", "--format=iife"],
        cwd=BUILD,
        input="\n".join(code),
        text=True,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    data = b64encode(set_file.read_bytes()).decode()
    crew = (ROOT / "renders/voyage5/crew.json").read_text()
    portrait = (OUT / "portrait.json").read_text()
    return f'<script id="portrait" type="application/json">{portrait}</script><script id="recording" type="application/json">{json.dumps(frames)}</script><script id="wardrobe"  type="application/json">{crew}</script><canvas id="scene"></canvas><script id="ship" type="application/octet-stream">{data}</script><script>{js}</script>'


def shoot(args):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--disable-background-networking", "--enable-unsafe-swiftshader"]
        )
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda err: print(err, flush=True))
        page.on("console", lambda m: print(m.text[:900], flush=True) if m.type == "error" else None)
        page.set_content(build(not args.names or bool({"lake", "memory"} & set(args.names))))
        page.evaluate("w=>cabin.prepare(w)", 480 if args.sheet else args.width)
        routes = page.evaluate("cabin.routes")
        if unknown := set(args.names) - routes.keys():
            raise ValueError(f"Unknown cameras {unknown}")
        if args.probe:
            for spec in args.probe:
                name, *numbers = spec.split(":")
                for i in numbers:
                    picture = page.evaluate("([a,b])=>cabin.render(a,b)", [name, int(i)])
                    (OUT / f"{name}-{i}.jpg").write_bytes(b64decode(picture))
            browser.close()
            return
        sheet = Image.new("RGB", (1080, 168 * len(routes)), (11, 14, 20))
        for row, (name, (_, n, *_)) in enumerate(routes.items()):
            if args.names and name not in args.names:
                continue
            folder = OUT / ("proofs" if args.sheet else "frames") / name
            folder.mkdir(exist_ok=True, parents=True)
            print(name, n, flush=True)
            poses = []
            acting = []
            record = folder / "camera.json"
            rebuild = (
                args.sheet
                or args.refresh
                or not record.exists()
                or any(not (folder / f"{f:04d}.jpg").exists() for f in range(n))
            )
            for col, i in enumerate([0, n // 2, n - 1] if args.sheet else range(n)):
                dest = folder / f"{i:04d}.jpg"
                if rebuild:
                    picture, pose, controls = page.evaluate(
                        "([a,b])=>[cabin.render(a,b),cabin.pose(),cabin.performance()]", [name, i]
                    )
                    acting.append(controls)
                    poses.append(pose)
                    dest.write_bytes(b64decode(picture))
                if args.sheet:
                    with Image.open(dest) as im:
                        sheet.paste(im.resize((360, 150)), (360 * col, row * 168))
                    ImageDraw.Draw(sheet).text((5, row * 168 + 150), name, fill="white")
            if poses and name not in ("climb", "entry", "wake") and any(p != poses[0] for p in poses):
                raise ValueError(f"{name} moved during a fixed take")
            if not args.sheet and len(poses) == n:
                if any(acting):
                    (folder / "acting.json").write_text(json.dumps(acting))
                record.write_text(json.dumps(poses))
        if args.sheet:
            sheet.save(OUT / "cabin.jpg", quality=94)
        browser.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--width", type=int, default=1440)
    p.add_argument("--probe", nargs="+")
    p.add_argument("--sheet", action="store_true")
    p.add_argument("--refresh", action="store_true")
    p.add_argument("names", nargs="*")
    shoot(p.parse_args())
