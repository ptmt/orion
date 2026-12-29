"""Mechanical effects and room tone, generated locally at 48 kHz from the CSV."""

import csv
from math import tau
from pathlib import Path
import wave
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "renders/voyage5"
RATE = 48000


def render():
    with (OUT / "edit.csv").open() as file:
        cut = list(csv.DictReader(file))
    end = int(cut[-1]["timeline_out"]) / 24
    mix = np.zeros((round(RATE * end), 2), dtype="f")
    rng = np.random.default_rng(358)

    def at(reel, offset=0):
        return (int(next(row["timeline_in"] for row in cut if row["reel"] == reel)) + offset) / 24

    def put(start, sig, amp, pan=0):
        pos = round(RATE * start)
        dest = mix[pos : pos + len(sig)]
        dest += sig[: len(dest), None] * amp * np.sqrt([1 - pan, 1 + pan])

    def times(duration):
        return np.arange(round(duration * RATE)) / RATE

    def air(start, stop, amp, freq, fade=0.25):
        # Independent fans, broadband air and the low resonances of the hull.
        t = times(stop - start)
        env = np.minimum(1, np.minimum(t, t[-1] - t) / fade)
        for side in (-0.68, 0.68):
            n = int((stop - start) * freq)
            noise = np.interp(t * freq, np.arange(n + 1), rng.standard_normal(n + 1))
            put(start, noise * env * (0.90 + 0.10 * np.sin(2.4 * t + side)), amp, side)

    def impact(t0, amp, hz=128, pan=0):
        t = times(0.48)
        noise = rng.standard_normal(len(t))
        decay = np.sin(tau * hz * t) * np.exp(-22 * t) + 0.47 * np.sin(tau * hz * 2.71 * t) * np.exp(
            -31 * t
        )
        hit = noise * np.exp(-265 * t) * 0.46 + decay
        for delay, g in [(0, 1), (0.046, 0.18), (0.137, 0.075)]:
            put(t0 + delay, hit, g * amp, pan if delay == 0 else -pan)

    def motor(t0, duration, hz, amp):
        t = times(duration)
        v = np.clip(np.minimum(t, duration - t) / min(0.14, duration * 0.3), 0, 1)
        phase = np.cumsum(v * (1 + 0.012 * np.sin(114 * t))) * tau * hz / RATE
        put(t0, (np.sin(phase) + 0.28 * np.sin(phase * 4.3)) * v * amp, 1, -0.28)
        air(t0, t0 + duration, amp * 0.5, hz * 7, 0.09)

    air(0, at("clamp") + 0.36, 0.037, 275)
    air(0, at("clamp"), 0.013, 2700)
    # Let the tool spool up while the viewer still sees the entire shield.
    motor(at("bolt") - 0.34, 1.77, 283, 0.053)
    impact(at("bolt", 32), 0.26, 430)
    motor(at("bolt", 36), 0.94, 182, 0.042)
    impact(at("bolt", 59), 0.16, 192)
    for i in range(14):
        impact(0.42 + i * 0.57, 0.039, 89 + i % 2 * 13, 0.49 - i * 0.06)

    # Exterior inserts use vibration through the mount. Let it die away at the limb.
    air(at("clamp") - 0.2, at("surface") + 0.44, 0.037, 86, 0.56)
    motor(at("clamp"), 2.45, 78, 0.021)
    impact(at("weld") - 0.16, 0.21, 61)
    for i in range(38):
        if (i + 28) % 46 < 36:
            t = at("weld", i)
            air(t, t + 0.04, 0.031, 10000, 0.009)
            if rng.random() < 0.36:
                impact(t, 0.041, 737, -0.2)
    impact(at("valve", 4), 0.14, 135)
    for j in range(1, 4):
        impact(at("valve", 4 + j * 9), 0.056, 231, -0.56 + j * 0.32)
    air(at("pair"), at("fleet"), 0.026, 620)
    motor(at("scope") - 0.27, 3.2, 98, 0.009)
    air(at("surface") + 0.3, at("burn") + 2, 0.029, 47, 0.88)
    air(at("burn"), at("dose", 17), 0.029, 151, 0.37)
    air(at("optics") - 0.6, at("dose", 17), 0.012, 2300, 0.19)
    impact(at("optics", 32), 0.068, 433, -0.45)
    for i in range(5):
        impact(at("climb", 5 + 16 * i), 0.084, 180, (-1) ** i * 0.62)
    for i in range(6):
        impact(at("gym", i * 8 - 7), 0.085, 83)
    impact(at("mess", 41), 0.063, 1014, 0.24)
    # The same two factory footfalls return, small and band limited,
    # from the tablet speaker before the cut to the recording.
    air(at("memory") - 0.41, at("ladder") + 0.18, 0.012, 1250, 0.19)
    for f in [-6, 8, 22, 36]:
        impact(at("memory", f), 0.037, 287, 0.26)
    impact(at("ladder", 16), 0.083, 314, -0.35)

    pulse = at("dose", 17)
    air(pulse, pulse + 0.15, 0.082, 12700, 0.019)
    impact(pulse, 0.29, 66)
    impact(at("power", 6), 0.21, 97)
    impact(at("power", 8), 0.10, 290)
    impact(at("power", 16), 0.097, 380)
    impact(at("backup", 20), 0.12, 335)
    air(at("backup", 20), at("refuge"), 0.023, 446)
    air(at("order"), at("refuge") + 3.5, 0.015, 122, 0.78)
    for i in range(4):
        t = times(0.22)
        put(pulse + 0.1 + i * 0.413, np.sin(927 * t * tau) * np.sin(np.pi * t / 0.22) ** 4, 0.062)
    for name, f, hz in [("spoon", 5, 250), ("floor", 33, 90), ("run", 36, 79), ("mara", 40, 84)]:
        impact(at(name, f), 0.19, hz)
        air(at(name, f) - 0.28, at(name, f) + 0.31, 0.026, 3460, 0.23)
    for name in ("lower", "rungs"):
        for j in range(4 if name == "lower" else 3):
            impact(at(name, 8 + j * (19 if name == "lower" else 25)), 0.079, 268, (-1) ** j * 0.36)
    # A short radio call, then a thinning bed of breathing at the ladder.
    for name in ["order", "backup"]:
        for n in range(2):
            t = times(0.122)
            put(
                at(name, 6 + 5 * n),
                np.sin(tau * (630 + n * 316) * t) * np.sin(np.pi * t / 0.122) ** 2,
                0.043,
                -0.19,
            )
    for name, seq in [("lower", [3, 46]), ("pause", [3, 37]), ("entry", [1, 35]), ("reach", [3])]:
        for j, f in enumerate(seq):
            a = at(name, f)
            air(a, a + 0.65, 0.039, 2210, 0.28)
            air(a + 0.1, a + 0.9, 0.024, 670, 0.31)
    impact(at("call", 19), 0.111, 571)
    t = times(0.31)
    put(at("call", 20), np.sin(763 * tau * t) * np.sin(np.pi * t / 0.31) ** 2, 0.065, -0.34)
    for row in cut:
        if row["reel"] in ("lift", "haul", "cot"):
            start = int(row["timeline_in"]) / 24
            duration = int(row["timeline_out"]) / 24 - start
            motor(start - 0.28, duration * 0.86 + 0.28, 158, 0.028)
            impact(start + duration * 0.9, 0.093, 165)
    air(at("refuge") - 0.38, at("stern"), 0.017, 490)
    for i in range(4):
        t = times(0.136)
        put(
            at("refuge") - 0.19 + i * 0.95,
            np.sin(1018 * t * tau) * np.sin(np.pi * t / 0.136) ** 2,
            0.039,
            0.2,
        )
    air(at("drip") - 0.25, at("stern") - 0.41, 0.019, 210)
    for j in range(3):
        impact(at("drip", 21 + 24 * j), 0.049, 980)
    for j in range(8):
        t = times(0.111)
        put(
            at("therapy") + 0.32 + 1.16 * j,
            np.sin(796 * tau * t) * np.sin(np.pi * t / 0.111) ** 3,
            0.030,
            -0.39,
        )
    # The second intake bridges the eye detail. Follow the mouth opening
    # and keep the quieter exhalation on the return to Mara's face.
    for cue, start, stop, level in [
        ("react", 6, 24, 0.025),
        ("brace", 19, 40, 0.032),
        ("dizzy", 21, 43, 0.025),
        ("stumble", 21, 37, 0.021),
        ("wake", 20, 45, 0.016),
        ("wake", 47, 86, 0.034),
        ("wake", 94, 135, 0.021),
    ]:
        a, b = at(cue, start), at(cue, stop)
        air(a, b, level, 1750, (b - a) * 0.41)
        air(a + 0.035, b, level * 0.44, 790, (b - a) * 0.34)

    air(at("stern") - 0.65, at("depart") + 1.62, 0.054, 69, 1.3)
    air(at("console") - 0.34, at("depart") + 0.27, 0.017, 930)
    impact(at("depart") - 0.09, 0.127, 198)
    mix = np.tanh(2.1 * mix)
    with wave.open(str(OUT / "mix.wav"), "wb") as audio:
        audio.setparams((2, 2, RATE, 0, "NONE", ""))
        audio.writeframes((mix * 29000).astype("<i2").tobytes())


if __name__ == "__main__":
    render()
