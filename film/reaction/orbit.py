"""Fresh Cycles exterior over cratered highlands. Hull units m, ground 10 m per km."""

from pathlib import Path
import sys
import numpy as np
from math import sin, cos, tau, radians

sys.path.insert(0, str(Path(__file__).parent))
from set8 import stage, OUT
from stage import scene, solid, paint, render, obj, wire, tube, X, camera, key, light, bpy

stage.OUT = OUT
assert stage.args.keep
scene.timeline_markers.clear()
terrain = next(o for o in scene.objects if o.name.startswith("Moon"))
rng = np.random.default_rng(907)
nx, ny = 2401, 1251
x, y = np.linspace(-960, 960, nx), np.linspace(-164, 836, ny)
z = np.zeros((ny, nx))
for n, amp in [(22, 0.61), (47, 0.35), (94, 0.204), (210, 0.127), (465, 0.076), (1160, 0.047)]:
    heights = rng.normal(0, amp, (n, n * 2))
    rows = np.array([np.interp(x, np.linspace(x[0], x[-1], n * 2), row) for row in heights])
    z += np.array([np.interp(y, np.linspace(y[0], y[-1], n), col) for col in rows.T]).T
for count, lo, hi in [(75, 21, 59), (1680, 4.2, 18), (17400, 0.95, 4.2)]:
    for i in range(count):
        a, b, r = rng.uniform((-870, -90, lo), (870, 760, hi))
        if i == 0 and lo == 21:
            a, b, r = 72, 253, 42
        xs, ys = [slice(*v.searchsorted([p - 1.6 * r, p + 1.6 * r])) for p, v in [(a, x), (b, y)]]
        d = np.hypot((x[xs] - a) / r, (y[ys, None] - b) / r)
        z[ys, xs] += r * (
            -0.133 * np.maximum(0, 1 - d * d)
            + 0.046 * np.exp(-(((d - 1) / 0.117) ** 2))
            + (0.053 * np.exp(-((d / 0.21) ** 2)) if r > 13 else 0)
        )
xx, yy = np.meshgrid(x, y)
zz = np.sqrt((1737.4 + z) ** 2 - xx**2 - yy**2) - 1837.4
mesh = bpy.data.meshes.new("Southern highlands")
mesh.vertices.add(nx * ny)
mesh.vertices.foreach_set("co", (10 * np.stack([xx, yy, zz], axis=2)).astype("f").ravel())
idx = np.arange(nx * ny, dtype="i").reshape(ny, nx)[:-1, :-1].ravel()
mesh.loops.add(4 * len(idx))
mesh.loops.foreach_set("vertex_index", np.stack([idx, idx + 1, idx + nx + 1, idx + nx], axis=1).ravel())
mesh.polygons.add(len(idx))
mesh.polygons.foreach_set("loop_start", 4 * np.arange(len(idx), dtype="i"))
mesh.polygons.foreach_set("use_smooth", np.ones(len(idx), bool))
mesh.update()
mat = terrain.data.materials[0].copy()
for node in mat.node_tree.nodes:
    if node.type == "TEX_NOISE":
        node.inputs["Scale"].default_value = 0.019
    elif node.type == "BUMP":
        node.inputs["Distance"].default_value = 3.4
mesh.materials.append(mat)
terrain.data = mesh
terrain.animation_data_clear()
for f in range(1, 85):
    key(terrain, f, location=(50 + 273.2 * (f - 42) / 24, 0, 0))
for o in scene.objects:
    if o.type == "LIGHT" and o.data.type == "SUN" and o.data.energy > 1:
        o.rotation_euler = stage.Vector((-0.98, 0.12, -0.116)).to_track_quat("-Z", "Y").to_euler()
        o.data.energy = 5.75
# Seams in the blankets, harnesses and latches on the exposed side of the tanks.
ti = paint("Inconel", (0.42, 0.43, 0.45), 0.77, 0.31, 12)
dark = paint("Thermal joints", (0.043, 0.047, 0.058), 0.52, 0.38, 26)
foil = paint("MLI", (0.48, 0.174, 0.036), 0.72, 0.24, 39)
white = paint("Work lights", (0.69, 0.85, 1), glow=3.2)
for i in range(12):
    a = radians(30 * i - 15)
    rail = obj("Service rail", None, (0, 0, 0), rot=(a, 0, 0))
    for start in [41.1, 61.3]:
        for offset in [2.4, 6.45, 13.61, 17.1]:
            x0 = start + offset
            path = [(x0, 6.57 + 1.584 * cos(phi), 1.584 * sin(phi)) for phi in np.linspace(0, tau, 49)]
            wire(rail, dark, [path], 0.071)
            solid(rail, ti, (x0, 8.158, 0), (0.39, 0.119, 0.45), 0.025)
        for k in (-1, 1):
            tube(rail, foil, (start + 9.87, 8.103, k * 0.39), 0.045, 15.28, X, 12)
        solid(rail, white, (start + 2.55, 8.209, 0), (0.19, 0.109, 0.19))
    for x0 in [8, 12, 16, 19, 39.6, 81.4]:
        solid(rail, ti, (x0, 4.3, 0), (0.39, 0.13, 1.51), 0.052)
        solid(rail, white, (x0, 4.39, 0), (0.16, 0.06, 0.32))
    wire(rail, foil, [[(1.1, 6.15, 0), (4, 5.98, 0), (11, 4.35, 0), (19, 4.44, 0)]], 0.063)
for r in [7.73, 8.8, 9.52]:
    wire(None, ti, [[(0.205, r * cos(a), r * sin(a)) for a in np.linspace(0, tau, 161)]], 0.046)
light("Shield fill", (-15, -10, 5), (0, 0, 0), 450, (0.5, 0.72, 1), 13)
cam = camera(1, "Night limb", (6, -156, 31), (54, 0, -6.7), 34, 11)
cam.data.clip_end = 35000
cam.data.dof.use_dof = False
cam.rotation_euler.rotate_axis("Z", -0.074)
scene.render.resolution_percentage = 100
scene.render.use_motion_blur = False
scene.render.film_transparent = True
scene.render.image_settings.color_mode = "RGBA"
scene.world.color = (0, 0, 0)
scene.cycles.use_animated_seed = False
render("orbit", 84)
