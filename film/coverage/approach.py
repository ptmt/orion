"""Both scouts on their original burn and contact clock. No time remapping."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import scene, dolly, dim, light, render

port = scene.objects["Port"]
dim("Sun", 1.15)
dim("Inspection lamp", 60)
dim("Service strip", 28)
dim("Limb", 158)
for side in ("Port", "Starboard"):
    light(
        "Cradle spill",
        (-1.35, 0.42, 1.08),
        (0, -1, 0),
        92,
        (0.50, 0.71, 1),
        1.2,
        0.12,
        scene.objects[side],
    )
scene.cycles.transparent_max_bounces = 18
scene.cycles.max_bounces = 2
scene.render.resolution_x, scene.render.resolution_y = 1200, 500
scene.view_settings.exposure = -0.26

dolly(
    "Crossing the sill",
    41,
    3.2,
    [
        (1, (4.95, -5.7, 1.64), (-0.2, -1.16, 0.13), (0, -1.75, 0)),
        (88, (4.32, -3.22, 0.77), (0.14, -0.65, 0.08), (0, -0.5, 0)),
    ],
    port,
)
dolly(
    "Opposite rail",
    42,
    3.5,
    [
        (89, (7.57, 12.16, -3.65), (3.62, 8.94, -1.81), (3.7, 9.25, -1.75)),
        (144, (7.38, 11.98, -3.09), (3.63, 8.67, -1.77), (3.73, 8.68, -1.77)),
    ],
)
dolly(
    "Port guide",
    49,
    2.8,
    [
        (145, (1.89, -1.91, 0.99), (0.53, -0.035, 0.71), (0.49, -0.16, 0.5)),
        (216, (1.31, -1.68, 0.77), (0.49, -0.045, 0.65), (0.49, -0.09, 0.64)),
    ],
    port,
)
dolly(
    "Starboard guide",
    64,
    2.2,
    [
        (217, (3.34, 10.85, -0.5), (3.953, 8.42, -1.18), (4, 8.46, -1.16)),
    ],
)
render("approach", 252)
