"""Film finish for the native split-bay meshes. Never edit the measured source file."""

import bpy
from math import atan2, cos, sin, tau, pi, hypot
from mathutils import Vector
from .finishes import coat


def dress(scene, box, ring, radial, finish, emit, parts):
    m = bpy.data.materials
    black, metal, foil, slate, white, orange = [
        m[n]
        for n in (
            "Black oxide",
            "Turned aluminium",
            "Foil",
            "Graphite sectors",
            "Pale ceramic",
            "Vermilion",
        )
    ]
    tanks = [o for o in scene.objects if o.name.startswith("Working fluid ")]
    fins = [o for o in scene.objects if o.name.startswith("Radiator fin ")]
    front = scene.objects["Forward geometric screen"]
    aft = scene.objects["Aft geometric screen / optional reverse control"]
    assert len(tanks) == 24 and len(fins) == 8 and abs(front.dimensions.y - 17) < 0.001
    assert abs(aft.bound_box[0][0] - 115) < 0.001

    def assign(obj, mat):
        obj.data.materials.clear()
        obj.data.materials.append(mat)

    assign(front, black)
    assign(aft, slate)
    assign(scene.objects["H1 habitat external shell"], white)
    assign(scene.objects["Axial structure envelope"], black)
    for o in scene.objects:
        if o.name.startswith("Habitat bay datum"):
            assign(o, metal)

    def tube(mat, start, end, r):
        verts, faces = parts.setdefault(mat, ([], []))
        offset = len(verts)
        d = (end - start).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        for p in (start, end):
            for i in range(10):
                a = tau * i / 10
                verts.append(p + r * (u * cos(a) + v * sin(a)))
        for i in range(10):
            j = (i + 1) % 10
            faces.append((offset + i, offset + j, offset + j + 10, offset + i + 10))

    origin = Vector()
    # Extend the familiar tiled face to the full 17 m datum.
    ring(origin, metal, 0.11, 0.25, 7.99, 8.48, 144, 0.001)
    ring(origin, foil, -0.032, 0.04, 8.35, 8.43, 144)
    for j in range(48):
        a = tau * j / 48
        box(
            orange if j % 4 == 0 else black,
            radial(origin, -0.04, 8.19, a),
            (0.066, 0.24, 0.14),
            a,
        )
    # Forward truss around the original structural envelope.
    for j in range(8):
        a = tau * (j + 0.5) / 8
        for k in range(5):
            x = 0.48 + 2.06 * k
            tube(
                metal,
                radial(origin, x, 2.52, a),
                radial(origin, x + 2.06, 2.52, a + (-1) ** k * pi / 4),
                0.047,
            )
        tube(metal, radial(origin, 10.8, 2.52, a), radial(origin, 13, 1.27, a), 0.118)
        tube(metal, radial(origin, 10.8, 2.52, a), radial(origin, 16, 1.4, a), 0.09)
    for j in range(6):
        ring(origin, metal, 11.3 + j * 1.14, 0.17, 1.26, 1.42)
    emit("Forward screen / extension and truss")

    for name, color in [
        ("Cell A jacket", (0.29, 0.50, 0.53)),
        ("Cell B jacket", (0.13, 0.30, 0.39)),
    ]:
        finish(name, color)
        coat(name, color, 0.47, 0.33, 23, 0.002, 0.11, (0.16, 1, 1))
    # Every collar follows the centreline and radius of its own measured capsule.
    for ob in tanks:
        lo, hi = Vector(ob.bound_box[0]), Vector(ob.bound_box[6])
        axis = (lo + hi) * 0.5
        a = atan2(axis.z, axis.y)
        axis.x = 0
        radius = (hi.y - lo.y) * 0.5
        assign(ob, m["Cell A jacket" if ob.name.endswith("A") else "Cell B jacket"])
        for end in (lo.x + radius, hi.x - radius):
            ring(axis, black, end, 0.24, radius - 0.02, radius + 0.026, 48)
            ring(axis, foil, end, 0.125, radius + 0.022, radius + 0.046, 48)
        for j in range(1, 6):
            x = lo.x + radius + (hi.x - lo.x - 2 * radius) * j / 6
            ring(axis, metal, x, 0.105, radius - 0.01, radius + 0.022, 48)
            ring(axis, black, x + 0.075, 0.036, radius - 0.01, radius + 0.009, 48)
            box(black, radial(axis, x, radius, a), (0.39, 0.064, 0.24), a)
            if j in (1, 5):
                tube(
                    metal, radial(origin, x, 1.9, a), radial(axis, x, -radius, a), 0.17
                )
                box(orange, radial(axis, x, radius + 0.04, a), (0.22, 0.03, 0.13), a)
        for offset in (-0.12, 0.12):
            tube(
                metal,
                radial(axis, lo.x + radius, radius, a + offset),
                radial(axis, hi.x - radius, radius, a + offset),
                0.033,
            )
        if ob.name.endswith("A"):
            tube(
                foil,
                radial(axis, hi.x - 0.05, 0, a),
                radial(axis, hi.x + 0.45, 0, a),
                0.23,
            )
    emit("Cell saddles and split collars")

    close = scene.name == "Orion / flyby4"
    if close:
        graphite = (0.074, 0.095, 0.123)
        finish("Radiator laminate", graphite)
        coat("Radiator laminate", graphite, 0.35, 0.47, 46, 0.001, 0.1, (0.3, 1, 1))
    # Use the actual taper and azimuth of each blade.
    for ob in fins:
        assign(ob, m["Radiator laminate"] if close else slate)
        v = [p.co for p in ob.data.vertices]
        edge0 = (v[3] + v[7]) / 2
        edge1 = (v[2] + v[6]) / 2
        a = atan2(edge0.z, edge0.y)
        tube(metal, edge0, edge1, 0.073)
        for k in range(25):
            p = edge0.lerp(edge1, k / 24)
            r = hypot(p.y, p.z)
            box(
                metal,
                radial(origin, p.x, (r + 1.94) / 2, a),
                (0.037, r - 1.94, 0.087),
                a,
            )
            if close and k % 4 == 0:
                box(
                    metal,
                    radial(origin, p.x, (r + 1.94) / 2, a),
                    (0.115, r - 1.94, 0.118),
                    a,
                )
                for j in range(1, 9):
                    box(
                        black,
                        radial(origin, p.x, 2 + (r - 2) * j / 9, a),
                        (0.20, 0.15, 0.14),
                        a,
                    )
                box(orange, radial(origin, p.x, r - 0.27, a), (0.19, 0.28, 0.13), a)
        for k in range(1, 9):

            def line(p):
                return radial(origin, p.x, 2 + (hypot(p.y, p.z) - 2) * k / 9, a)

            tube(foil if k == 1 else black, line(edge0), line(edge1), 0.038)
        tube(
            foil,
            radial(origin, edge0.x, 1.97, a),
            radial(origin, edge1.x, 1.97, a),
            0.13,
        )
    emit("Radiator headers and seams")

    # Optional aft comparison disk, retained from the split-layout source.
    x = aft.bound_box[0][0]
    r = aft.dimensions.y / 2
    for j in range(12):
        a = tau * j / 12
        tube(
            metal,
            radial(origin, x - 4.8, 1.88, a),
            radial(origin, x, r - 0.75, a),
            0.125,
        )
        tube(metal, radial(origin, x - 2, 1.13, a), radial(origin, x, 4, a), 0.088)
        box(orange, radial(origin, x + 0.246, r - 0.33, a), (0.078, 0.55, 0.18), a)
    for i in range(11):
        ring(
            origin,
            [black, slate, metal][i % 3],
            x + 0.235,
            0.03,
            0.35 + i * 0.69,
            1.02 + i * 0.69,
            12 * (i + 1),
            0.0014,
        )
    for face in (x - 0.028, x + 0.249):
        ring(origin, foil, face, 0.06, r - 0.19, r - 0.074, 96)
        ring(origin, metal, face, 0.06, r - 0.71, r - 0.26, 96, 0.003)
    emit("Aft screen / comparison control")
    # Keep the blue fill broad enough for the full tank and fin sections.
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob.data.type == "AREA" and ob.data.energy == 0:
            ob.location = (137, -52, -36)
            ob.rotation_euler = (
                (Vector((94, 0, 0)) - ob.location).to_track_quat("-Z", "Y").to_euler()
            )
            ob.data.size = 114
            ob.data.energy = 72000
            ob.data.color = (0.5, 0.69, 1)
