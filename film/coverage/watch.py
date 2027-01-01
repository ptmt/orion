"""D1. Hold the rear two-shot through the last strip of daylight."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import dolly, dim, light, scene, render

dim("Ceiling return", 0.72)
dim("Reading lamp", 8)
dim("Console", 1.7)
dim("Wall wash", 2.3)
scene.view_settings.exposure = -0.36
light("Monitor edge", (0.03, 0.68, 1.77), (0, 0, 1.18), 4, (0.43, 0.68, 1), 0.9, 0.06)
dolly(
    "Last light",
    35,
    3.2,
    [
        (1, (-0.41, -1.88, 1.39), (-0.04, 0.62, 1.27), (-0.38, 0, 1.26)),
        (30, (-0.34, -1.72, 1.38), (-0.02, 0.62, 1.28), (-0.38, 0, 1.26)),
        (72, (-0.15, -1.36, 1.35), (0.025, 0.62, 1.3), (0.56, 1.45, 1.34)),
        (132, (-0.025, -1.11, 1.34), (0.012, 0.62, 1.302), (0.38, 0, 1.24)),
    ],
)
render("watch", 132)
