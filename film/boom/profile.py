"""Orthographic setup views. Hide adjacent berths to expose the base."""

import bpy
from math import pi
from pathlib import Path

out = Path(__file__).resolve().parents[2] / "renders/voyage15"
bpy.ops.wm.open_mainfile(filepath=str(out / "boom.blend"))
s = bpy.context.scene
s.timeline_markers.clear()
for o in s.objects:
    if o.override_library and o.name not in {
        "Forward geometric screen",
        "Axial structure envelope",
    }:
        o.hide_render = True
s.objects["Sky"].hide_render = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.012, 0.021, 1)
d = bpy.data.cameras.new("Elevation")
d.type = "ORTHO"
d.ortho_scale = 14
cam = bpy.data.objects.new("Profile", d)
s.collection.objects.link(cam)
cam.location = (3, -42, 7)
cam.rotation_euler = (pi / 2, 0, 0)
s.camera = cam
s.cycles.device = "CPU"
s.cycles.samples = 4
s.render.use_motion_blur = False
s.render.resolution_x, s.render.resolution_y = 864, 1008
for name, f in [("deployed", 151), ("stowed", 264)]:
    s.frame_set(f)
    s.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
