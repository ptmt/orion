"""One fixed entrance pupil on the apron at standing eye height."""

import sys
from pathlib import Path
from math import radians, tan

sys.path.insert(0, str(Path(__file__).parent))
from set8 import stage, OUT

stage.OUT = OUT
assert stage.args.keep and "Ridge and regolith" in stage.scene.objects
from stage import scene, paint, camera, solid, tube, light, wire, text, render, Y

scene.timeline_markers.clear()
scene.render.use_motion_blur = False
scene.render.resolution_x, scene.render.resolution_y = 3840, 2160
scene.world.color = (0, 0, 0)
for o in scene.objects:
    if o.name.startswith("Stars"):
        o.hide_render = True
    if o.type == "LIGHT":
        o.data.energy *= 0.5
alloy = paint("Ribbed alloy", (0.25, 0.275, 0.286), 0.62, 0.45, 64)
black = paint("Seal", (0.021, 0.028, 0.041), 0.34, 0.4)
ceramic = paint("Lunar white", (0.54, 0.55, 0.49), 0.22, 0.55, 56)
foil = paint("Blanket", (0.45, 0.199, 0.051), 0.8, 0.39, 57)
amber = paint("Step lights", (1, 0.417, 0.093), glow=5)
cool = paint("Airlock", (0.48, 0.79, 1), glow=3)
# Modular airlock, exposed lines, truss ladders and service apron.
solid(None, alloy, (8.1, 16.3, 1.58), (3.1, 2.1, 3.83), 0.17)
solid(None, ceramic, (8.1, 15.2, 1.62), (2.79, 0.32, 3.38), 0.125)
solid(None, black, (8.1, 14.98, 1.53), (1.72, 0.24, 2.55), 0.107)
solid(None, alloy, (8.1, 14.79, 1.53), (1.47, 0.17, 2.34), 0.078)
tube(None, black, (8.1, 14.69, 1.83), 0.364, 0.135, Y)
tube(None, cool, (8.1, 14.61, 1.83), 0.277, 0.026, Y)
solid(None, amber, (8.1, 14.95, 3.04), (1.24, 0.19, 0.085), 0.029)
text(None, black, (8.1, 14.69, 0.955), "LOCK  02", 0.174)
for j in range(4):
    solid(None, alloy, (8.1, 14.46 - 0.31 * j, 0.33 - 0.097 * j), (2.1, 0.38, 0.102), 0.02)
for s in (-1, 1):
    x = 8.1 + s * 0.91
    wire(None, foil, [[(x, 14.75, 1.31), (x, 13.55, 1.03), (x, 13.45, 0.95), (x, 13.45, 0)]], 0.044)
    for j in range(7):
        tube(None, black, (x + s * 0.21, 14.98, 0.52 + j * 0.35), 0.061, 0.17, Y, 8)
for j in range(20):
    solid(None, alloy, (-6.48, 15.61, 0.14 + j * 0.18), (0.68, 0.073, 0.047))
for x in [-6.83, -6.14]:
    tube(None, foil, (x, 15.61, 1.83), 0.05, 3.7)
for j in range(6):
    x = -7.65 + 0.131 * j
    wire(
        None,
        black if j % 2 else foil,
        [[(x, 16.1, 2.59), (x, 15.5, 1.32), (x, 15.12, 0.06), (x - 1.11, 14, 0.01), (x - 2.59, 12, 0)]],
        0.05,
    )
for j in range(10):
    t = j / 9
    x = 5.1 - 9 * t
    y = 10 + 80 * t
    for s in (-1, 1):
        tube(None, alloy, (x + s * 2.7, y, 0.386), 0.052, 1.36)
        tube(None, amber, (x + s * 2.7, y, 1.07), 0.073, 0.143)
light("Apron", (7.98, 13.2, 4.27), (7.94, 15, 0), 670, (1, 0.736, 0.448), 1.2)
light("Station rim", (-8, 22, 10), (-7, 17, 5), 1850, (0.58, 0.78, 1), 1.5)
light("Ridge", (6, 50, 21), (0, 96, 0), 3900, (0.57, 0.66, 0.79), 12)
cam = camera(1, "Base", (0, -5, 1.62), (0, 5, 1.62 + 10 * tan(radians(13))), 18 / tan(radians(33)), 16)
cam.data.clip_end = 1400
cam.data.dof.use_dof = False
render("base", 1)
