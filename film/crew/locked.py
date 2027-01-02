"""Reshoot the curved interiors on separate fixed lenses. Retain the actors' timing."""

from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cast"))
from look import setup, R

# Half-open cut points in the source timeline, then the frame with the desired composition.
UNITS = {
    "torque": ("voyage26/driver", [(1, 46, 9), (46, 85, 78)]),
    "watch": ("voyage25/watch", [(1, 72, 5), (72, 133, 126)]),
    "console": ("voyage25/console", [(384, 433, 397), (433, 481, 469)]),
}


def shoot(name):
    src, angles = UNITS[name]
    bpy.ops.wm.open_mainfile(filepath=str(R / (src + ".blend")), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    setup(s)
    s.cycles.samples = 4
    s.render.resolution_percentage = 65
    s.render.use_motion_blur = False
    s.frame_set(angles[0][0])
    original = s.camera
    s.timeline_markers.clear()
    for start, end, mark in angles:
        s.frame_set(mark)
        data = original.data.copy()
        data.animation_data_clear()
        cam = bpy.data.objects.new(f"Fixed {mark}", data)
        s.collection.objects.link(cam)
        cam.matrix_world = original.matrix_world.copy()
        if name == "console" and mark == 469:
            # Keep the entire countdown and velocity row in the close view.
            data.lens *= 1.36
            data.shift_y += 0.064
        s.camera = cam
        for f in range(start, end):
            path = R / "voyage29" / name / f"{f-angles[0][0]:04d}.png"
            if path.exists():
                continue
            s.frame_set(f)
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)


for name in sys.argv[sys.argv.index("--") + 1 :]:
    shoot(name)
