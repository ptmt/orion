"""Orthographic strip for the survey display. Terrain units are kilometres."""

import sys
from pathlib import Path
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from stage import scene, camera, paint, obj, render, bpy

# Extend the mesh well beyond the field so terrain shadows cross the crop.
rng = np.random.default_rng(907)
nx, ny = 2251, 1201
x, y = np.linspace(-270, 270, nx), np.linspace(-144, 144, ny)
height = np.zeros((ny, nx))
for n, amp in [
    (20, 0.4),
    (48, 0.21),
    (90, 0.116),
    (180, 0.057),
    (360, 0.028),
    (720, 0.012),
    (1100, 0.006),
]:
    nodes = rng.normal(0, amp, (n, 2 * n))
    rows = np.array([np.interp(x, np.linspace(-270, 270, 2 * n), row) for row in nodes])
    height += np.array([np.interp(y, np.linspace(-144, 144, n), col) for col in rows.T]).T
for count, lo, hi in [(45, 10, 26), (540, 2, 9), (6800, 0.36, 2.4)]:
    for i in range(count):
        a, b, r = rng.uniform((-236, -120, lo), (230, 120, hi))
        if i == 0 and lo == 10:
            a, b, r = 18, -18, 23
        xs, ys = [slice(*v.searchsorted([p - 1.6 * r, p + 1.6 * r])) for p, v in [(a, x), (b, y)]]
        d = np.hypot((x[xs] - a) / r, (y[ys, None] - b) / r)
        height[ys, xs] += r * (
            -0.136 * np.maximum(0, 1 - d * d)
            + 0.053 * np.exp(-(((d - 1) / 0.117) ** 2))
            + (0.082 * np.exp(-((d / 0.21) ** 2)) if r > 10 else 0)
        )
xx, yy = np.meshgrid(x, y)
zz = np.sqrt((1737.4 + height) ** 2 - xx**2 - yy**2) - 1737.4
mesh = bpy.data.meshes.new("Highlands")
mesh.vertices.add(nx * ny)
mesh.vertices.foreach_set("co", np.stack([xx, yy, zz], axis=2).astype("f").ravel())
idx = np.arange(nx * ny, dtype="i").reshape(ny, nx)[:-1, :-1].ravel()
mesh.loops.add(4 * len(idx))
mesh.loops.foreach_set("vertex_index", np.stack([idx, idx + 1, idx + nx + 1, idx + nx], axis=1).ravel())
mesh.polygons.add(len(idx))
mesh.polygons.foreach_set("loop_start", 4 * np.arange(len(idx), dtype="i"))
mesh.polygons.foreach_set("use_smooth", np.ones(len(idx), bool))
mesh.update()
mesh.materials.append(paint("Regolith", (0.31, 0.34, 0.41), 0, 0.95))
obj("Terminator", mesh, (0, 0, 0))
sun = bpy.data.lights.new("Low sun", "SUN")
sun.energy, sun.angle = 12, 0.0093
obj("Low sun", sun, (0, 0, 0), rot=Vector((1, -0.38, 0.001)).to_track_quat("Z", "Y").to_euler())
cam = camera(1, "Strip", (0, -172, 100), (0, 0, -3), 35, 8)
cam.data.type, cam.data.ortho_scale = "ORTHO", 360
cam.data.dof.use_dof = False
cam.data.clip_end = 600
scene.render.resolution_x, scene.render.resolution_y = 3600, 900
scene.render.use_motion_blur = False
scene.cycles.max_bounces = 0
scene.world.color = (0, 0, 0)
render("strip", 1)
