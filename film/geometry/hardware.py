"""Close-range fittings for the 16 m film shield and open spine."""

import math
from math import tau, pi, sin, cos
import bpy
from mathutils import Vector


def detail(box, ring, radial, lettering, finish, emit, parts, *, split=False):
    dark = finish("Black oxide", (0.012, 0.016, 0.019), 0.41, 0.4, 120)
    alloy = finish("Turned aluminium", (0.48, 0.5, 0.53), 0.85, 0.29, 95)
    enamel = finish("Safety ochre", (0.92, 0.26, 0.019), 0.27, 0.45, 55)
    white = finish("Printed ceramic", (0.78, 0.76, 0.66), 0.12, 0.51)
    for name in ("Low-temperature panel", "Low-temperature panel.001"):
        finish(name, (0.065, 0.104, 0.125), 0.63, 0.37, 11)
    finish("D / cool winding appearance", (0.45, 0.24, 0.085), 0.8, 0.34, 22)
    origin = Vector()
    # Coarse mottling, a fine surface normal, and varying specular spread.
    for name in (
        "Graphite sectors",
        "Pale ceramic",
        "Satin titanium",
        "Vermilion",
        "Thermal blankets",
    ):
        tree = bpy.data.materials[name].node_tree
        p = tree.nodes.get("Principled BSDF")
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 138
        noise.inputs["Detail"].default_value = 4
        coords = tree.nodes.new("ShaderNodeTexCoord")
        tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.48
        bump.inputs["Distance"].default_value = 0.00094
        tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        tree.links.new(bump.outputs["Normal"], p.inputs["Normal"])
        tree.links.new(noise.outputs["Fac"], p.inputs["Roughness"])

    def disc(m, x, y, z, r, h, sides):
        verts, faces = parts.setdefault(m, ([], []))
        start = len(verts)
        for t in (x, x - h):
            for i in range(sides):
                a = tau * i / sides
                verts.append((t, y + r * cos(a), z + r * sin(a)))
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((start + i, start + i + sides, start + j + sides, start + j))
        faces.append(tuple(reversed(range(start + sides, start + 2 * sides))))

    # Fasteners in the four outer rings where the lens passes within 1.3 m.
    for i in range(6, 10):
        count = 12 * (i + 1)
        for j in range(count):
            a = tau * (j + 0.5) / count
            for r in (0.625 + i * 0.69, 1.105 + i * 0.69):
                for da in (-0.013, 0.013):
                    y, z = r * cos(a + da), r * sin(a + da)
                    disc(dark, -0.423, y, z, 0.023, 0.004, 16)
                    disc(alloy, -0.427, y, z, 0.016, 0.005, 12)
                    disc(dark, -0.432, y, z, 0.007, 0.001, 6)
            if j % 5 == 1:
                box(
                    enamel,
                    radial(origin, -0.427, 0.69 + i * 0.69, a),
                    (0.004, 0.033, 0.17),
                    a,
                )
            if 2.67 < a < 3.36:
                # Local X reads along -Y and the printed face points down -X.
                lettering(
                    f"{i+1:02} / {j+1:03}",
                    radial(origin, -0.43, 0.86 + i * 0.69, a),
                    0.031,
                    white if i in (6, 8) else dark,
                    (pi / 2, 0, -pi / 2),
                )
    for ob in bpy.context.scene.objects:
        if ob.type == "FONT" and "/" in ob.name:
            ob.data.extrude = 0.0002
    for j in range(96):
        a = tau * j / 96
        y, z = 7.74 * cos(a), 7.74 * sin(a)
        disc(alloy, -0.49, y, z, 0.052, 0.016, 24)
        disc(dark, -0.506, y, z, 0.038, 0.019, 6)
        disc(alloy, -0.525, y, z, 0.021, 0.004, 16)
        disc(dark, -0.529, y, z, 0.012, 0.002, 6)
        for offset in (-0.017, 0.017):
            box(
                dark,
                radial(origin, -0.455, 7.77, a + offset),
                (0.019, 0.18, 0.039),
                a + offset,
            )
        if j % 8 == 0:
            for k in range(4):
                box(
                    white,
                    radial(origin, -0.504, 7.49 + 0.065 * k, a),
                    (0.005, 0.023, 0.157),
                    a,
                )
    emit("Shield / socket screws and registration marks")
    # Service trunks, lacing bands and union collars on the forward truss.
    for j in range(8):
        a = tau * (j + 0.5) / 8
        for da in (-0.048, 0.048):
            center = radial(origin, 0, 2.526, a + da)
            ring(center, alloy if da > 0 else dark, 5.72, 10.64, 0.001, 0.038, 12)
        for k in range(13):
            x = 0.65 + k * 0.845
            box(dark, radial(origin, x, 2.52, a), (0.068, 0.224, 0.36), a)
            box(
                enamel if k % 4 == 0 else alloy,
                radial(origin, x, 2.52, a),
                (0.032, 0.237, 0.37),
                a,
            )
    for x in (3.85, 7.55, 10.8):
        ring(origin, alloy, x, 0.12, 2.43, 2.56, 96)
    if split:
        emit("Truss / feeds")
        return
    for side in (-1, 1):
        for i in range(20):
            box(alloy, (11.7 + i * 0.336, side * 3.26, 0), (0.012, 0.021, 2.84))
        for z in (-1.39, 0, 1.39):
            box(alloy, (14.9, side * 3.26, z), (6.48, 0.022, 0.04))
    # Reinforce the long blade silhouette against unlit space.
    for i in range(8):
        a = math.radians(35 + i * 45)
        for k in range(16):
            t = (k + 0.5) / 16
            x = 40.5 + t * 25
            radius = 4.05 - 0.45 * t
            box(alloy, radial(origin, x, radius, a), (1.556, 0.061, 0.092), a)
            box(
                alloy,
                radial(origin, x - 0.78, (radius + 2) / 2, a),
                (0.027, radius - 2, 0.064),
                a,
            )
    emit("Truss / feeds and cold panel ribs")
