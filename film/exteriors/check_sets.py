"""Audit all cameras, coverage and shutter settings without writing source scenes."""

from pathlib import Path
import sys
import bpy
import csv

sys.path.insert(0, str(Path(__file__).parent))
from exposure import ROOT, configure, SAMPLES, SCALE, SHUTTER, FPS, WIDTH, HEIGHT
from sets import source_path, SETS

with (ROOT / "renders/voyage28/edit.csv").open() as fh:
    counts = {
        r["reel"]: int(r["timeline_out"]) - int(r["timeline_in"]) for r in csv.DictReader(fh)
    }
for name, (version, first, keys) in SETS.items():
    bpy.ops.wm.open_mainfile(
        filepath=str(source_path(name)),
        load_ui=False,
        use_scripts=False,
    )
    s = bpy.context.scene
    configure(s)
    r = s.render
    assert (r.fps, r.resolution_x, r.resolution_y) == (FPS, WIDTH * SCALE, HEIGHT * SCALE)
    assert (
        r.use_motion_blur
        and r.motion_blur_shutter == SHUTTER
        and r.motion_blur_position == "CENTER"
    )
    assert s.cycles.samples >= SAMPLES and r.engine == "CYCLES"
    if name == "transfer":
        s.timeline_markers.clear()
        s.camera = s.objects["pair"]
    print("SOURCE", name, s.frame_start, s.frame_end, s.cycles.samples, flush=True)
    for k in keys.split():
        last = first + counts[k] - 1
        assert s.frame_start <= first <= last <= s.frame_end, (k, first, last)
        cameras = set()
        for f in (first, (first + last) // 2, last):
            s.frame_set(f)
            assert s.camera is not None
            cameras.add(s.camera.name)
        assert len(cameras) == 1, (k, cameras)
        print("CAMERA", k, first, last, s.camera.name, flush=True)
        first = last + 1
