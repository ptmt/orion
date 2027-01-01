"""Variable-pitch lunar ground centred on the station, all distances in metres."""

import numpy as np
import bpy
from math import sin, cos, tau
from stage9 import scene


def terrain(ground, material):
    rng = np.random.default_rng(349)
    nx, ny = 1199, 1101
    # Finest cells on the approach and at the skyline.
    a = np.linspace(-1, 1, nx)
    x = 13 * a + 248 * a**5
    b = np.linspace(0, 1, ny)
    y = -3 + 13 * b + 325 * b**3
    x, y = np.meshgrid(x, y)

    def noise(pitch):
        m = int(530 / pitch) + 5
        # A tiled gradient table is only indexed at the actual mesh vertices.
        table = rng.normal(size=(min(804, m), min(804, m))).astype("f")
        u = x / pitch + 100
        v = y / pitch + 100
        i, j = np.floor(u).astype("i"), np.floor(v).astype("i")
        u -= i
        v -= j
        u = u * u * (3 - 2 * u)
        v = v * v * (3 - 2 * v)
        i, j = (-i) % len(table), (-j) % len(table)
        return ((1 - u) * table[j, i] + u * table[j, i - 1]) * (1 - v) + v * (
            (1 - u) * table[j - 1, i] + u * table[j - 1, i - 1]
        )

    ridge = np.maximum(0, (y - 46) / 235)
    rock = (
        noise(25) * 0.038
        + noise(9) * 0.018
        + noise(3) * 0.008
        + noise(1.35) * 0.005
        + noise(0.63) * 0.0028
    )
    z = (
        ridge * (23 + 215 * rock)
        + 0.048 * noise(2.4)
        + 0.022 * noise(0.57)
        + 0.014 * noise(0.21)
        + 0.006 * noise(0.083)
    )
    z += np.clip((y - 15) / 27, 0, 1) * (0.46 * noise(6) + 0.19 * noise(1.6) + 0.086 * noise(0.39))
    # Shallow parallel tracks. Tread impressions separate towards the camera.
    for sign in (-1, 1):
        gap = x - sign * 0.86 + 1.5 * np.sin(y * 0.104) - 0.1 * y
        tracks = np.exp(-((gap / 0.199) ** 6))
        z -= np.exp(-((y / 26) ** 2)) * tracks * (0.024 + 0.016 * np.cos(44 * y + gap * 22 * sign))
    verts = np.stack([x, y, z], axis=2).astype("f").reshape(-1, 3)
    data = bpy.data.meshes.new("Rille and south ridge")
    data.vertices.add(len(verts))
    data.vertices.foreach_set("co", verts.ravel())
    indices = np.arange(nx * ny, dtype="i").reshape(ny, nx)[:-1, :-1].ravel()
    data.loops.add(4 * len(indices))
    data.loops.foreach_set(
        "vertex_index", np.stack([indices, indices + 1, indices + nx + 1, indices + nx], axis=1).ravel()
    )
    data.polygons.add(len(indices))
    data.polygons.foreach_set("loop_start", 4 * np.arange(len(indices), dtype="i"))
    data.polygons.foreach_set("use_smooth", np.ones(len(indices), bool))
    data.update()
    ground.data = data
    data.materials.append(material)
    stones = []
    faces = []
    for i in range(26800):
        a, b = rng.uniform([-22, 0.1], [22, 44])
        ix, iy = np.searchsorted(x[0], a), np.searchsorted(y[:, 0], b)
        c = z[iy, ix]
        r = 0.012 + 0.137 * rng.random() ** 4
        if abs(a) < 2.1:
            r *= 0.34
        idx = len(stones)
        for k in range(6):
            angle = tau * k / 6 + rng.uniform(-0.234, 0.23)
            w = r * rng.uniform(0.85, 1.53)
            stones.append((a + w * cos(angle), b + w * sin(angle), c - r * rng.uniform(0.19, 0.42)))
            stones.append(
                (
                    a + w * 0.63 * cos(angle + 0.16),
                    b + w * 0.63 * sin(angle + 0.16),
                    c + r * rng.uniform(0.27, 0.75),
                )
            )
            j = idx + 2 * k
            m = idx + 2 * ((k + 1) % 6)
            faces.extend([(j, m, m + 1, j + 1), (j + 1, m + 1, idx + 12)])
        stones.append((a - 0.34 * r, b + 0.26 * r, c + 0.84 * r))
    data = bpy.data.meshes.new("Apron gravel")
    data.from_pydata(stones, [], faces)
    data.materials.append(material)
    scene.objects["Ejecta"].data = data
