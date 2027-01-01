"""Equirectangular view of the stabilized Earth feed, shared by all four seats."""

from math import pi, tau
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "inserts")]
from stage import scene, ROOT, obj
from timing import FRAMES
from panorama import display, window

panel = window("All azimuths", display(FRAMES), (0, 0, 0), 2, 1, tau)
# Looking from +Y, image right is -X. The window convention takes positive
# panel X toward image left, so retain the D1 orientation.
scene.camera = cam = obj(
    "Earth panorama", bpy.data.cameras.new("Earth"), (0, 2, 0), rot=(pi / 2, 0, pi)
)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2
scene.frame_set(56)
scene.view_settings.exposure = -0.98
scene.render.use_motion_blur = False
scene.render.resolution_x, scene.render.resolution_y = 3072, 1536
scene.cycles.samples = 2
scene.cycles.max_bounces = 0
scene.cycles.use_denoising = False
scene.render.filepath = str(ROOT / "renders/voyage22/earth.png")
bpy.ops.render.render(write_still=True)
