"""Orion, Cut 27. All cues are relative to the locked 24 fps picture."""

import csv
from functools import lru_cache
from pathlib import Path
import subprocess as sp
import wave
import numpy as np
from scipy import signal
import ignition

ROOT = Path(__file__).resolve().parents[2]
OLD, OUT = (ROOT / "renders" / f"voyage{v}" for v in (26, 27))
RATE = 48000
with (OLD / "sources.csv").open() as f:
    rows = list(csv.DictReader(f))
frames = {r["shot"]: int(r["in"]) for r in rows}
frames["end"] = int(rows[-1]["out"])
assert len(rows) == 114 and frames["end"] == 8092
assert all(int(r["out"]) == int(s["in"]) for r, s in zip(rows, rows[1:]))
N = frames["end"] * 2000


def at(name, delta=0):
    return frames[name] / 24 + delta


def db(value):
    return 10 ** (value / 20)


def rms(x):
    return np.sqrt(np.mean(x * x))


def filt(x, cutoff, kind):
    return signal.sosfilt(
        signal.butter(2, cutoff, fs=RATE, btype=kind, output="sos"), x, axis=0
    ).astype("f")


def edges(x, attack, release):
    for y, d in ((x, attack), (x[::-1], release)):
        n = min(len(y), round(d * RATE))
        if n:
            y[:n] *= np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2


@lru_cache(None)
def source(name):
    if name == "lock":
        path = ROOT / "renders/berth" / (name + ".wav")
    elif name == "distance":
        path = OUT / "distance.wav"
    else:
        path = OUT / "field" / (name + ".mp3")
    data = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def lay(track, start, x, level, pan=0, fade=(0.04, 0.10), peak=False):
    pos = round(start * RATE)
    assert pos >= 0 and pos + len(x) <= N + 1, (start, len(x))
    x = x[: N - pos].copy()
    edges(x, *fade)
    ref = np.max(np.abs(x)) if peak else rms(x)
    assert ref > 1e-7
    x *= db(level) / ref * np.sqrt([1 - pan, 1 + pan])
    track[pos : pos + len(x)] += x


def clip(
    track,
    name,
    start,
    offset,
    duration,
    level,
    pan=0,
    *,
    speed=1,
    band=(36, 15000),
    fade=(0.07, 0.15),
    peak=False,
):
    a = round(offset * RATE)
    n = round(duration * RATE)
    ratio = round(speed * 100)
    x = source(name)[a : a + (n * ratio + 99) // 100]
    if ratio != 100:
        x = signal.resample_poly(x, 100, ratio, axis=0)[:n]
    assert len(x) >= n - 1, (name, offset, duration, len(x))
    lay(track, start, filt(x, band, "bandpass"), level, pan, fade, peak)


def production():
    with wave.open(str(OLD / "mix.wav")) as w:
        assert w.getparams()[:4] == (2, 2, RATE, N)
        pcm = np.frombuffer(w.readframes(N), "<i2").reshape(-1, 2)
    a, b = frames["gravity23"] * 2000, frames["lens22"] * 2000
    desk = ignition.render(pcm[a:b].reshape(-1).tolist())
    x = filt(pcm.astype("f") / 32768, 28, "highpass")
    low = filt(x, 145, "lowpass")
    # Keep the original synchronized effects. Pull the repeating bass bed back,
    # particularly behind the servos, the detector and the close hand shots.
    # Gains refer to the full signal and the additional low shelf in dB.
    changes = [
        ("hall", -11, -5),
        ("torque", -9, -4),
        ("datum", -12, -5),
        ("wave", -9, -5),
        ("bay17", -7, -3),
        ("pair", -10, -6),
        ("limb", -19, -6),
        ("release21", -6, -4),
        ("desks22", 1, 0),
        ("gravity23", 0, 0),
        ("lens22", 1, -2),
        ("outpost18", -8, -3),
        ("pane18", 1, 0),
        ("prime20", -5, -3),
        ("limb17", -9, -4),
        ("course17", -17, -6),
        ("watch", 1, -2),
        ("escort", -15, -6),
        ("unlock", -5, -7),
        ("wing", -12, -6),
        ("sweep", -5, -6),
        ("speck", -4, -6),
        ("stone", -12, -7),
        ("solve", -4, -6),
        ("bow17", -6, -6),
        ("pulse", -4, -4),
        ("recoil", -11, -8),
        ("shut17", -4, -5),
        ("update", -5, -6),
        ("near", -9, -6),
        ("inbound", 1, -2),
        ("guide", -6, -6),
        ("earth", -13, -7),
        ("orbits", -8, -7),
        ("alone21", -13, -6),
        ("burn21", -12, -6),
        ("optics", -8, -6),
        ("ward", -11, -7),
        ("mess", -9, -6),
        ("lake", -14, -6),
        ("ladder", -8, -5),
        ("pulseD4", -5, -4),
        ("power", -5, -5),
        ("shelter", -7, -6),
        ("react", -7, -6),
        ("shaft", -5, -5),
        ("pause", -10, -6),
        ("dizzy", -12, -8),
        ("ilya", -8, -6),
        ("stumble", -6, -5),
        ("landing", -8, -5),
        ("send17", -4, -5),
        ("fall17", -5, -4),
        ("sent17", -1, -2),
        ("localB", -6, -5),
        ("lift", -8, -5),
        ("berths", -9, -5),
        ("rail17", 1, -2),
        ("wake", -10, -6),
        ("povB1", 0, -3),
        ("return", -10, -6),
        ("stern21", -12, -7),
        ("console", -10, -7),
        ("depart21", -22, -8),
    ]

    def curve(index):
        points = []
        for name, *levels in changes:
            k = frames[name] * 2000
            points.extend([(k - 2400, db(levels[index])), (k + 480, db(levels[index]))])
        return np.interp(np.arange(N), *zip(*points)).astype("f")[:, None]

    # The low channel is phase aligned using a forward/backward crossover.
    low = filt(low[::-1], 145, "lowpass")[::-1]
    x += low * (curve(1) - 1)
    x *= curve(0)
    x[a:b] = np.frombuffer(desk, "<i2").reshape(-1, 2).astype("f") / 32768 * db(3.2)
    # Retain mechanical stops but leave space for the recorded motors.
    for shot, delta, duration in [
        ("unlock", 0.17, 1.28),
        ("extend", 0.24, 2.88),
        ("sweep", -0.27, 3.8),
        ("slew", 0.18, 1.94),
        ("lift17", -0.17, 1.65),
        ("glass17", 0.17, 1.6),
        ("lift", 0, 4.43),
        ("haul", 0, 1.13),
        ("cot", 0, 2.14),
    ]:
        start = round(RATE * at(shot, delta))
        mask = np.ones((round(duration * RATE), 1), "f")
        edges(mask, 0.11, 0.09)
        x[start : start + len(mask)] *= 1 - 0.52 * mask
    return x


def rooms(track):
    # A specific factory knock returns from the tiny player beside the bed.
    clip(track, "factory", 0, 0, at("bay17"), -33, band=(52, 9800), fade=(0.4, 0.05))
    clip(
        track,
        "factory",
        at("memory", -0.24),
        20.76,
        2.4,
        -35,
        0.42,
        band=(420, 4200),
        fade=(0.095, 0.09),
    )
    for first, last, start, level, speed, top, pan in [
        ("desks22", "optics22", 2, -39, 0.96, 5300, -0.15),
        ("optics22", "gravity23", 14, -37, 1.15, 5900, 0.34),
        ("gravity23", "drive23", 9, -42, 0.96, 5300, -0.15),
        ("lens22", "home23", 20, -37, 1.15, 5900, 0.34),
        ("home23", "outpost18", 26, -38, 0.96, 5300, -0.15),
        ("pane18", "prime20", 31, -41, 0.78, 4100, 0.25),
        ("watch", "escort", 38, -39, 0.9, 6300, -0.16),
        ("optics", "climb", 25, -36, 1.15, 5900, 0.34),
        ("climb", "gym", 5, -34, 0.77, 3900, -0.19),
        ("gym", "ward", 20, -38, 1.06, 7600, 0.25),
        ("ward", "mess", 40, -41, 0.92, 4700, -0.27),
        ("mess", "lake", 48, -37, 1.03, 8200, 0.28),
        ("lake", "ladder", 15, -42, 0.81, 2200, -0.21),
        ("ladder", "power", 33, -34, 0.77, 3900, -0.19),
        ("shelter", "sent17", 4, -50, 0.72, 1700, 0.23),
        ("sent17", "localB", 28, -51, 0.72, 1450, 0.23),
        ("berths", "wake", 41, -41, 0.92, 4700, -0.27),
        ("wake", "povB1", 14, -45, 0.74, 1050, 0.06),
        ("povB1", "stern21", 7, -38, 0.92, 4700, -0.27),
        ("console", "depart21", 12, -39, 0.96, 3800, -0.15),
    ]:
        a = at(first, -0.07)
        b = at(last, 0.25 if last == "power" else 0.035)
        clip(
            track,
            "air",
            a,
            start,
            b - a,
            level,
            pan,
            speed=speed,
            band=(85, top),
            fade=(0.18, 0.10),
        )
    for first, last, offset, level, top in [
        ("hall", "torque", 30, -39, 840),
        ("seat17", "valve", 17, -41, 610),
        ("home23", "outpost18", 41, -38, 495),
        ("watch", "escort", 47, -41, 590),
        ("unlock", "wing", 61, -39, 810),
        ("sweep", "stone", 74, -41, 650),
        ("solve", "pulse", 92, -38, 720),
        ("shut17", "clear", 105, -42, 830),
        ("guide", "earth", 112, -39, 760),
        ("optics", "power", 124, -39, 435),
        ("lift", "berths", 162, -34, 1300),
        ("stern21", "depart21", 184, -35, 640),
    ]:
        a = at(first, -0.24 if first == "lift" else 0)
        b = at(last, 0.25 if last == "power" else 0)
        clip(
            track,
            "mine",
            a,
            offset,
            b - a,
            level,
            speed=0.78,
            band=(31, top),
            fade=(0.42, 0.09 if last in ("power", "depart21") else 0.37),
        )


def metal(track, when, hit, level, speed, pan, top=4600):
    clip(
        track,
        "metal",
        when - 0.065 / speed,
        hit - 0.065,
        0.46 / speed,
        level - 3,
        pan,
        speed=speed,
        band=(65, top),
        fade=(0.018, 0.16),
        peak=True,
    )


def machinery(track):
    # Transients referenced to the physical seat, latch, spring and rail contacts.
    for name, offset, hit, level, speed, pan in [
        ("hall", 2.32, 1.31, -29, 0.58, -0.52),
        ("flush", 33 / 24, 4.53, -20, 0.37, 0.22),
        ("torque", 32 / 24, 2.39, -22, 0.75, 0.32),
        ("torque", 59 / 24, 5.30, -23, 0.57, 0.18),
        ("datum", 36 / 24, 7.89, -28, 0.74, -0.24),
        ("seat17", 44 / 24, 6.64, -23, 0.34, 0.15),
        ("taps22", 10 / 24, 0.35, -23, 0.83, -0.44),
        ("taps22", 21 / 24, 1.31, -24, 0.87, -0.44),
        ("pane18", 3.05, 10.16, -34, 0.64, 0.27),
        ("unlock", 1.45, 5.30, -25, 0.41, -0.24),
        ("extend", 3.12, 3.35, -25, 0.48, 0.34),
        ("sweep", 3.53, 7.89, -26, 0.55, -0.32),
        ("slew", 2.12, 6.64, -26, 0.68, 0.44),
        ("lift17", 1.48, 4.53, -23, 0.37, -0.13),
        ("glass17", 1.77, 1.31, -24, 0.56, 0.29),
        ("shut17", 0.63, 9.04, -23, 0.45, -0.21),
        ("park17", 2.67, 2.39, -24, 0.48, 0.14),
        ("guide", 2.82, 1.31, -23, 0.36, -0.25),
        ("secure", 0.48, 7.89, -22, 0.52, 0.33),
        ("optics", 1.33, 0.35, -29, 0.85, -0.35),
        ("climb", 1.54, 10.16, -26, 0.65, 0.27),
        ("ladder", 16 / 24, 5.30, -23, 0.51, -0.21),
        ("power", 6 / 24, 9.04, -19, 0.44, 0.32),
        ("shaft", 1.13, 3.35, -24, 0.51, -0.42),
        ("grip17", 0.79, 4.53, -27, 0.49, 0.25),
        ("wrist17", 10 / 24, 6.64, -25, 0.36, -0.19),
        ("lift", 4.43, 5.30, -24, 0.47, -0.28),
        ("cot", 2.14, 9.04, -25, 0.41, 0.13),
        ("depart21", -0.09, 2.39, -28, 0.32, 0.20),
    ]:
        metal(
            track,
            at(name, offset),
            hit,
            level,
            speed,
            pan,
            1600 if speed < 0.5 else 5400,
        )
    # Different portions of the chain drive follow the movement of each mount.
    for name, delta, length, offset, speed, level, pan in [
        ("hall", 0.18, 8.8, 0.37, 0.44, -38, -0.21),
        ("datum", 0.09, 1.4, 15.4, 0.94, -40, 0.25),
        ("pane18", 0.16, 2.83, 25.2, 0.75, -45, 0.27),
        ("unlock", 0.16, 1.28, 37.2, 0.45, -36, -0.23),
        ("extend", 0.24, 2.88, 9.16, 0.61, -36, 0.34),
        ("sweep", -0.27, 3.8, 50.4, 0.72, -39, -0.36),
        ("slew", 0.18, 1.94, 1.38, 0.82, -38, 0.44),
        ("lift17", -0.18, 1.67, 44.2, 0.48, -34, -0.15),
        ("glass17", 0.19, 1.58, 12.2, 0.73, -37, 0.27),
        ("park17", 0.06, 2.61, 58.8, 0.54, -37, 0.16),
        ("guide", 2.06, 0.8, 8.5, 0.61, -37, -0.18),
        ("lift", -0.25, 4.7, 35.83, 0.4, -34, -0.35),
        ("haul", 0.04, 1.12, 4.75, 0.53, -37, -0.15),
        ("cot", 0.08, 2.05, 54.83, 0.47, -38, 0.13),
    ]:
        clip(
            track,
            "motor",
            at(name, delta),
            offset,
            length,
            level,
            pan,
            speed=speed,
            band=(95, 2450),
            fade=(0.13, 0.14),
        )

    # Short tracking drive heard from the observer side of the glass.
    t = np.arange(3 * RATE) / RATE
    rate = np.interp(t, [0, 0.35, 1.52, 2.67, 3], [65, 103, 106, 91, 52])
    phase = np.cumsum(rate) * 2 * np.pi / RATE
    motor = np.sin(phase) + 0.27 * np.sin(phase * 3.14) + 0.07 * np.sin(phase * 9.35)
    lay(
        track,
        at("pane18", 0.05),
        np.column_stack([motor, motor]),
        -45,
        0.24,
        (0.42, 0.34),
    )
    for name, offset, speed, level in [
        ("flush", 33 / 24, 0.78, -17),
        ("seat17", 44 / 24, 1, -17),
        ("launch", 0, 1.12, -20),
        ("secure", 0.48, 0.89, -18),
        ("lift", 4.43, 0.95, -20),
    ]:
        clip(
            track,
            "lock",
            at(name, offset - 0.48 / speed),
            1.40,
            1.39 / speed,
            level,
            speed=speed,
            band=(38, 2900),
            peak=True,
        )
    for i, (name, offset) in enumerate(
        [("pulse", 1.1), ("plume", 0.79), ("crust", 0.55)]
    ):
        t = np.arange(round(RATE * 2.35)) / RATE - 0.80
        # The charge comes through the electronics. The frame rings after discharge.
        pre = np.exp(3.8 * np.minimum(t, 0)) * np.clip(-t / 0.016, 0, 1)
        post = np.exp(-3.3 * np.maximum(t, 0)) * np.clip(t / 0.012, 0, 1)
        tone = pre * np.sin(2 * np.pi * ((478 + 26 * i) * t + (130 + i * 7) * t * t))
        for hz, g in [(56, 2.4), (113, 1), (226, 0.58), (461, 0.2)]:
            tone += (
                post
                * g
                * np.sin(
                    2 * np.pi * (hz * t + 0.27 * (1 - np.exp(-19 * np.maximum(0, t))))
                )
            )
        lay(
            track,
            at(name, offset - 0.80),
            np.column_stack([tone, tone]),
            -22 + i,
            0.13 * (i - 1),
            peak=True,
        )


def people(track):
    for name, offset, sample, level, pan in [
        ("wave", 0.47, 1.98, -26, 0.28),
        ("yan22", 0.34, 10.35, -29, -0.23),
        ("mara22", 0.44, 18.3, -29, 0.24),
        ("gravity23", 1.23, 28.06, -34, -0.16),
        ("watch", 2.4, 35.18, -30, 0.17),
        ("yanview", 0.63, 13.83, -29, -0.25),
        ("ilyaview", 0.83, 38.04, -29, 0.22),
        ("climb", 0.77, 7.67, -22, -0.25),
        ("gym", 1.24, 2, -24, 0.27),
        ("ward", 1.12, 36.2, -28, 0.24),
        ("mess", 1.48, 22.39, -27, -0.23),
        ("lake", 0.89, 52.1, -28, 0.32),
        ("glasses", 0.30, 18.3, -24, -0.26),
        ("react", 0.61, 35.18, -23, 0.19),
        ("shaft", 0.44, 25.45, -22, -0.23),
        ("brace", 1.16, 28.06, -22, 0.21),
        ("run", 1.4, 7.67, -21, -0.19),
        ("pause", 0.89, 49.73, -25, 0.25),
        ("stumble", 0.88, 1.98, -21, 0.27),
        ("mara", 1.56, 22.39, -21, -0.19),
        ("landing", 0.36, 38.04, -24, 0.13),
        ("grip17", 0.33, 10.35, -24, -0.18),
        ("reach17", 0.51, 13.83, -25, 0.2),
        ("fall17", 0.64, 25.45, -19, -0.17),
        ("wrist17", 0.41, 0.80, -21, -0.22),
        ("haul", 0.67, 36.2, -25, -0.13),
        ("cot", 1.25, 28.06, -24, 0.14),
        ("arm17", 1, 64.79, -30, 0.15),
        ("return", 0.42, 52.1, -30, -0.24),
    ]:
        clip(
            track,
            "cloth",
            at(name, offset - 0.26),
            sample - 0.26,
            0.81,
            level,
            pan,
            band=(105, 8400),
            peak=True,
        )
    for name, offset, level in [("mess", 41 / 24, -25), ("spoon", 5 / 24, -19)]:
        clip(
            track,
            "cup",
            at(name, offset - 0.116),
            0,
            0.318,
            level,
            0.24,
            fade=(0.006, 0.032),
            peak=True,
        )
    for name, start, offset, duration, level in [
        ("pane18", 0.47, 5.47, 2.26, -42),
        ("watch", 2.87, 7.72, 2.66, -43),
        ("react", 0.13, 11.41, 2.14, -36),
        ("wake", 0.52, 2.67, 4.12, -36),
        ("return", -0.41, 8.86, 1.65, -39),
    ]:
        clip(
            track,
            "quiet",
            at(name, start),
            offset,
            duration,
            level,
            0.06,
            band=(220, 6900),
            fade=(0.18, 0.24),
        )
    for name, start, offset, duration, speed, level in [
        ("brace", 0.14, 1.07, 1.73, 1.02, -36),
        ("pause", 0.13, 0, 4.27, 0.94, -34),
        ("door", 0.12, 1.09, 2.94, 0.97, -34),
        ("fall17", 0.02, 0, 0.81, 0.94, -34),
    ]:
        clip(
            track,
            "breath",
            at(name, start),
            offset,
            duration,
            level,
            -0.065,
            speed=speed,
            band=(165, 7800),
            fade=(0.11, 0.26),
        )


def score(track):
    for start, offset, duration, level in [
        (at("limb", -0.75), 0, 13.8, -32),
        (at("secure", 0.43), 0, 32, -30),
        (at("return", -0.87), 15.6, 16.3, -33),
    ]:
        clip(
            track,
            "distance",
            start,
            offset,
            duration,
            level,
            band=(47, 17000),
            fade=(1.1, 2.4),
        )


def save(name, x):
    assert x.shape == (N, 2) and np.isfinite(x).all() and np.max(np.abs(x)) < 1
    with wave.open(str(OUT / (name + ".wav")), "wb") as w:
        w.setparams((2, 2, RATE, 0, "NONE", ""))
        w.writeframes(np.rint(np.clip(x, -1, 0.99996) * 32768).astype("<i2").tobytes())


def render():
    mix = production()
    save("production", mix)
    for name, fn in [
        ("rooms", rooms),
        ("machines", machinery),
        ("people", people),
        ("score", score),
    ]:
        layer = np.zeros_like(mix)
        fn(layer)
        if name == "people":
            # Short reflections in the shaft stop before the empty call station.
            a, b = frames["shaft"] * 2000, frames["sent17"] * 2000
            dry = layer[a:b].copy()
            for delay, gain in [(932, 0.14), (1790, 0.085), (2976, 0.06)]:
                layer[a + delay : b] += dry[:-delay, ::-1] * gain
        save(name, layer)
        mix += layer
        print(name, flush=True)
    edges(mix, 0.12, 0.65)
    save("premix", mix)


if __name__ == "__main__":
    render()
