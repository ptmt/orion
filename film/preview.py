"""Override saved scene settings for the lighter motion review."""

import os
import bpy

s = bpy.context.scene
s.render.resolution_x = 1440
s.render.resolution_y = 600
s.cycles.samples = 8
s.render.use_motion_blur = True
s.render.filepath = "//preview/"

if os.environ.get("ORION_METAL") == "1":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    prefs.compute_device_type = "METAL"
    for device in prefs.devices:
        device.use = device.type == "METAL"
    s.cycles.device = "GPU"
