"""Cinematic versions of three story beats: people in frame and a moving camera.

blender -b --python-exit-code 1 -P film/cinema/render.py -- shield|rigger|burn [--frames 1 60] [--save]
"""

import argparse
import importlib
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / "assembly", HERE.parent / "draft", HERE.parent / "performance"):
    sys.path.insert(0, str(folder))

FPS = 24
SHOTS = {"shield": "factory", "rigger": "space", "burn": "space"}
EXPOSURE = {"shield": -0.35, "rigger": 0.0, "burn": 0.0}

p = argparse.ArgumentParser()
p.add_argument("shot", choices=SHOTS)
p.add_argument("--frames", type=int, nargs="*", help="stills")
p.add_argument("--part", type=int, nargs=2, default=(0, 1), metavar=("I", "N"), help="every Nth frame from I")
p.add_argument("--save", action="store_true")
p.add_argument("--width", type=int, default=1920)
p.add_argument("--samples", type=int, default=64)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])

k, update, seconds = getattr(importlib.import_module(SHOTS[a.shot]), a.shot)()
folder = HERE.parents[1] / "renders/cinema" / a.shot
(folder / "frames").mkdir(parents=True, exist_ok=True)
k.bake(seconds, FPS, update)
s, r = k.s, k.s.render
r.engine = "CYCLES"
if sys.platform == "darwin":
    devices = bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type = "METAL"
    devices.get_devices()
    for d in devices.devices:
        d.use = d.type == "METAL"
    s.cycles.device = "GPU"
s.cycles.samples, s.cycles.use_denoising = a.samples, True
s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
s.cycles.max_bounces, s.cycles.transparent_max_bounces, s.cycles.volume_bounces = 5, 24, 0
s.cycles.sample_clamp_indirect = 8
r.use_persistent_data = True
r.use_motion_blur, r.motion_blur_shutter = True, 0.5
r.resolution_x, r.resolution_y = a.width, round(a.width / 2.4 / 2) * 2
r.resolution_percentage = 100
s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
s.view_settings.exposure = EXPOSURE[a.shot]
r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"Orion-{a.shot}.blend"), compress=True)
first, step = a.part
todo = a.frames if a.frames is not None else range(1 + first, s.frame_end + 1, step)
for f in todo:
    path = folder / (f"still-{f:04d}.png" if a.frames is not None else f"frames/{f:04d}.png")
    if a.frames is None and path.exists():
        continue
    s.frame_set(f)
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
