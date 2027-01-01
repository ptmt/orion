"""B1: build a recessed overhead panel, time the care log, then look back from the bunk."""

from math import pi
from mathutils import Matrix
from shoot import s, lamp, cam, paint, text, solid, light, key
from stage import tube


def overhead():
    # Normal of the lower face is -Z. Head at -X, feet at +X.
    base = paint("Task light enclosure", (0.07, 0.103, 0.136), 0.55, 0.29, 130)
    edge = paint("Bead blasted lip", (0.31, 0.41, 0.49), 0.72, 0.29, 160)
    black = paint("Silicone gasket", (0.005, 0.009, 0.013), 0.18, 0.5)
    pearl = paint("Diffused luminaire", (0.72, 0.86, 1), glow=3.4)
    warm = paint("Night guide", (1, 0.34, 0.075), glow=2.3)
    ink = paint("Laser etch", (0.73, 0.84, 0.9), glow=0.34)
    # Back of the fitting abuts the underside of the upper berth at Z=1.535.
    pos = (-2.44, 3.148, 1.52)
    solid(None, base, pos, (0.245, 0.634, 0.03), 0.009)
    solid(None, black, (-2.44, 3.148, 1.506), (0.225, 0.598, 0.009), 0.004)
    solid(None, edge, (-2.44, 3.148, 1.503), (0.215, 0.585, 0.011), 0.005)
    solid(None, base, (-2.44, 3.148, 1.497), (0.207, 0.577, 0.008), 0.003)

    # Local x points to screen right and local y points toward her head.
    def xyz(u, v, d):
        return (-2.44 - v, 3.148 - u, 1.493 - d)

    def plate(m, u, v, w, h, d=0.001, depth=0.003):
        return solid(None, m, xyz(u, v, d), (h, w, depth), min(0.001, h / 4))

    def legend(m, u, v, msg, size):
        return text(None, m, xyz(u, v, 0.0035), msg, size, (pi, 0, -pi / 2))

    plate(black, 0, 0.048, 0.518, 0.062)
    plate(pearl, 0, 0.048, 0.502, 0.041, 0.0025)
    for j in range(13):
        plate(edge, 0.04 * (j - 6), 0.048, 0.0012, 0.047, 0.004)
    plate(black, -0.091, -0.042, 0.305, 0.078)
    legend(ink, -0.181, -0.041, "B1", 0.049)
    plate(warm, -0.122, -0.04, 0.002, 0.048, 0.003)
    legend(ink, -0.034, -0.025, "MED BAY", 0.017)
    legend(ink, -0.036, -0.055, "DECK  4", 0.012)
    for j in range(20):
        plate(black, 0.086 + j * 0.008, -0.042, 0.003, 0.043)
    for u in (-0.268, 0.268):
        for v in (0.084, -0.084):
            tube(None, black, xyz(u, v, 0.0008), 0.006, 0.002, n=20)
            tube(None, edge, xyz(u, v, 0.002), 0.004, 0.003, n=6)
    for sign in (-1, 1):
        for j in range(3):
            solid(
                None,
                base,
                (-2.44 + sign * (0.155 + 0.033 * j), 3.148, 1.528),
                (0.016, 0.65, 0.014),
                0.003,
            )
    light(
        "B1 strip return",
        (-2.69, 3.18, 1.285),
        (-2.45, 3.15, 1.5),
        1.25,
        (0.38, 0.68, 1),
        0.29,
        0.04,
    )
    light(
        "B1 guide return",
        (-2.28, 2.88, 1.33),
        (-2.34, 3, 1.5),
        0.44,
        (1, 0.39, 0.118),
        0.115,
        0.032,
    )


def log():
    # The display changes on week boundaries. The same 22 cells count inclusive dates.
    parent = s.objects["D4 | face"]
    cells = sorted(
        [
            o
            for o in s.objects
            if o.parent == parent
            and o.type == "MESH"
            and o.animation_data
            and abs(o.location.z + 0.106) < 0.001
        ],
        key=lambda o: o.location.x,
    )
    dates = sorted(
        [o for o in s.objects if o.type == "FONT" and o.data.body.startswith("1,")],
        key=lambda o: o.data.body,
    )
    assert len(cells) == len(dates) == 22

    def visible(o, a, b):
        o.animation_data_clear()
        for f, hidden in [(a - 1, True), (a, False), (b, False), (b + 1, True)]:
            key(o, f, hide_render=hidden)

    starts = [1, 56, 71, 87]
    for i, day in enumerate(dates):
        day.animation_data_clear()
        day.hide_render = True
        if not i % 7:
            visible(day, starts[i // 7], (starts + [260])[i // 7 + 1] - 1)
        visible(cells[i], starts[(i + 6) // 7], 259)


def bedside():
    s.render.resolution_x, s.render.resolution_y = 1200, 500
    overhead()
    # Protective sleeve interface, with a retained connector entering the port.
    rim = paint("B1 coupling", (0.1, 0.17, 0.22), 0.64, 0.25)
    seal = paint("Lock tab", (0.95, 0.31, 0.05), 0.41, 0.4)
    # The upper plate is flat but the sleeve tapers at the wrist. Seat the
    # port in a soft boot and tie the edge of the boot to the existing cuff.
    skirt = paint("Port boot", (0.046, 0.076, 0.091), 0.12, 0.53, 220)
    solid(None, skirt, (-1.902, 2.842, 0.86), (0.074, 0.069, 0.033), 0.007)
    solid(None, skirt, (-1.864, 2.843, 0.852), (0.034, 0.068, 0.031), 0.006)
    solid(None, rim, (-1.902, 2.837, 0.872), (0.075, 0.067, 0.005), 0.002)
    for sign in (-1, 1):
        solid(None, rim, (-1.902 + sign * 0.026, 2.837, 0.895), (0.007, 0.052, 0.006), 0.002)
        solid(None, seal, (-1.902 + sign * 0.026, 2.821, 0.898), (0.005, 0.009, 0.002), 0.0004)
    # Match the outlet to the last, straight part of the 6 mm OD line.
    end = s.objects["Sealed delivery line"].data.splines[0].points
    end[-2].co = (-1.902, 2.766, 0.897, 1)
    end[-1].co = (-1.902, 2.818, 0.897, 1)
    tube(None, rim, (-1.902, 2.81, 0.897), 0.005, 0.022, (pi / 2, 0, 0), 24, 0.0004)
    for i in range(3):
        tube(
            None,
            seal if i == 2 else rim,
            (-1.902, 2.803 + i * 0.005, 0.897),
            0.006,
            0.002,
            (pi / 2, 0, 0),
            24,
            0.0004,
        )

    log()
    lamp("Cool instrument spill", 4)
    lamp("Aisle", 2.4)
    lamp("Reading strip", 0.64)
    lamp("Return from bed", 0.35)
    lamp("Line monitor", 0.39)
    lamp("Circadian strip", [(1, 0.17), (98, 0.17), (130, 0.85), (165, 3), (211, 3)])
    light("Rail edge", (-2.31, 3.42, 1.26), (-2.02, 2.8, 0.93), 2.3, (0.38, 0.72, 1), 0.42, 0.045)
    # Oblique shot past the pump to the unconscious crew member. The original
    # delivery insert follows this, then three weekly jumps on the log.
    cam(
        "At the rail",
        37,
        2.9,
        (1, (-1.11, 2.155, 1.14), (-1.89, 2.827, 1.049), (-2.26, 3.02, 1.02)),
        (19, (-1.23, 2.109, 1.127), (-1.91, 2.807, 1.048), (-2.17, 3.006, 1.01)),
        (39, (-1.38, 2.046, 1.1), (-1.848, 2.69, 1.098), (-1.723, 2.537, 1.13)),
    )
    cam(
        "Weeks",
        46,
        6.3,
        (40, (-0.265, 1.37, 1.437), (-0.035, 2.55, 1.49), (0, 2.55, 1.46)),
        (108, (-0.044, 1.573, 1.46), (0, 2.55, 1.488), (0.075, 2.55, 1.46)),
    )
    cam(
        "Return to B1",
        47,
        4.4,
        (109, (-2.376, 2.265, 1.15), (-2.025, 2.728, 0.933), (-1.997, 2.573, 0.959)),
        (133, (-2.284, 2.257, 1.084), (-1.99, 2.78, 0.93), (-1.986, 2.69, 0.901)),
        (153, (-2.205, 2.255, 1.062), (-1.953, 2.817, 0.903), (-1.902, 2.825, 0.90)),
        (165, (-2.184, 2.255, 1.054), (-1.944, 2.823, 0.898), (-1.902, 2.833, 0.90)),
    )
    # Roll is fixed relative to the pillow; no pole flip near the zenith.
    pov = cam("Mara sees light", 28, 1.4, (166, (-2.556, 3.148, 1.136), (-2.5, 3.15, 1.48)))
    for f, theta, roll, focus in [
        (166, 0.125, -0.065, 0.128),
        (179, 0.162, -0.06, 0.169),
        (195, 0.304, -0.032, 0.381),
        (203, 0.317, -0.02, 0.377),
        (211, 0.318, -0.019, 0.377),
    ]:
        rotation = (
            Matrix.Rotation(theta, 3, "Y")
            @ Matrix.Rotation(-pi / 2 + roll, 3, "Z")
            @ Matrix.Rotation(pi, 3, "X")
        )
        key(pov, f, rotation_quaternion=rotation.to_quaternion())
        key(pov.data.dof, f, focus_distance=focus)
    return "bedside", 211
