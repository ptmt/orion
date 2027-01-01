"""One beat on the still-latched call after the hand has fallen away."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from set11 import *

# Evaluate the existing station at the end of the fall, including the indicator.
scene.frame_set(108)
for data in [
    *scene.objects,
    *bpy.data.shape_keys,
    *bpy.data.lights,
    *(m.node_tree for m in bpy.data.materials if m.node_tree),
]:
    if data.animation_data:
        data.animation_data_clear()
dolly(
    "Unanswered",
    45,
    3.8,
    [
        (1, (-2.39, 2.116, 0.934), (-2.603, 1.446, 1.192), (-2.625, 1.472, 1.147)),
        (27, (-2.439, 2.127, 0.946), (-2.613, 1.446, 1.195), (-2.625, 1.438, 1.28)),
    ],
)
render("hold", 27)
