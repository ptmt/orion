"""One continuous performance at the shelter entrance, with a latching call plate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from deck import *

deck(4)
gate()
egress()
patient = cast("reach")
x, z = -2.625, 1.147
# The wall-mounted contact is on the interior side of the jamb.
solid(None, navy, (x, 1.284, 1.114), (0.17, 0.273, 0.523), 0.018)
solid(None, metal, (x, 1.42, 1.114), (0.157, 0.014, 0.497), 0.01)
solid(None, rubber, (x, 1.43, 1.114), (0.146, 0.011, 0.488), 0.007)


def legend(label, h, sz, mat):
    return text(None, mat, (x, 1.437, h), label, sz, (pi / 2, 0, pi))


legend("D4", 0.938, 0.043, printmat)
legend("CALL", 1.303, 0.041, printmat)
tube(None, metal, (x, 1.445, z), 0.064, 0.021, Y, 64, 0.003)
tube(None, navy, (x, 1.454, z), 0.058, 0.012, Y, 64, 0.002)
pad = tube(None, orange, (x, 1.47, z), 0.046, 0.027, Y, 64, 0.003)
status = paint("Acknowledged", (1, 0.12, 0.016), glow=5)
lamp = light("Call reflection", (x, 1.49, 1.246), (x, 1.55, 1.12), 0.075, (1, 0.16, 0.04), 0.1, 0.02)
bs = status.node_tree.nodes["Principled BSDF"]
for h in (1.253, 1.01):
    solid(None, status, (x, 1.439, h), (0.108, 0.009, 0.009), 0.002)
for s in (-1, 1):
    for h in (0.898, 1.338):
        tube(None, metal, (x + 0.058 * s, 1.439, h), 0.005, 0.009, Y, 6, 0.001)
for i, col in [(1, (1, 0.2, 0.034)), (43, (1, 0.2, 0.034)), (44, (0.12, 1, 0.62))]:
    for prop in ("Emission Color", "Base Color"):
        key(bs.inputs[prop], i, default_value=(*col, 1))
    key(lamp.data, i, color=col)
# Keep the solved fingers outside the face of the plate as they rise.
# Match the 6 mm switch travel to the hand, then let the spring return.
for shape in patient.data.shape_keys.key_blocks:
    i = 0 if shape.name == "Bind" else int(shape.name)
    points = np.empty(len(shape.data) * 3, dtype="f")
    shape.data.foreach_get("co", points)
    pts = points.reshape(-1, 3)
    r = np.hypot(pts[:, 0] - x, pts[:, 2] - z)
    mask = np.clip((0.23 - r) / 0.123, 0, 1) * np.clip((1.85 - pts[:, 1]) / 0.25, 0, 1)
    target = 1.493 - 0.013 * smooth(32, 43, i) + 0.029 * smooth(44, 55, i)
    if i <= 54:
        pts[:, 1] += np.maximum(0, target - pts[:, 1]) * mask
    if 38 <= i <= 44:
        pts[:, 1] -= (pts[r < 0.046, 1].min() - target) * mask
    if i in (42, 44):
        assert abs(pts[r < 0.046, 1].min() - target) < 0.0001
    shape.data.foreach_set("co", points)
for f in range(1, 109):
    travel = 0.006 * smooth(38, 44, f - 1) * (1 - smooth(44, 49, f - 1))
    key(pad, f, location=(x, 1.4725 - travel, z))
light("Threshold spill", (-2.87, 2.1, 1.72), (-2.3, 1.6, 0.9), 8, (0.28, 0.55, 1), 0.44, 0.08)
light("Alarm bounce", (-1.59, 1.39, 1.6), (-2.5, 1.7, 0.79), 7, (1, 0.18, 0.044), 0.24, 0.15)
light("Under berth", (-2.3, 2.54, 0.37), (-2.23, 1.64, 0.38), 3, (0.26, 0.67, 1), 0.69, 0.055)
light("Cold rim", (-1.55, 2.48, 1.91), (-2.25, 1.67, 1), 3, (0.57, 0.77, 1), 0.16, 0.31)
dolly(
    "Losing balance",
    29,
    3.8,
    [
        (1, (-1.61, 2.57, 1.13), (-2.41, 1.48, 1.164), (-2.27, 1.59, 1.19)),
        (25, (-1.72, 2.48, 1.022), (-2.44, 1.5, 1.127), (-2.56, 1.52, 1.09)),
    ],
)
dolly(
    "Call",
    40,
    6.3,
    [
        (26, (-2.711, 2.15, 1.168), (-2.619, 1.48, 1.189), (-2.625, 1.51, 1.148)),
        (56, (-2.688, 2.14, 1.117), (-2.608, 1.48, 1.193), (-2.625, 1.475, 1.15)),
    ],
)
dolly(
    "At deck level",
    28,
    3.8,
    [
        (57, (-1.75, 2.52, 0.46), (-2.2, 1.59, 0.78), (-2.2, 1.68, 0.9)),
        (108, (-1.63, 2.48, 0.385), (-2.039, 1.88, 0.312), (-1.966, 2.13, 0.29)),
    ],
)
render("call", 108)
