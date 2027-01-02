"""The seven-second desk and exterior perspective study, at 48 kHz."""

from array import array
from math import sin, tau, exp, sqrt
from random import Random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "weight"))
from drop import PROPS

R = 48000


def render(a):
    assert len(a) == 7 * R * 2
    b = [0.0] * len(a)
    rng = Random(81)

    def ramp(t):
        x = min(1.0, max(0.0, t))
        return x * x * (3 - 2 * x)

    def add(i, v, p):
        b[2 * i] += v * sqrt(1 - p)
        b[2 * i + 1] += v * sqrt(1 + p)

    lo = hi = 0.0
    for i in range(7 * R):
        t = i / R
        ext = ramp((t - 4.994) / 0.035)
        load = ramp((t - 2) / 0.88)
        relief = ramp((t - 2.67) / 0.23) * (1 - ramp((t - 3.85) / 0.56))
        original = (1 - ext) * (1.09 - 0.47 * load - 0.15 * relief) + ext * 0.021
        for s in (0, 1):
            b[2 * i + s] = a[2 * i + s] * original
        n = rng.uniform(-1, 1)
        lo += 0.016 * (n - lo)
        hi += 0.062 * (n - hi)
        u = t - 2
        phase = tau * (38.1 * u - 1.6 * min(u, 1) * (2 - min(u, 1))) + 0.035 * sin(
            16 * u
        )
        hull = (
            load
            * (1 - 0.38 * relief)
            * (
                (740 + lo * 1300) * sin(phase)
                + 405 * sin(phase * 2 + 0.1)
                + 210 * sin(phase * 4 + 0.26)
                + 112 * sin(phase * 6)
                + lo * 3100
            )
        )
        add(i, hull * ((1 - ext) + ext * 0.36 * exp(-3.9 * max(0, t - 5))), 0)
        add(i, (hi - lo) * ramp(u / 0.16) * exp(-2.2 * max(0, u - 0.22)) * 4300, -0.18)
        add(i, (hi - lo) * load * (1 - relief) * 950 * (1 - ext), 0.34)

    def contact(start, amp, pan, modes, grain, decay):
        x = 0
        for j in range(14400):
            t = j / R
            x += 0.41 * (rng.uniform(-1, 1) - x)
            v = (
                amp
                * (
                    sum(g * sin(tau * f * t) * exp(-d * t) for f, g, d in modes)
                    + grain * x * exp(-decay * t)
                )
                * ramp(t / 0.00045)
                * ramp((0.3 - t) / 0.03)
            )
            i = round(start * R) + j
            add(i, v, pan)
            add(i + 565, v * 0.16, -pan)
            add(i + 963, v * 0.09, 0.5)

    contact(
        2.012, 1900, -0.32, [(89, 1, 15), (221, 0.47, 26), (762, 0.22, 80)], 0.94, 122
    )
    for u, am in [(0.21, 410), (0.29, 610), (0.345, 382), (0.37, 258), (0.61, 312)]:
        contact(2 + u, am, 0.44, [(424, 0.6, 80), (1317, 0.31, 132)], 1.8, 166)
    for prop, p, amp, modes in zip(
        PROPS,
        [0.12, 0.42, -0.07],
        [2740, 1500, 1580],
        [
            [(96, 1, 30), (196, 0.58, 39), (437, 0.14, 63)],
            [(402, 0.62, 32), (939, 0.38, 65), (1412, 0.15, 74)],
            [(552, 0.55, 50), (1784, 0.62, 74), (2804, 0.18, 95)],
        ],
    ):
        hits = prop.hits()
        for u, s in hits:
            contact(2 + u, amp * (s / hits[0][1]) ** 0.72, p, modes, 1.22, 105)
        if prop.name == "Log":
            for offset in [0.009, 0.025, 0.048]:
                contact(2 + u + offset, 710 * exp(-offset * 21), p, [], 2.45, 72)
    return array("h", map(round, b))
