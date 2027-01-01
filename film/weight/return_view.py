"""Return to the Cut 22 wide angle with the desk in its settled state."""

from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "inserts")]
import stage
from stage import scene
from drop import LENGTH

stage.OUT = stage.ROOT / "renders/voyage23"
scene.frame_set(LENGTH)
# Retain the completed acceleration readout, final prop transforms and lamp.
# Only the pre-existing deck animation continues through the return.
for o in scene.objects:
    if o.type in {"MESH", "FONT"} and abs(o.location.y + 3.584) < 0.0001 and o.animation_data:
        scale = o.scale.copy()
        o.animation_data_clear()
        o.scale = scale
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:
                        pt.co_ui.x -= LENGTH + 1
                    curve.update()
scene.timeline_markers.clear()
scene.camera = bpy.data.objects["Earth above the desks"]
scene.render.use_motion_blur = False
scene.render.resolution_x, scene.render.resolution_y = 960, 400
stage.render("returning", 60)
