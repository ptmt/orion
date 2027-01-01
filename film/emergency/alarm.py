"""Radiation sensor, route indication and independent medical bus."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from console import *

deck(4)
beds()
gate()
egress()
face = monitor()


def legend(msg, x, z, sz, mat, start, end, align="LEFT"):
    return active(label(face, msg, x, z, sz, mat, align), start, end)


legend("D4     /     GAMMA DETECTOR", -0.309, 0.123, 0.023, blue, 1, 41)
legend("1878", 0.308, 0.123, 0.023, blue, 1, 41, "RIGHT")
legend("MONITORING", -0.308, 0.051, 0.045, mint, 1, 17)
legend("RADIATION ALERT", -0.308, 0.051, 0.046, alert, 18, 41)
legend("COUNTS   /   RELATIVE", -0.306, -0.132, 0.017, blue, 1, 41)
legend("LAST  4 s", 0.308, -0.132, 0.017, blue, 1, 41, "RIGHT")
for j in range(5):
    active(dash(face, 0, -0.099 + j * 0.025, 0.614, 0.0009), 1, 41)
# The sensor history scrolls by one sample per frame. No whole-body dose estimate.
for j in range(96):
    x = -0.304 + j * 0.0064
    bar = active(dash(face, x, -0.095, 0.004, 1, blue), 1, 41)
    for f in range(1, 42):
        t = f - 18 + j - 95
        h = 0.004 + 0.006 * sin(t * 4.2) ** 2
        if t >= 0:
            h += 0.091 * 0.82**t
        key(bar, f, location=(x, -0.041, -0.099 + 0.5 * h), scale=(1, 1, h))
    if j >= 72:
        active(solid(face, alert, (x, -0.042, -0.099 + 0.045), (0.005, 0.001, 0.094)), 113 - j, 113 - j)

# Inside the ship the warm light comes from the alarm, not the gamma pulse.
alarm = light("D4 alert", (-0.68, 2.24, 1.72), (0.17, 2.62, 1.41), 0, (1, 0.107, 0.016), 0.17, 0.036)
for f, power in [(1, 0), (17, 0), (19, 12), (35, 5), (44, 7), (91, 5), (92, 1.8)]:
    key(alarm.data, f, energy=power)
# Local egress repeaters across the ship activate when main lighting fails.
# This panel is at the port approach to D4.
sign = obj("Shelter repeater", None, (-2.2, 0.977, 2.16))
solid(sign, rubber, (0, -0.019, 0), (0.94, 0.087, 0.355), 0.027)
solid(
    sign,
    paint("Matte repeater", (0.003, 0.008, 0.016), 0.14, 0.58),
    (0, -0.065, 0),
    (0.86, 0.008, 0.294),
    0.004,
)
label(sign, "RADIATION ALERT", 0, 0.094, 0.043, alert, "CENTER", -0.071)
label(sign, "D4    MED BAY", 0, 0.008, 0.086, snow, "CENTER", -0.071)
label(sign, "ALL CREW   /   TAKE SHELTER", 0, -0.09, 0.034, mint, "CENTER", -0.071)
for s in (-1, 1):
    for j in range(5):
        solid(sign, amber, (0.453 * s, -0.067, 0.103 - j * 0.051), (0.012, 0.013, 0.032), 0.003)
light("Repeater return", (-2.31, 0.6, 2.25), (-2.93, 1.12, 1.64), 5, (1, 0.142, 0.046), 0.18, 0.09)
legend("D4    /    RESCUE", -0.31, 0.122, 0.025, snow, 92, 158)
legend("BUS B   ONLINE", 0.308, 0.122, 0.026, mint, 92, 158, "RIGHT")
for j, (left, right, mat) in enumerate(
    [
        ("MAIN BUS A", "OFFLINE", alert),
        ("CREW REPLIES", "0  /  4", alert),
        ("ACCELERATION", "0.10 g", snow),
        ("RECOVERY", "IN PROGRESS", mint),
    ]
):
    z = 0.059 - j * 0.059
    legend(left, -0.304, z, 0.03, blue, 92, 158)
    if j == 3:
        legend("CHECKING", 0.30, z, 0.031, snow, 92, 111, "RIGHT")
    legend(right, 0.30, z, 0.033, mat, 112 if j == 3 else 92, 158, "RIGHT")

dolly(
    "Pulse",
    36,
    3.8,
    [
        (1, (-0.59, 1.35, 1.672), (-0.054, 2.57, 1.48), (0, 2.55, 1.51)),
        (41, (-0.18, 1.57, 1.55), (-0.012, 2.57, 1.515), (0, 2.55, 1.51)),
    ],
)
dolly(
    "Shelter",
    36,
    4,
    [
        (42, (-2.49, -0.46, 1.691), (-2.201, 0.917, 2.107), (-2.2, 0.915, 2.16)),
        (91, (-2.33, -0.19, 1.79), (-2.2, 0.917, 2.145), (-2.2, 0.915, 2.16)),
    ],
)
dolly(
    "No response",
    39,
    4.5,
    [
        (92, (0.383, 1.482, 1.339), (0.014, 2.55, 1.512), (0, 2.55, 1.51)),
        (158, (0.045, 1.589, 1.481), (0, 2.55, 1.51), (0, 2.55, 1.51)),
    ],
)
render("alarm", 158)
