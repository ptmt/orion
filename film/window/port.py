"""Observation port hardware and practical lights shared by the station views."""

from math import sin, cos, tau
from mathutils import Vector
import bpy
import stage
from stage import paint, solid, tube, light, obj


def build_port(origin, angle, axis, distance, offset):
    port = obj(
        "Observation port",
        None,
        origin + axis * distance + Vector((offset, 0, 0)),
        rot=(angle, 0, 0),
    )
    seal = paint("Graphite seal", (0.016, 0.019, 0.023), 0.14, 0.5)
    alloy = paint("Brushed aluminium", (0.29, 0.32, 0.34), 0.78, 0.35, 360)
    liner = paint("Cabin lining", (0.32, 0.295, 0.24), 0.32, 0.52, 200)
    bronze = paint("Retaining band", (0.38, 0.143, 0.035), 0.67, 0.31)
    dark = paint("Anodised rim", (0.065, 0.074, 0.084), 0.64, 0.43, 315)

    def band(mat, inside, outside, y, depth, bevel):
        vertices, faces = [], []
        for i in range(192):
            a = i * tau / 192
            for radius, offset in [(inside, 0), (outside, 0), (outside, depth), (inside, depth)]:
                vertices.append((radius * cos(a), y + offset, radius * sin(a)))
            for j in range(4):
                k = (j + 1) % 4
                faces.append((4 * i + j, (4 * i + 4 + j) % 768, (4 * i + 4 + k) % 768, 4 * i + k))
        mesh = bpy.data.meshes.new(mat.name)
        mesh.from_pydata(vertices, [], [face[::-1] for face in faces])
        mesh.materials.append(mat)
        mesh.update()
        body = obj(mat.name, mesh, (0, 0, 0), port)
        edge = body.modifiers.new("Machined edge", "BEVEL")
        edge.width, edge.segments = bevel, 3

    band(liner, 0.316, 0.86, -0.079, 0.102, 0.006)
    band(dark, 0.257, 0.326, -0.087, 0.076, 0.003)
    band(alloy, 0.254, 0.262, -0.089, 0.063, 0.001)
    band(bronze, 0.309, 0.312, -0.089, 0.005, 0.0006)
    band(seal, 0.246, 0.259, -0.032, 0.046, 0.003)
    band(alloy, 0.244, 0.255, 0.010, 0.025, 0.001)
    band(seal, 0.239, 0.256, 0.034, 0.012, 0.002)
    for i in range(36):
        a = tau * (i + 0.5) / 36
        for radius, y, mat, n in [
            (0.016, -0.087, seal, 32),
            (0.011, -0.09, alloy, 32),
            (0.006, -0.094, seal, 6),
        ]:
            tube(port, mat, (0.284 * cos(a), y, 0.284 * sin(a)), radius, 0.008, stage.Y, n, 0.0008)
        if i % 6 == 2:
            for j in range(3):
                b = a + 0.028 * (j - 1)
                solid(
                    port,
                    bronze,
                    (0.338 * cos(b), -0.08, 0.338 * sin(b)),
                    (0.022, 0.003, 0.005),
                    0.0005,
                    (0, -b, 0),
                )

    light(
        "Reading lamp",
        origin + Vector((-0.51, 0.12, 0.48)),
        port.location,
        6,
        (1, 0.49, 0.19),
        0.28,
        0.09,
    )
    light(
        "Console",
        origin + Vector((0.44, 0.27, -0.19)),
        port.location,
        2.5,
        (0.28, 0.58, 1),
        0.32,
        0.05,
    )
    light("Skylight", origin + axis * 0.96, port.location, 0.35, (0.62, 0.77, 1), 0.5)
