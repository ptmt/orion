"""Medical shelter. Four berths, closed metering cartridge and a care log."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from console import *

deck(4)
beds()
cast("refuge")
panel = monitor()
label(panel, "D4    /    EXPERIMENTAL CELL THERAPY", -0.31, 0.12, 0.019, blue)
label(panel, "BUS B", 0.31, 0.12, 0.024, mint, "RIGHT")
label(panel, "INTENSIVE CARE", -0.305, 0.047, 0.046)
label(panel, "BEDS   4 / 4", 0.298, 0.045, 0.024, mint, "RIGHT")
label(panel, "MISSION DAY", -0.302, -0.035, 0.03, blue)
for i in range(22):
    a = 148 + round(59 * i / 21)
    b = 148 + round(59 * (i + 1) / 21)
    active(
        label(panel, f"{1878+i:,}", 0.298, -0.035, 0.049, alert, "RIGHT"),
        1 if not i else a,
        263 if i == 21 else b - 1,
    )
    dash(panel, -0.292 + i * 0.0277, -0.106, 0.022, 0.034, grid)
    active(
        solid(panel, mint, (-0.292 + i * 0.0277, -0.042, -0.106), (0.022, 0.001, 0.034)),
        a if i else 1,
        263,
    )
# Contoured webbing around the pelvis and lower legs, anchored to the bed rails.
webbing = paint("Woven restraint", (0.092, 0.132, 0.18), 0.05, 0.69, 410)
for s in (-1, 1):
    for level in (0, 1.16):
        for centre, top in [(1.605, 0.974), (1.305, 0.889)]:
            v = []
            for j in range(39):
                t = -pi / 2 + pi * j / 38
                for d in (-0.046, 0.046):
                    v.append(
                        (
                            s * centre + d,
                            3.148 + 0.349 * sin(t),
                            level + 0.718 + (top - 0.718) * max(0, cos(t)) ** 0.37,
                        )
                    )
            mesh = bpy.data.meshes.new("Lap belt")
            mesh.from_pydata(v, [], [(i, i + 1, i + 3, i + 2) for i in range(0, len(v) - 2, 2)])
            mesh.materials.append(webbing)
            strap = obj("Restraint", mesh, (0, 0, 0))
            strap.modifiers.new("Binding", "SOLIDIFY").thickness = 0.004
            bevel(strap, 0.001)
            for y in (2.795, 3.50):
                solid(None, metal, (s * centre, y, 0.72 + level), (0.116, 0.039, 0.066), 0.006)
                solid(None, orange, (s * centre, y - 0.019, 0.72 + level), (0.086, 0.009, 0.029), 0.004)
        for x in (1.21, 2.52):
            tube(None, metal, (s * x, 2.697, level + 0.676), 0.015, 0.24)
        tube(None, metal, (s * 1.865, 2.697, level + 0.794), 0.017, 1.34, X, 32, 0.003)
        tube(None, navy, (s * 2.236, 2.697, level + 0.794), 0.021, 0.355, X, 48, 0.003)

# Clamp the pump to B1's rail. A motor advances a captured plunger. No free drop.
pump = obj("B1 | pump", None, (-1.715, 2.604, 1.155))
tube(pump, metal, (0.114, 0.088, -0.193), 0.013, 0.39)
solid(pump, navy, (0.114, 0.088, -0.36), (0.073, 0.061, 0.082), 0.009)
solid(pump, metal, (0.114, 0.054, -0.008), (0.087, 0.108, 0.09), 0.009)
solid(pump, white, (0, 0, 0), (0.333, 0.094, 0.174), 0.018)
solid(pump, navy, (0, -0.047, 0), (0.32, 0.032, 0.16), 0.011)
solid(pump, lcd, (-0.022, -0.064, 0.032), (0.235, 0.005, 0.069), 0.002)
label(pump, "B1    /    INFUSION", -0.124, 0.047, 0.013, blue, y=-0.068)
label(pump, "PUMP ACTIVE", -0.124, 0.021, 0.022, mint, y=-0.068)
for i in range(7):
    dashmat = mint if i < 3 else grid
    solid(pump, dashmat, (0.034 + 0.007 * i, -0.068, 0.027), (0.004, 0.002, 0.017), 0.0007)
for i in range(4):
    tube(pump, metal, (0.123, -0.065, 0.059 - 0.028 * i), 0.009, 0.008, Y, 32, 0.001)
    tube(pump, navy, (0.123, -0.07, 0.059 - 0.028 * i), 0.0068, 0.004, Y, 32, 0.0005)
for s in (-1, 1):
    for sign in (-1, 1):
        tube(pump, metal, (s * 0.15, -0.064, sign * 0.062), 0.004, 0.004, Y, 8, 0.001)
cartridge = paint("Cartridge window", (0.23, 0.37, 0.39), 0.38, 0.2)
tube(pump, rubber, (-0.022, -0.078, -0.034), 0.008, 0.241, X)
tube(pump, cartridge, (-0.05, -0.082, -0.034), 0.021, 0.148, X)
for i in range(20):
    solid(
        pump,
        white,
        (-0.106 + i * 0.006, -0.103, -0.031),
        (0.0008, 0.001, 0.011 if i % 5 == 0 else 0.006),
        0.0003,
    )
for x in (-0.123, 0.021):
    tube(pump, metal, (x, -0.082, -0.034), 0.024, 0.009, X, 48, 0.001)
# Show a small feed stroke during the B1 insert. No prescribed flow rate.
rod = tube(pump, metal, (0.061, -0.082, -0.034), 0.009, 0.075, X, 48)
solid(pump, navy, (0.096, -0.077, -0.034), (0.04, 0.063, 0.062), 0.006)
collar = solid(pump, orange, (0.08, -0.109, -0.034), (0.009, 0.006, 0.054), 0.002)
for part in (rod, collar):
    anchor = part.location.copy()
    for f, advance in [(83, 0), (103, 0), (106, 0.00008), (127, 0.00008), (130, 0.00016)]:
        key(part, f, location=anchor - Vector((advance, 0, 0)))
tube(pump, metal, (-0.14, -0.082, -0.034), 0.006, 0.032, X, 32)
hose = paint("Sealed delivery line", (0.37, 0.63, 0.71), 0.15, 0.33)
wire(
    None,
    hose,
    [
        [
            (-1.868, 2.522, 1.121),
            (-1.923, 2.522, 1.121),
            (-1.984, 2.53, 1.046),
            (-2.01, 2.585, 0.921),
            (-1.98, 2.71, 0.889),
            (-1.927, 2.788, 0.896),
            (-1.902, 2.837, 0.897),
        ]
    ],
    0.003,
)
solid(None, white, (-1.902, 2.837, 0.884), (0.072, 0.066, 0.022), 0.009)
solid(None, metal, (-1.902, 2.827, 0.897), (0.022, 0.039, 0.009), 0.004)
light("Pump display", (-1.69, 2.365, 1.294), pump.location, 0.63, (0.36, 0.8, 1), 0.17, 0.036)
sunrise = light(
    "Circadian strip", (-2.13, 2.51, 1.31), (-2.5, 3.13, 0.92), 0.02, (1, 0.58, 0.33), 0.24, 0.08
)
for f, p in [(1, 0.2), (204, 0.2), (263, 3.5)]:
    key(sunrise.data, f, energy=p)
light("Aisle", (-1, 1.83, 1.9), (-2.48, 3.04, 1.03), 7, (0.42, 0.55, 1), 0.46, 0.11)
light("Line monitor", (-1.85, 2.526, 1.022), (-1.898, 2.823, 0.869), 0.16, (0.32, 0.82, 1), 0.087, 0.022)
dolly(
    "Four berths",
    10.2,
    5,
    [
        (1, (0.18, 1.448, 1.42), (-0.08, 3.19, 1.39), (0, 2.66, 1.39)),
        (82, (-0.23, 1.498, 1.45), (-0.16, 3.16, 1.39), (-1.5, 3.1, 1.17)),
    ],
)
dolly(
    "Metering",
    51,
    3.8,
    [
        (83, (-2.07, 1.863, 1.246), (-1.811, 2.55, 1.13), (-1.715, 2.532, 1.154)),
        (147, (-1.879, 1.884, 1.125), (-1.756, 2.541, 1.149), (-1.761, 2.51, 1.138)),
    ],
)
dolly(
    "Care log",
    47,
    5.6,
    [
        (148, (-0.24, 1.37, 1.44), (-0.027, 2.56, 1.488), (0, 2.55, 1.44)),
        (216, (-0.012, 1.58, 1.46), (0, 2.56, 1.49), (0, 2.55, 1.48)),
    ],
)
dolly(
    "Morning watch",
    44,
    4.0,
    [
        (217, (-2.38, 2.163, 1.182), (-1.999, 2.817, 0.903), (-1.988, 2.61, 0.943)),
        (263, (-2.188, 2.26, 1.191), (-1.949, 2.829, 0.895), (-1.9, 2.837, 0.879)),
    ],
)
render("ward", 263)
