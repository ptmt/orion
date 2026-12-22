"""Rebuild the opening from the current ship.

python3 film/draft/make.py              # Everything that changed
python3 film/draft/make.py --stills     # Two frames per shot, for a quick look
python3 film/draft/make.py 2 4b         # Scene 2 and shot 4B, reusing the rest
python3 film/draft/make.py --keep-ship  # Ignore newer changes to the ship
"""

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
from cut import SHOTS
from finish import caption, sound

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "renders/draft"
SHIP = ROOT / "models/current/Orion.blend"
MAC = "/Applications/Blender.app/Contents/MacOS/Blender"
BLENDER = os.environ.get("B") or shutil.which("blender") or MAC


def blender(log, *args):
    run = subprocess.run([BLENDER, "-b", *map(str, args)], capture_output=True, text=True)
    (OUT / log).write_text(run.stdout + run.stderr)
    if run.returncode:
        tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-12:])
        sys.exit(f"Blender failed, full log in {OUT / log}\n{tail}")


def update_ship():
    """Snapshot the ship first, so another session can keep saving the original."""
    snapshot = OUT / "snapshot.blend"
    shutil.copy2(SHIP, snapshot)
    digest = hashlib.sha256(snapshot.read_bytes() + (HERE / "ship.py").read_bytes()).hexdigest()
    stamp, data = OUT / "ship.sha256", OUT / "ship.json"
    if (
        stamp.exists()
        and stamp.read_text() == digest
        and data.exists()
        and (OUT / "ship.blend").exists()
    ):
        print("Ship unchanged since the last draft")
        return
    old = json.loads(data.read_text()) if data.exists() else None
    new_blend, new_json = OUT / "ship.new.blend", OUT / "ship.new.json"
    blender(
        "ship.log",
        snapshot,
        "--python-exit-code",
        1,
        "-P",
        HERE / "ship.py",
        "--",
        new_blend,
        new_json,
    )
    new_blend.replace(OUT / "ship.blend")
    new_json.replace(data)
    stamp.write_text(digest)
    new = json.loads(data.read_text())
    print(f"Ship: {new['length_m']} m long, shield Ø{new['shield_diameter_m']} m")
    if old:
        changed = [p for p in new["parts"] if new["parts"][p] != old["parts"].get(p)]
        print("Changed parts:", ", ".join(changed) or "none measurable")


def digest(shot, fps):
    """Everything this shot depends on. Other shots' functions are left out."""
    text = (HERE / "scenes.py").read_text()
    lines = text.splitlines()
    own = "s" + shot
    body, uses_ship, uses_set, uses_earth = [], False, False, False
    nodes = ast.parse(text).body
    for node in nodes:
        name = getattr(node, "name", "")
        if re.fullmatch(r"s\d[a-z]?", name) and name != own:
            continue
        source = "\n".join(lines[node.lineno - 1 : node.end_lineno])
        body.append(source)
        uses_set |= name == own and "from interior" in source
        uses_earth |= name == own and "k.earth(" in source
        uses_ship |= name == own and "k.ship()" in source
    body += [(HERE / "common.py").read_text(), (ROOT / "ship_model.json").read_text()]
    body.append((HERE / "cut.py").read_text())
    if uses_set or not any(getattr(n, "name", "") == own for n in nodes):
        body.append((HERE / "interior.py").read_text())
    if uses_earth:
        daymap = ROOT / "renders/flyby/8k_earth_daymap.jpg"
        body.append(hashlib.sha256(daymap.read_bytes()).hexdigest() if daymap.exists() else None)
    if uses_ship:
        body.append((OUT / "ship.sha256").read_text())
    return hashlib.sha256(f"{fps}{body}".encode()).hexdigest()


def current(shot, fps):
    stamp = OUT / "frames" / shot / "done"
    return stamp.exists() and stamp.read_text() == digest(shot, fps)


def sheet(root, shots, path):
    """Two frames per shot on one page."""
    pages = []
    for shot in shots:
        info = json.loads((root / shot / "notes.json").read_text())
        n = len(info["frames"])
        for f in (max(1, round(n * 0.12)), round(n * 0.75)):
            pages.append(caption(root / shot / f"{f:04d}.png", info["frames"][f - 1], info["fps"]))
    w, h = 640, round(pages[0].height * 640 / pages[0].width)
    columns = min(4, len(pages))
    rows = -(-len(pages) // columns)
    out = Image.new("RGB", (columns * (w + 8) + 8, rows * (h + 8) + 8), (40, 43, 48))
    for i, page in enumerate(pages):
        out.paste(
            page.resize((w, h), Image.LANCZOS),
            (8 + i % columns * (w + 8), 8 + i // columns * (h + 8)),
        )
    out.save(path)
    print("Stills:", path)


def movie(fps):
    """Caption every frame and pipe it straight into the encoder."""
    target, encoder, total = OUT / "Orion-draft.mp4", None, 0
    partial = OUT / "Orion-draft.new.mp4"
    audio = OUT / "sound.wav"
    durations = {
        s: len(json.loads((OUT / "frames" / s / "notes.json").read_text())["frames"]) / fps
        for s in SHOTS
    }
    sound(audio, durations)
    metadata = OUT / "chapters.txt"
    lines = [
        ";FFMETADATA1",
        "title=Орион · Два удара",
        "comment=Earth day map by Solar System Scope (CC BY 4.0), lit and projected on a sphere. "
        "https://www.solarsystemscope.com/textures/ https://creativecommons.org/licenses/by/4.0/",
    ]
    start = 0
    for scene, title in enumerate(("За столом", "На одного", "Земля", "Провожающие"), 1):
        end = start + round(1000 * sum(d for s, d in durations.items() if s.startswith(str(scene))))
        lines.extend(
            ["[CHAPTER]", "TIMEBASE=1/1000", f"START={start}", f"END={end}", f"title={title}"]
        )
        start = end
    metadata.write_text("\n".join(lines) + "\n")
    for shot in SHOTS:
        folder = OUT / "frames" / shot
        info = json.loads((folder / "notes.json").read_text())
        if info["fps"] != fps:
            sys.exit(f"Shot {shot} was rendered at {info['fps']} fps. Rebuild all.")
        for i, note in enumerate(info["frames"], 1):
            page = caption(folder / f"{i:04d}.png", note, fps)
            if encoder is None:
                encoder = subprocess.Popen(
                    [
                        "ffmpeg",
                        "-loglevel",
                        "error",
                        "-y",
                        "-f",
                        "rawvideo",
                        "-pix_fmt",
                        "rgb24",
                        "-s",
                        f"{page.width}x{page.height}",
                        "-r",
                        str(fps),
                        "-i",
                        "-",
                        "-i",
                        str(audio),
                        "-i",
                        str(metadata),
                        "-map_metadata",
                        "2",
                        "-map_chapters",
                        "2",
                        "-c:a",
                        "aac",
                        "-r",
                        "24",
                        "-c:v",
                        "libx264",
                        "-crf",
                        "18",
                        "-pix_fmt",
                        "yuv420p",
                        "-movflags",
                        "+faststart",
                        str(partial),
                    ],
                    stdin=subprocess.PIPE,
                )
            encoder.stdin.write(page.tobytes())
            total += 1
    encoder.stdin.close()
    if encoder.wait():
        sys.exit("ffmpeg failed")
    partial.replace(target)
    print(f"{total / fps:.0f} s draft: {target}")


def render(shot):
    start = time.time()
    if not args.stills:
        stamp = OUT / "frames" / shot / "done"
        stamp.unlink(missing_ok=True)
        # Hash before rendering, so an edit made meanwhile marks the shot stale.
        mark = digest(shot, args.fps)
    blender(
        f"shot-{shot}.log",
        "--factory-startup",
        "--python-exit-code",
        1,
        "-P",
        HERE / "scenes.py",
        "--",
        args.fps,
        shot,
        *(["--stills"] if args.stills else []),
    )
    if not args.stills:
        stamp.write_text(mark)
    print(f"Rendered {shot} in {time.time() - start:.0f} s", flush=True)


parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("only", nargs="*", help="scene number (2) or shot (4b)")
parser.add_argument("--stills", action="store_true", help="two frames per shot, no video")
parser.add_argument("--keep-ship", action="store_true", help="ignore newer ship changes")
parser.add_argument("--fps", type=int, default=12)
args = parser.parse_args()
if args.fps < 1:
    parser.error("fps must be positive")
for o in args.only:
    if not any(s.startswith(o.lower()) for s in SHOTS):
        parser.error(f"unknown shot {o}")
wanted = [s for s in SHOTS if not args.only or any(s.startswith(o.lower()) for o in args.only)]
OUT.mkdir(parents=True, exist_ok=True)
started = time.time()
if not args.keep_ship:
    update_ship()
elif not (OUT / "ship.blend").exists():
    parser.error("no saved ship yet, run once without --keep-ship")
todo = wanted if args.stills else [s for s in wanted if not current(s, args.fps)]
if len(todo) < len(wanted):
    print("Unchanged:", " ".join(s for s in wanted if s not in todo))
# Two processes keep the GPU busy without starving other Blender work.
with ThreadPoolExecutor(2) as pool:
    list(pool.map(render, todo))
if args.stills:
    sheet(OUT / "stills", wanted, OUT / "stills.png")
else:
    stale = [s for s in SHOTS if not current(s, args.fps)]
    if stale:
        print("Render the remaining shots before assembly:", " ".join(stale))
    else:
        movie(args.fps)
        sheet(OUT / "frames", SHOTS, OUT / "sheet.png")
print(f"Took {time.time() - started:.0f} s")
