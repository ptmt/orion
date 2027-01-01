"""D4 instruments. All lettering, shades and cover hardware are in the set."""

from deck import *

mint = paint("Phosphor", (0.1, 0.87, 0.72), glow=2.2)
blue = paint("Standby", (0.21, 0.48, 0.76), glow=1.5)
snow = paint("Readout", (0.72, 0.86, 1), glow=2)
alert = paint("Alert", (1, 0.215, 0.044), glow=2.4)
lcd = paint("Glass", (0.003, 0.009, 0.018), 0.29, 0.26, 0, 0.48)
grid = paint("Scale", (0.035, 0.117, 0.172), glow=0.84)


def active(ob, first, last):
    for f, hidden in ((first - 1, True), (first, False), (last, False), (last + 1, True)):
        key(ob, f, hide_render=hidden)
    return ob


def label(parent, msg, x, z, sz, mat=snow, align="LEFT", y=-0.041):
    l = text(parent, mat, (x, y, z), msg, sz)
    l.data.align_x = align
    l.data.space_character = 1.07
    return l


def dash(parent, x, z, w, h, mat=grid):
    return solid(parent, mat, (x, -0.040, z), (w, 0.001, h))


def monitor():
    root = obj("D4 | local panel", None, (0, 2.61, 1.51))
    solid(root, navy, (0, 0.014, 0), (0.786, 0.115, 0.424), 0.029)
    solid(root, metal, (0, -0.036, 0), (0.729, 0.012, 0.361), 0.004)
    solid(root, rubber, (0, -0.044, 0), (0.72, 0.009, 0.352), 0.003)
    solid(root, lcd, (0, -0.05, 0), (0.697, 0.004, 0.324), 0.002)
    ui = obj("D4 | face", None, (0, -0.014, 0), root)
    for s in (-1, 1):
        for t in (-1, 1):
            tube(root, metal, (s * 0.365, -0.044, t * 0.181), 0.008, 0.008, Y, 32, 0.0007)
            tube(root, rubber, (s * 0.365, -0.049, t * 0.181), 0.0035, 0.002, Y, 6)
            tube(root, metal, (s * 0.42, 0.008, t * 0.086), 0.014, 0.082, X, 32, 0.001)
        tube(root, metal, (s * 0.46, 0.01, -0.02), 0.019, 2.70)
        for t in range(9):
            solid(root, rubber, (s * 0.375, -0.044, 0.009 + t * 0.011), (0.015, 0.004, 0.006), 0.001)
        for t in range(3):
            solid(root, navy, (s * 0.375, -0.05, -0.104 + t * 0.037), (0.021, 0.017, 0.025), 0.003)
        for t in range(2):
            wire(
                root,
                orange if t else rubber,
                [
                    [
                        (0.31 * s, 0.036 + t * 0.019, -0.16),
                        (0.31 * s, 0.036 + t * 0.019, -0.28),
                        (0.46 * s, 0.036 + t * 0.019, -0.305),
                        (0.46 * s, 0.036 + t * 0.019, -0.42),
                        (0.46 * s, 0.036 + t * 0.019, -1.47),
                    ]
                ],
                0.007 + t * 0.001,
            )
    for t, mat in enumerate([mint, blue, blue]):
        solid(root, mat, (-0.299 + 0.02 * t, -0.044, -0.187), (0.013, 0.005, 0.004), 0.001)
    label(root, "ORION    /    LOCAL", 0.31, -0.188, 0.014, printmat, "RIGHT", -0.046)
    dash(ui, 0, 0.094, 0.62, 0.0025)
    return ui


def beds():
    for s in [-1, 1]:
        for level in (0, 1.16):
            light(
                "Reading strip",
                (s * 1.94, 3.04, level + 1.268),
                (s * 2.35, 3.13, level + 0.87),
                1.3,
                (0.57, 0.77, 1),
                0.62,
                0.046,
            )
            light(
                "Return from bed",
                (s * 2.71, 2.66, level + 1.184),
                (s * 2.3, 3.12, level + 0.97),
                0.72,
                (1, 0.46, 0.21),
                0.12,
                0.28,
            )
    light("Cool instrument spill", (0, 2.46, 2.24), (0, 2.69, 1.4), 8, (0.49, 0.68, 1), 0.92, 0.075)
    light("Bedside uplight", (-0.55, 2.25, 0.95), (-0.1, 2.72, 1.36), 3.7, (0.56, 0.75, 1), 0.21, 0.19)
