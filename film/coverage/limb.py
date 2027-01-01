"""Refuelling orbit. Let the near tanker clear the shield against Earth."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector
from rig import scene, dolly, render, light

for lamp in scene.objects:
    if lamp.type == "LIGHT" and lamp.data.type == "SUN":
        if lamp.data.energy > 1:
            lamp.data.color = (1, 0.86, 0.68)
            lamp.rotation_euler = Vector((-0.83, -0.23, 0.44)).to_track_quat("Z", "Y").to_euler()
            lamp.data.energy = 6.4
        else:
            lamp.data.energy = 0.49
light("Transfer work light", (67, -15, -0.5), (68, -8, -3), 320, (0.53, 0.77, 1), 3, 0.4)
scene.view_settings.exposure = -0.13
scene.render.resolution_x, scene.render.resolution_y = 1200, 500
other = next(o for o in scene.objects if o.name.startswith("Neighbour") and o.parent is None)
other.location = (58, 1150, 284)
cam = dolly(
    "Over the limb",
    36,
    8,
    [
        (1, (103, -142, -21), (61, -7, 7), (53, -6, 0)),
        (132, (73, -140, -10), (59, -7, 4), (53, -6, 0)),
    ],
)
cam.data.clip_end = 35000
render("limb", 132)
