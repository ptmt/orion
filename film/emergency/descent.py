"""Climb down in two ellipses, then the subjective approach to D4."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from deck import *

deck(2)
egress()
light("Cool shaft", (-2.42, 0.19, 2.51), (-2.2, -0.34, 1), 17, (0.32, 0.52, 1), 0.54, 0.12)
yan = cast("lower")
dolly(
    "Below Yan",
    24,
    3.8,
    [
        (1, (-2.47, 0.95, 0.75), (-2.18, -0.36, 2.01), (-2.19, -0.35, 1.72)),
        (71, (-2.4, 0.77, 0.53), (-2.19, -0.36, 1.06), (-2.19, -0.35, 0.91)),
    ],
)
# D4 uses its actual floor and the same ladder axis.
for o in list(scene.objects):
    o.location.z += 6 if o.type != "CAMERA" else 0
for o in list(scene.objects):
    if o.type == "CAMERA":
        o.delta_location.z = 6
deck(4)
egress()
gate()
light("Landing", (-2.3, 0.19, 2.51), (-2.2, -0.34, 1), 15, (0.31, 0.5, 1), 0.51, 0.07)
landing = cast("rungs", 72)
key(landing, 135, hide_render=False)
key(landing, 136, hide_render=True)
dolly(
    "Last rung",
    23,
    3.5,
    [
        (72, (-1.88, 0.39, 2.766), (-2.24, -0.42, 2.01), (-2.2, -0.44, 1.84)),
        (135, (-1.99, 0.21, 2.46), (-2.22, -0.48, 1.24), (-2.2, -0.41, 1.38)),
    ],
)
dolly(
    "Threshold",
    22,
    2.4,
    [
        (136, (-2.21, -0.035, 1.55), (-2.2, 1.14, 2.11), (-2.2, 1.0, 2.17)),
        (156, (-2.16, 0.15, 1.48), (-2.19, 1.21, 2.035), (-2.2, 1.0, 2.17)),
        (190, (-2.21, 0.73, 1.12), (-2.2, 2.59, 1.05), (-2.2, 2.81, 1)),
    ],
)
scene.frame_end = 190
if stage.args.proof:
    probe()
render("descent", 190)
