"""Additional photography on the animated negatives. Run Blender with --keep."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/inserts"))
world = bpy.context.scene.world
if "--keep" not in sys.argv:
    raise RuntimeError("Open the source .blend and pass --keep")
import stage
from stage import scene, camera, aim, key, light, render

stage.OUT = ROOT / "renders/voyage10"
stage.OUT.mkdir(parents=True, exist_ok=True)
scene.world = world
scene.timeline_markers.clear()
scene.render.resolution_percentage = 100
scene.cycles.use_animated_seed = False


def dolly(name, lens, aperture, marks, parent=None):
    """Marks are frame, optical centre, target and subject in rig space."""
    f, p, look, _ = marks[0]
    cam = camera(f, name, p, look, lens, aperture, parent)
    for f, p, look, subject in marks:
        cam.location = p
        aim(cam, look)
        key(cam, f, location=p, rotation_euler=cam.rotation_euler.copy())
        key(
            cam.data.dof,
            f,
            focus_distance=(Vector(subject) - Vector(p)).dot((Vector(look) - Vector(p)).normalized()),
        )
    return cam


def dim(name, power):
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob.name.partition(".")[0] == name:
            ob.data.energy = power
