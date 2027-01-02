"""Render the production sets directly from their animated cameras without rewriting them."""

import csv
import json
import shutil
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exposure import ROOT, WORK, configure
from sets import source_path, SETS

with (ROOT / "renders/voyage28/edit.csv").open() as fh:
    lengths = {
        row["reel"]: int(row["timeline_out"]) - int(row["timeline_in"])
        for row in csv.DictReader(fh)
    }


def run(name):
    _, start, shots = SETS[name]
    source = source_path(name)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    configure(s)
    assert s.render.engine == "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU" if any(dev.use for dev in prefs.devices) else "CPU"
    if name == "transfer":
        s.timeline_markers.clear()
        s.camera = s.objects["pair"]
    folder = WORK / "frames" / name
    folder.mkdir(exist_ok=True, parents=True)
    end = start + sum(lengths[k] for k in shots.split()) - 1
    s.frame_start, s.frame_end = start, end
    r = s.render
    s.frame_set(start)
    print("SET", name, start, end, s.camera.name, s.cycles.device, s.cycles.samples, flush=True)
    settings = dict(
        engine=r.engine,
        width=r.resolution_x,
        height=r.resolution_y,
        fps=r.fps,
        shutter=r.motion_blur_shutter,
        position=r.motion_blur_position,
        samples=s.cycles.samples,
        source=str(source.relative_to(ROOT)),
        source_modified=source.stat().st_mtime_ns,
        start=start,
        end=end,
    )
    profile = folder / "profile.json"
    stamp = folder / "settings.json"
    stamp.unlink(missing_ok=True)
    if not profile.exists() or json.loads(profile.read_text()) != settings:
        temp = profile.with_suffix(".tmp")
        temp.write_text(json.dumps(settings))
        temp.replace(profile)
    threshold = profile.stat().st_mtime_ns
    held = {}
    for f in range(start, end + 1):
        path = folder / f"{f:04d}.png"
        if path.exists() and path.stat().st_mtime_ns >= threshold:
            continue
        s.frame_set(f)
        if name in ("alone", "burn", "stern"):
            signature = tuple(o.data.energy for o in s.objects if o.type == "LIGHT")
            if signature in held:
                shutil.copyfile(held[signature], path)
                continue
            held[signature] = path
        tmp = path.with_suffix(".part.png")
        r.filepath = str(tmp)
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Cancelled: {name} frame {f}")
        tmp.replace(path)
    if source.stat().st_mtime_ns != settings["source_modified"]:
        raise RuntimeError(f"Scene changed during render: {name}")
    temp = stamp.with_suffix(".tmp")
    temp.write_text(json.dumps(settings))
    temp.replace(stamp)


for name in sys.argv[sys.argv.index("--") + 1 :]:
    run(name)
