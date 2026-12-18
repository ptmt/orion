"""Full-size high bay set. Coordinates and all lengths in metres."""

import math
from math import sin, cos, tau, pi
from mathutils import Vector, Matrix
import bpy


def build(shot, box, ring, radial, label, light, finish, parts, emit):
    ground = shot not in ("orbit", "split")

    def mat(name):
        return bpy.data.materials[name]

    ivory, steel, ink, foil, orange, slate, silver = map(
        mat,
        [
            "Warm ceramic",
            "Satin titanium",
            "Carbon and cavity",
            "Foil",
            "Vermilion",
            "Graphite sectors",
            "Pale ceramic",
        ],
    )
    yellow = finish("Crane enamel", (0.87, 0.39, 0.025), 0.36, 0.41, 4)
    floor = finish("Burnished concrete", (0.18, 0.212, 0.234), 0.32, 0.26, 0.45)
    wall = finish("Zinc", (0.096, 0.14, 0.18), 0.52, 0.47, 1.8)
    fabric = finish("Thermal blankets", (0.57, 0.53, 0.45), 0.18, 0.54, 16)
    lamp = finish("Task lamps", (1, 0.52, 0.21), glow=14)
    sky = finish("Glazing", (0.52, 0.75, 1), glow=3.5)
    white = finish("Helmet", (0.84, 0.84, 0.79), 0.08)
    blue = finish("Navy twill", (0.028, 0.065, 0.114))
    skin = finish("Skin", (0.36, 0.17, 0.092))
    rubber = finish("Rubber", (0.012, 0.017, 0.024))

    # Arbitrary-axis turned parts. Profiles are distance fractions and radii.
    def lathe(m, p, q, profile, n=12):
        p, q = Vector(p), Vector(q)
        d = q - p
        u = d.orthogonal().normalized()
        v = d.normalized().cross(u)
        verts, faces = parts.setdefault(m, ([], []))
        start = len(verts)
        for t, r in profile:
            for i in range(n):
                a = tau * i / n
                verts.append(p + t * d + r * (cos(a) * u + sin(a) * v))
        for j in range(len(profile) - 1):
            k = start + j * n
            faces.extend(
                (k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i)
                for i in range(n)
            )
        faces.append(tuple(reversed(range(start, start + n))))
        end = len(verts) - n
        faces.append(tuple(range(end, end + n)))

    def rod(m, p, q, r, n=10):
        lathe(m, p, q, [(0, r), (1, r)], n)

    def cable(m, points, r=0.037):
        data = bpy.data.curves.new("Umbilical", "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = r
        data.bevel_resolution = 2
        path = data.splines.new("BEZIER")
        path.bezier_points.add(len(points) - 1)
        for b, p in zip(path.bezier_points, points):
            b.co = p
            b.handle_left_type = b.handle_right_type = "AUTO"
        ob = bpy.data.objects.new("Umbilical", data)
        bpy.context.scene.collection.objects.link(ob)
        data.materials.append(m)

    origin = Vector()
    if shot != "hangar":
        # Rotate the flight disc onto the assembly jig, tiled face upward.
        shield = Vector((0, 0, 0.94)) if ground else origin
        rotation = Matrix.Rotation(pi / 2 if ground else 0, 3, "Y")
        rod(ink, (-0.31, 0, 0), (0.38, 0, 0), 7.98, 144)
        for i in range(10):
            r = 0.53 + i * 0.69
            ring(
                origin,
                [slate, slate, silver, slate, steel][i % 5],
                -0.35,
                0.15,
                r,
                r + 0.672,
                12 * (i + 1),
                0.012 / r,
            )
        for r, w, m in [
            (0.42, 0.09, steel),
            (7.44, 0.07, foil),
            (7.54, 0.38, silver),
            (7.94, 0.06, steel),
        ]:
            ring(origin, m, -0.33, 0.24, r, r + w, 96, 0.001)
        for j in range(96):
            a = tau * j / 96
            box(
                orange if j % 8 == 0 else steel,
                radial(origin, 0.02, 7.963, a),
                (0.76, 0.074, 0.46),
                a,
            )
            box(ink, radial(origin, -0.47, 7.74, a), (0.055, 0.085, 0.085), a)
            if j % 8 == 0:
                box(orange, radial(origin, -0.46, 7.64, a), (0.07, 0.59, 0.22), a)
        for verts, _ in parts.values():
            for i, p in enumerate(verts):
                verts[i] = shield + rotation @ Vector(p)

        emit("Shield")
    if shot != "shield":
        # Six 3 m barrel bays between two 2 m tapered pressure heads.
        center = Vector((8, -1, 7.65)) if ground else Vector((29.5, 0, 0))

        def at(x, r=0, a=0):
            return radial(center, x, r, a)

        lathe(
            ink,
            at(-11),
            at(11),
            [
                (0, 1.6),
                (0.02, 3.45),
                (0.055, 5.12),
                (2 / 22, 5.94),
                (20 / 22, 5.94),
                (0.97, 4),
                (1, 1.6),
            ],
            128,
        )
        for end in (-1, 1):
            for i in range(5):
                x0 = 9 + 0.4 * i
                r0 = [5.99, 5.76, 5.36, 4.76, 3.82, 1.58][i]
                r1 = [5.76, 5.36, 4.76, 3.82, 1.58][i]
                lathe(
                    fabric if i % 2 else ivory,
                    at(end * x0),
                    at(end * (x0 + 0.398)),
                    [(0, r0), (1, r1)],
                    128,
                )
                ring(center, steel, end * x0, 0.052, r0 - 0.09, r0 + 0.022, 128)
            for j in range(24):
                a = tau * j / 24
                for i, (r0, r1) in enumerate(
                    zip([5.99, 5.76, 5.36, 4.76, 3.82], [5.76, 5.36, 4.76, 3.82, 1.58])
                ):
                    rod(
                        steel,
                        at(end * (9 + 0.4 * i), r0, a),
                        at(end * (9.4 + 0.4 * i), r1, a),
                        0.022,
                    )
                box(ink, at(end * 10.86, 2.67, a), (0.124, 0.31, 0.18), a)
        for i in range(6):
            x = -7.5 + i * 3
            ring(center, ivory if i != 4 else silver, x, 2.82, 5.91, 6, 48, 0.0024)
            for j in range(48):
                a = tau * j / 48
                for dx in (-1.24, 1.24):
                    box(steel, at(x + dx, 6, a), (0.112, 0.04, 0.16), a)
                if j % 6 == 0:
                    box(steel, at(x, 6, a), (1.96, 0.06, 0.49), a)
                    box(ink, at(x, 6.04, a), (1.79, 0.04, 0.36), a)
                    for k in range(14):
                        box(
                            wall,
                            at(x - 0.81 + 0.125 * k, 6.07, a),
                            (0.04, 0.04, 0.33),
                            a,
                        )
                if j % 6 == 2:
                    box(orange, at(x - 1, 6, a), (0.35, 0.03, 0.075), a)
            label(
                f"{i+1:02}", at(x, 6.04, pi + 0.392), 0.48, ink, (pi / 2 + 0.392, 0, 0)
            )
        for i in range(7):
            x = -9 + 3 * i
            ring(center, steel, x, 0.155, 5.84, 6.068, 128)
            ring(center, foil if i in (0, 6) else ink, x, 0.089, 6.04, 6.085, 128)
        for a in (pi - 0.55, pi + 0.59):
            for i in range(3):
                rod(
                    steel if i else foil,
                    at(-9, 6.14, a + i * 0.033),
                    at(9, 6.14, a + i * 0.033),
                    0.078,
                    16,
                )
            for i in range(19):
                box(ink, at(i - 9, 6.114, a + 0.033), (0.09, 0.29, 0.62), a + 0.033)
        box(ivory, at(0, 6.13, pi), (5.5, 0.15, 1.33))
        box(orange, at(-2.44, 6.22, pi), (0.33, 0.05, 1.33))
        label("ORION", at(0.22, 6.22, pi), 1.01, ink)
        # Recessed service doors, small handrails and tie-downs.
        for i in range(6):
            x = -7.5 + i * 3
            for j in range(4):
                a = pi * 0.5 * j + 0.26
                box(steel, at(x, 6.01, a), (1.21, 0.08, 0.67), a)
                box(ink, at(x, 6.06, a), (1.14, 0.04, 0.61), a)
                box(silver, at(x, 6.09, a), (1.09, 0.035, 0.56), a)
                box(ink, at(x + 0.34, 6.121, a), (0.14, 0.036, 0.25), a)
                for dx in (-0.98, 0.98):
                    for b in (-0.09, 0.09):
                        rod(steel, at(x + dx, 6, a + b), at(x + dx, 6.18, a + b), 0.03)
                    rod(
                        orange,
                        at(x + dx, 6.18, a - 0.09),
                        at(x + dx, 6.18, a + 0.09),
                        0.033,
                    )
        # A human-scale hatch and two concentric capture flanges.
        for x, r, m in [
            (-11, 1.72, steel),
            (-11.14, 1.5, ink),
            (-11.25, 1.28, foil),
            (-11.36, 1.16, steel),
            (-11.43, 0.97, ink),
            (-11.48, 0.88, silver),
        ]:
            rod(m, at(x + 0.14), at(x), r, 96)
        for j in range(32):
            a = tau * j / 32
            rod(steel, at(-11.12, 1.39, a), at(-11.21, 1.39, a), 0.055, 6)
        rod(steel, at(-11.47), at(-11.55), 0.45, 48)
        rod(ink, at(-11.54), at(-11.56), 0.35, 48)
        emit("Habitat")
    if not ground:
        for i in range(8):
            a = tau * i / 8 + pi / 8
            rod(
                steel, radial(origin, 0.33, 2.52, a), radial(origin, 11, 2.52, a), 0.098
            )
            rod(
                steel, radial(origin, 0.31, 6.9, a), radial(origin, 3.8, 2.52, a), 0.097
            )
            rod(steel, radial(origin, 16, 1.4, a), at(-10.2, 4.92, a), 0.085)
            rod(steel, at(10.2, 4.92, a), at(13.5, 1.55, a), 0.085)
        if shot == "split":
            return
        rod(ink, (10.9, 0, 0), (67.4, 0, 0), 0.78, 64)
        return

    # Individual articulated figures. Floor to hard hat is 1.80 m.
    def worker(x, y, z, heading, pose=0, suit=blue):
        def pt(u, v, h):
            return Vector(
                (
                    x + u * cos(heading) - v * sin(heading),
                    y + u * sin(heading) + v * cos(heading),
                    z + h,
                )
            )

        def body(m, a, b, profile):
            lathe(m, pt(*a), pt(*b), profile, 12)

        body(
            suit,
            (0, 0, 0.79),
            (0, 0, 1.48),
            [(0, 0.135), (0.16, 0.18), (0.37, 0.154), (0.82, 0.205), (1, 0.125)],
        )
        body(
            yellow if suit == blue else orange,
            (0, 0, 1),
            (0, 0, 1.44),
            [(0, 0.17), (0.65, 0.208), (0.89, 0.198), (1, 0.16)],
        )
        for h, r in [(1.08, 0.187), (1.17, 0.196)]:
            rod(white, pt(0, 0, h), pt(0, 0, h + 0.029), r)
        rod(skin, pt(0, 0, 1.44), pt(0, 0, 1.59), 0.078)
        body(
            skin,
            (0, 0.02, 1.49),
            (0, 0.02, 1.74),
            [(0, 0.056), (0.46, 0.106), (1, 0.085)],
        )
        rod(ink, pt(0, 0.084, 1.59), pt(0, 0.084, 1.635), 0.062)
        body(
            white,
            (0, 0, 1.66),
            (0, 0, 1.8),
            [(0, 0.122), (0.52, 0.118), (0.88, 0.082), (1, 0.045)],
        )
        rod(white, pt(0, 0.02, 1.66), pt(0, 0.02, 1.68), 0.143)
        for side in (-1, 1):
            u = 0.108 * side
            step = 0.16 * side if pose == 2 else 0.035 * side
            knee = (u, 0.045 + step * 0.48, 0.52)
            ankle = (u * 1.3, step, 0.115)
            body(suit, (u, 0, 0.93), knee, [(0, 0.109), (0.73, 0.09), (1, 0.085)])
            body(
                suit, knee, ankle, [(0, 0.088), (0.5, 0.081), (0.9, 0.073), (1, 0.084)]
            )
            rod(
                rubber,
                pt(ankle[0], step - 0.068, 0.077),
                pt(ankle[0], step + 0.16, 0.077),
                0.077,
                12,
            )
            elbow = (side * 0.247, 0.048, 1.098)
            hand = (side * 0.21, 0.122, 0.86)
            if pose == 1:
                elbow = (side * 0.26, 0.16, 1.16)
                hand = (side * 0.114, 0.38, 1.23)
            elif pose == 3 and side == 1:
                elbow = (0.28, 0.208, 1.525)
                hand = (0.25, 0.36, 1.744)
            elif pose == 2:
                hand = (side * 0.23, -step, 0.88)
            body(
                suit,
                (side * 0.183, 0, 1.378),
                elbow,
                [(0, 0.065), (0.26, 0.093), (1, 0.07)],
            )
            body(suit, elbow, hand, [(0, 0.071), (0.5, 0.068), (1, 0.047)])
            rod(rubber, pt(*hand), pt(hand[0], hand[1] + 0.045, hand[2] - 0.064), 0.052)
        if pose == 1:
            rod(ink, pt(-0.14, 0.381, 1.24), pt(0.14, 0.381, 1.24), 0.076)

    # Work stands and lifting equipment.
    def lift(x, y, h):
        box(wall, (x, y, 0.42), (3.3, 1.65, 0.53))
        for i in (-1, 1):
            for j in (-1, 1):
                rod(
                    ink,
                    (x + i * 1.22, y + j * 0.68, 0.29),
                    (x + i * 1.22, y + j * 0.9, 0.29),
                    0.29,
                    20,
                )
                rod(
                    steel,
                    (x + i * 1.22, y + j * 0.89, 0.29),
                    (x + i * 1.22, y + j * 0.91, 0.29),
                    0.146,
                )
                box(yellow, (x + i * 1.54, y + j * 0.76, h + 0.52), (0.07, 0.07, 1.06))
            for j in range(3):
                for sign in (-1, 1):
                    rod(
                        yellow,
                        (x - sign * 1.4, y + i * 0.61, 0.62 + j * (h - 0.72) / 3),
                        (x + sign * 1.4, y + i * 0.61, 0.62 + (j + 1) * (h - 0.72) / 3),
                        0.084,
                    )
            for k in (0.53, 1.04):
                box(yellow, (x, y + i * 0.76, h + k), (3.12, 0.06, 0.06))
                box(yellow, (x + i * 1.54, y, h + k), (0.06, 1.54, 0.06))
        box(yellow, (x, y, h - 0.108), (3.27, 1.66, 0.215))

    if shot == "hangar":
        for x in (0, 8, 16):
            box(yellow, (x, -1, 0.58), (1.32, 10, 0.63))
            for j in (-1, 1):
                box(ink, (x, -1 + j * 4.3, 0.16), (1.54, 1.25, 0.32))
                box(yellow, (x, -1 + j * 3.1, 1.65), (1.1, 0.95, 1.94))
                box(ink, (x, -1 + j * 3.1, 2.56), (1.15, 1.3, 0.28), j * 0.54)
                rod(yellow, (x, -1 + j * 4.6, 0.65), (x, -1 + j * 3.1, 2.36), 0.19)
        lift(-5.3, -1.05, 6.67)
        worker(-3.99, -1.46, 6.67, -1.24, 3, ivory)
        worker(-5.18, -0.98, 6.67, -1.95, 1)
        for i, (x, y, a, p) in enumerate(
            [
                (-17, -2, 0.1, 1),
                (-16, -1.8, 0.84, 0),
                (-8, -3.3, -1, 2),
                (-2, -6, -0.54, 3),
                (-1, -6, 0.43, 1),
                (3, -8.4, 0.15, 0),
                (4, -8.6, 0.74, 1),
                (9, -9, -0.84, 2),
                (14, -8, 0, 3),
                (18, -7, 0.6, 1),
            ]
        ):
            worker(x, y, 0, a, p, ivory if i % 3 == 0 else blue)
    else:
        # Two concentric sets of supports under the back plane at z = 0.56 m.
        for j in range(16):
            a = tau * j / 16
            for r in (3.4, 7.25):
                x, y = r * cos(a), r * sin(a)
                box(ink, (x, y, 0.07), (0.95, 0.95, 0.14))
                box(yellow, (x, y, 0.31), (0.73, 0.73, 0.34))
                box(rubber, (x, y, 0.52), (0.68, 0.68, 0.08))
            rod(
                yellow,
                (3.4 * cos(a), 3.4 * sin(a), 0.28),
                (7.25 * cos(a), 7.25 * sin(a), 0.28),
                0.13,
            )
        for i, a in enumerate(
            (0.1, 0.24, 1.3, 1.9, 2.48, 2.64, 3.35, 3.55, 4.35, 5.1, 5.23, 5.97)
        ):
            worker(
                8.43 * cos(a),
                8.43 * sin(a),
                0,
                a + pi / 2,
                i % 2,
                ivory if i % 3 == 0 else blue,
            )
        for a in (0, pi / 2, pi, 3 * pi / 2):
            x, y = 10.4 * cos(a), 10.4 * sin(a)
            cable(
                ink,
                [
                    (x, y, 0.5),
                    (x + 0.35, y + 0.5, 0.06),
                    (0.91 * x, 0.91 * y, 0.05),
                    (0.79 * x, 0.79 * y, 0.18),
                    (0.767 * x, 0.767 * y, 1.09),
                ],
            )
    lcd = finish("Test display", (0.025, 0.16, 0.28), glow=1.6)

    def cart(x, y):
        box(wall, (x, y, 0.72), (1.62, 0.88, 1.08))
        for i in (-1, 1):
            for j in (-1, 1):
                rod(
                    ink,
                    (x + i * 0.63, y + j * 0.39, 0.125),
                    (x + i * 0.63, y + j * 0.45, 0.125),
                    0.125,
                )
            box(steel, (x + 0.794 * i, y - 0.46, 0.71), (0.045, 0.07, 1.04))
        for k in range(4):
            box(ink, (x, y - 0.45, 0.38 + k * 0.225), (1.45, 0.042, 0.179))
            box(steel, (x, y - 0.49, 0.41 + k * 0.225), (0.53, 0.04, 0.027))
        box(yellow, (x, y, 1.29), (1.67, 0.9, 0.09))
        box(ink, (x, y, 1.62), (0.81, 0.17, 0.58))
        box(lcd, (x, y - 0.09, 1.62), (0.69, 0.018, 0.446))
        for i in range(5):
            box(
                sky if i != 2 else lamp,
                (x - 0.16, y - 0.104, 1.746 - i * 0.051),
                (0.23 - 0.025 * i, 0.01, 0.012),
            )
        for i in range(8):
            box(
                sky,
                (x + 0.03 + i * 0.034, y - 0.104, 1.58 + 0.04 * sin(i)),
                (0.016, 0.01, 0.117 + 0.08 * sin(i)),
            )

    if shot == "hangar":
        for x, y in [
            (-18, -4),
            (-10, 0),
            (-0.32, -4.8),
            (5.5, -8.46),
            (13, -8.3),
            (19, -9),
            (21, -9),
            (-21, -11),
            (-19, -11),
        ]:
            cart(x, y)
        for i, m in enumerate((orange, ink, ink)):
            cable(
                m,
                [
                    (12 + i * 0.19, -5.7, 3.66),
                    (12 + i * 0.19, -6.32, 1),
                    (11 + i * 0.19, -7.2, 0.06),
                    (10 + i * 0.19, -9, 0.056),
                    (11 + i * 0.27, -10, 0.06),
                    (13 + i * 0.17, -9.1, 0.06),
                    (13, -8.6, 0.53),
                ],
                0.05,
            )
        lights = [(-9, -4), (6, -10), (16, -9)]
    else:
        for x, y in [
            (-10.4, 0),
            (10.4, 0),
            (0, 10.4),
            (0, -10.4),
            (-10.4, 2.2),
            (9.8, -3),
        ]:
            cart(x, y)
        lights = [(-9, -3.5), (7, -6.8), (6, 7.4)]
    for x, y in lights:
        for i in (-1, 1):
            rod(ink, (x + i * 0.52, y, 0.03), (x, y, 1.38), 0.031)
        rod(ink, (x, y + 0.6, 0.025), (x, y, 1.38), 0.031)
        rod(steel, (x, y, 1.35), (x, y, 2.36), 0.035)
        box(yellow, (x, y, 2.36), (0.76, 0.19, 0.31))
        box(lamp, (x, y - 0.098, 2.36), (0.62, 0.018, 0.24))
        light("AREA", (x, y + 0.14, 2.36), (x, y + 3, 4), 170, (1, 0.55, 0.28), 0.75)
    emit("Assembly equipment and crew")
    # High bay. Repeating structural frames and clerestory lights.
    box(floor, (0, 0, -0.17), (130, 130, 0.34))
    box(wall, (0, 25, 14), (100, 0.5, 28))
    box(wall, (32, 0, 14), (0.5, 100, 28))
    box(ink, (0, 0, 27), (100, 100, 0.32))
    for j in range(-40, 33, 4):
        for h in (6, 12, 22):
            box(steel, (j, 24.45, h), (0.45, 0.64, 13))
            box(steel, (31.45, j, h), (0.64, 0.45, 13))
        for h in (4.3, 11.6, 20.5):
            box(sky, (j + 2, 24.51, h), (3.62, 0.1, 0.152))
            box(lamp, (31.52, j + 2, h), (0.1, 3.62, 0.152))
        for k in range(3):
            box(sky, (j + 2, 24.68, 15 + k * 1.41), (3.72, 0.09, 1.29))
            box(sky, (31.67, j + 2, 15 + k * 1.41), (0.09, 3.72, 1.29))
            box(ink, (j + 2, 24.58, 16.3), (0.068, 0.09, 4.2))
        box(steel, (j, 0, 24), (0.48, 60, 0.49))
        box(sky, (j, 0, 23.7), (0.2, 56, 0.115))
        for k in range(-24, 24, 4):
            rod(steel, (j, k, 24), (j, k + 2, 27), 0.098)
            rod(steel, (j, k + 2, 27), (j, k + 4, 24), 0.098)
        for h in (6, 12):
            box(yellow, (j, 22.94, h + 0.58), (0.046, 0.05, 1.16))
            box(yellow, (29.95, j, h + 0.58), (0.05, 0.046, 1.16))
    for h in (6, 12):
        box(ink, (0, 23.7, h), (80, 1.78, 0.32))
        box(ink, (30.7, 0, h), (1.78, 80, 0.32))
        for dh in (0.64, 1.14):
            box(yellow, (0, 22.94, h + dh), (80, 0.05, 0.05))
            box(yellow, (29.95, 0, h + dh), (0.05, 80, 0.05))
    for j in range(-36, 32, 4):
        box(ink, (j, 0, 0.001), (0.019, 84, 0.002))
        box(ink, (0, j, 0.001), (84, 0.019, 0.002))
    for y in (-10.9, -11.22, 10):
        box(yellow, (0, y, 0.004), (64, 0.116, 0.008))
    for i in range(-17, 18):
        box(ivory, (i * 1.5, -13, 0.004), (0.75, 0.075, 0.008))
    for y in (8, 11):
        box(yellow, (0, y, 19), (66, 0.78, 1.28))
        box(ink, (0, y, 18.3), (66, 1, 0.14))
        for j in range(-30, 31, 2):
            box(yellow, (j, y - 0.4, 20.21), (0.05, 0.05, 1.21))
        box(yellow, (0, y - 0.4, 20.79), (65, 0.05, 0.05))
    box(wall, (1, 9.5, 18.38), (4.5, 4, 0.9))
    for i in (-1, 1):
        for j in (-1, 1):
            rod(
                ink,
                (1 + i * 0.7, 9.5 + j * 0.33, 17.96),
                (1 + i * 0.22, 9.5 + j * 0.23, 13.43),
                0.036,
            )
    box(yellow, (1, 9.5, 13.12), (1.34, 0.86, 0.81))
    cable(
        steel,
        [(1, 9.5, 12.79), (1, 9.5, 12.32), (1.42, 9.5, 11.95), (1.82, 9.5, 12.37)],
        0.116,
    )
    light("AREA", (-16, -4, 23), (0, 0, 5), 18000, (0.7, 0.84, 1), 13)
    light("AREA", (12, 12, 22), (8, 0, 7), 28000, (0.58, 0.78, 1), 11)
    light("AREA", (-3, -19, 7), (4, 0, 5), 3400, (1, 0.68, 0.39), 9)
    light("AREA", (-24, 8, 12), (-7, 0, 4), 7600, (1, 0.86, 0.71), 6)
