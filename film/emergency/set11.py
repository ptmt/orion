"""Cut 11. Coordinates in metres. Z points away from the deck."""

import sys
from pathlib import Path
from math import pi, tau, sin, cos
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/coverage"))
from rig import stage, scene, light, render, key
from stage import bpy, solid, tube, paint, wire, obj, text, X, Y

stage.OUT = ROOT / "renders/voyage11"
stage.OUT.mkdir(parents=True, exist_ok=True)
scene.render.resolution_x, scene.render.resolution_y = 1200, 500
scene.render.motion_blur_shutter = 0.36
scene.cycles.max_bounces = 2
scene.render.use_compositing = False


def clean():
    for o in list(scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene.world = bpy.data.worlds.new("Interior")
    scene.world.color = (0.003, 0.005, 0.008)
    scene.view_settings.exposure = -0.42


def smooth(a, b, f):
    u = min(1, max(0, (f - a) / (b - a)))
    return u * u * (3 - 2 * u)


def bevel(ob, width):
    mod = ob.modifiers.new("Edge break", "BEVEL")
    mod.width, mod.segments = width, 3
    return ob


def shell(name, mat, loops, parent=None, closed=True):
    n = len(loops[0])
    faces = []
    for j in range(len(loops) if closed else len(loops) - 1):
        a, b = j * n, (j + 1) % len(loops) * n
        for i in range(n):
            k = (i + 1) % n
            faces.append((a + i, a + k, b + k, b + i))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p for ring in loops for p in ring], [], faces)
    mesh.materials.append(mat)
    mesh.update()
    return obj(name, mesh, (0, 0, 0), parent)


def probe():
    for f in range(1, scene.frame_end + 1, 6):
        scene.frame_set(f)
        c = scene.camera
        mat = c.matrix_world
        direction = mat.to_3x3() @ Vector((0, 0, -1))
        hit, pt, _, _, thing, _ = scene.ray_cast(
            bpy.context.evaluated_depsgraph_get(), mat.translation, direction
        )
        print(
            f,
            c.name,
            tuple(round(q, 2) for q in direction),
            thing and thing.name,
            round((pt - mat.translation).length, 3),
        )


def dolly(name, lens, aperture, marks):
    """Choose adjacent quaternion representatives on the same hemisphere."""
    frame, p, at, _ = marks[0]
    cam = stage.camera(frame, name, p, at, lens, aperture)
    cam.rotation_mode = "QUATERNION"
    previous = None
    for f, p, at, focus in marks:
        direction = (Vector(at) - Vector(p)).normalized()
        rotation = direction.to_track_quat("-Z", "Y")
        if previous is not None and rotation.dot(previous) < 0:
            rotation.negate()
        key(cam, f, location=p, rotation_quaternion=rotation)
        key(cam.data.dof, f, focus_distance=direction.dot(Vector(focus) - Vector(p)))
        previous = rotation
    return cam
