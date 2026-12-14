"""Render two matched hero crops from the saved Orion exterior, without saving it."""
import argparse
from pathlib import Path
import sys
import time
import bpy

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("output", type=Path)
args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
args.output.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.frame_set(1)
if not s.camera or not s.camera.name.startswith("01 | Fore quarter"):
    raise RuntimeError("Run on the saved Orion exterior")
s.render.resolution_x,s.render.resolution_y=3840,2160
s.render.resolution_percentage=100
s.render.use_border=True
s.render.use_crop_to_border=True
# Integer pixel edges on the 4K full frame; Blender's Y origin is at bottom.
s.render.border_min_x,s.render.border_max_x=400/3840,1168/3840
s.render.border_min_y,s.render.border_max_y=848/2160,1280/2160
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGBA"
s.render.image_settings.color_depth="8"
s.cycles.use_adaptive_sampling=True
s.cycles.use_denoising=False
for layer in s.view_layers:
    layer.cycles.use_denoising=False
for name,spp,threshold in (("current",64,.026),("trial",256,.01)):
    s.cycles.samples=spp
    s.cycles.adaptive_threshold=threshold
    s.render.filepath=str((args.output/(name+".png")).resolve())
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print(f"{name}: wall seconds {time.monotonic()-start:.2f}",flush=True)
