"""Reproject the existing analytical exhaust on the new camera negatives."""

import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).parent))
from exposure import WORK, ROOT, WIDTH, HEIGHT, SCALE

sys.path[:0] = [str(ROOT / "film" / unit) for unit in ("departure", "voyage")]
from finish import project
from sets import source_path

for name in sys.argv[sys.argv.index("--") + 1 :]:
    if name in ("ignite", "alone", "scout_escort"):
        project(
            name,
            source=WORK,
            scene_path=source_path(name),
            output=WORK,
            first=49 if name == "ignite" else 1,
            size=(WIDTH * SCALE, HEIGHT * SCALE),
        )
    elif name == "flight":
        bpy.ops.wm.open_mainfile(
            filepath=str(ROOT / "renders/voyage17/flight.blend"), load_ui=False, use_scripts=False
        )
        from daylight import expose

        scene = bpy.context.scene
        for f in range(1, 203):
            scene.frame_set(f)
            expose(
                "flight",
                f,
                "exteriors/frames",
                "exteriors/graded",
                scene.camera.name,
                folder="",
                ship_x=scene.objects["Forward geometric screen"].matrix_world.translation.x,
            )
    else:
        raise ValueError(name)
