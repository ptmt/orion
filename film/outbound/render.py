"""Render independently cached 3D takes. A complete take is the restart boundary."""

from contextlib import contextmanager
from pathlib import Path
import argparse, base64, json, hashlib, subprocess as sp, time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
from io import BytesIO

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "renders/voyage6"
BUILD = ROOT / "renders/gamma/build"
PLAN = json.loads((HERE / "cuts.json").read_text())
FPS = 24


def probe(file):
    return sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,r_frame_rate,nb_frames",
            "-of",
            "csv=p=0",
            file,
        ],
        text=True,
    ).strip()


def assets(clean_bow, no_titles, extra_js=""):
    src = "\n".join(
        (HERE / f).read_text()
        for f in ("models.js", "space.js", "rock.js", "display.js", "shots.js")
    )
    bundle = sp.run(
        [
            "node_modules/.bin/esbuild",
            "--bundle",
            "--log-level=error",
            "--format=iife",
            "--define:CLEAN_BOW=" + json.dumps(clean_bow),
            "--define:OMIT_TITLES=" + json.dumps(no_titles),
        ],
        cwd=BUILD,
        input=(src + extra_js).encode(),
        stdout=sp.PIPE,
        check=True,
    ).stdout
    resources = {"bundle.js": bundle, "hull.bin": (OUT / "hull.bin").read_bytes()}
    if clean_bow:
        resources["hull.bin"] += (ROOT / "renders/voyage15/parked.bin").read_bytes()
    for key in ("clouds", "daymap"):
        with Image.open(ROOT / f"renders/flyby/8k_earth_{key}.jpg") as tex:
            buf = BytesIO()
            tex.resize((2048, 1024), Image.Resampling.LANCZOS).save(buf, format="JPEG", quality=95)
            resources[key + ".jpg"] = buf.getvalue()
    return resources


@contextmanager
def studio(resources, w):
    resources["index.html"] = b'<canvas id="output"></canvas><script src="/bundle.js"></script>'

    def serve(r):
        key = r.request.url.rsplit("/", 1)[-1]
        if key in resources:
            r.fulfill(
                body=resources[key],
                content_type={
                    "html": "text/html",
                    "js": "text/javascript",
                    "jpg": "image/jpeg",
                    "bin": "application/octet-stream",
                }[key.split(".")[-1]],
            )
        else:
            r.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome",
            args=["--disable-background-networking", "--enable-unsafe-swiftshader"],
        )
        page = browser.new_page(offline=True)
        page.route("**/*", serve)
        errors = []
        page.on("console", lambda m: errors.append(m.text[:1600]) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto("http://orion.invalid/index.html")
        if errors:
            raise RuntimeError(errors)
        page.evaluate("w=>film.setup(w)", w)
        try:
            yield page, errors
        finally:
            browser.close()


def main():
    out = OUT
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--clean-bow",
        action="store_true",
        help="V15 background plates without the V6 face-mounted laser",
    )
    parser.add_argument("--no-titles", action="store_true",
                        help="Render clean Cut 28 plates without editorial captions")
    parser.add_argument("--proof", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.clean_bow:
        plates = {"escort", "unlock", "launch", "wing", "miss", "alone"}
        if set(args.names) - plates:
            parser.error("Use film/boom for the deployed laser")
        args.names = args.names or sorted(plates)
        out = ROOT / "renders/voyage15"
    if args.no_titles:
        out = ROOT / "renders/voyage28/outbound"
    takes = out / "reels"
    if set(args.names) - {row[0] for row in PLAN}:
        parser.error("Unknown take")
    w = 768 if args.proof else args.width
    h = round(w / 2.4)
    if not args.proof and (w != 1440 or h != 600):
        parser.error("Use --proof for low-resolution tests")
    takes.mkdir(exist_ok=True, parents=True)
    (out / "cache").mkdir(exist_ok=True)
    (out / "proofs").mkdir(exist_ok=True)
    resources = assets(args.clean_bow, args.no_titles)
    recipe = hashlib.sha256(b"limited-yuv420p-v1" + b"".join(resources.values())).hexdigest()
    jobs = []
    for row in PLAN:
        name, duration = row[:2]
        if args.names and name not in args.names:
            continue
        output = takes / (name + ".mp4")
        stamp = out / "cache" / (name + ".json")
        key = hashlib.sha256((recipe + str((w, h, FPS, row))).encode()).hexdigest()
        if (
            not (args.proof or args.force)
            and output.exists()
            and stamp.exists()
            and json.loads(stamp.read_text())["key"] == key
            and probe(output) == f"{w},{h},24/1,{duration*FPS}"
        ):
            continue
        jobs.append((name, duration * FPS, key, stamp, output))
    if not jobs:
        print("All requested takes verified.")
        return
    with studio(resources, w) as (page, errors):
        sheet = Image.new("RGB", (1080, 171 * len(jobs)), "#0e1219")
        for row, (name, n, key, stamp, output) in enumerate(jobs):
            print("render", name, n, flush=True)
            start = time.monotonic()
            if not args.proof:
                tmp = output.with_suffix(".part.mp4")
                proc = sp.Popen(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-y",
                        "-f",
                        "image2pipe",
                        "-c:v",
                        "mjpeg",
                        "-framerate",
                        "24",
                        "-i",
                        "-",
                        "-c:v",
                        "libx264",
                        "-vf",
                        "scale=in_range=full:out_range=tv,setsar=1",
                        "-color_range",
                        "tv",
                        "-preset",
                        "fast",
                        "-crf",
                        "14",
                        "-pix_fmt",
                        "yuv420p",
                        "-movflags",
                        "+faststart",
                        tmp,
                    ],
                    stdin=sp.PIPE,
                )
            try:
                for col, i in enumerate([0, n // 2, n - 1] if args.proof else range(n)):
                    picture = base64.b64decode(
                        page.evaluate("args=>film.draw(...args)", [name, i, n])
                    )
                    if errors:
                        raise RuntimeError(errors)
                    if args.proof:
                        (out / "proofs" / f"{name}-{col}.jpg").write_bytes(picture)
                        sheet.paste(
                            Image.open(BytesIO(picture)).resize((360, 150)), (col * 360, row * 171)
                        )
                        ImageDraw.Draw(sheet).text(
                            (col * 360 + 5, 150 + row * 171), f"{name}   {i}", fill="white"
                        )
                    else:
                        proc.stdin.write(picture)
            finally:
                if not args.proof:
                    proc.stdin.close()
                    code = proc.wait()
            if args.proof:
                sheet.save(out / "proof.jpg", quality=94)
            else:
                if code or probe(tmp) != f"{w},{h},24/1,{n}":
                    raise RuntimeError(name)
                tmp.replace(output)
                stamp.write_text(
                    json.dumps(
                        dict(
                            key=key,
                            frames=n,
                            seconds=time.monotonic() - start,
                            bytes=output.stat().st_size,
                        )
                    )
                )


if __name__ == "__main__":
    main()
