"""Generate stereo hull vibration, servos, telemetry and bridged room tone."""

from pathlib import Path
import math, json, wave
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "renders/voyage6"
RATE = 48000
starts = {}
end = 0
for name, seconds, *_ in json.loads((HERE / "cuts.json").read_text()):
    starts[name] = end
    end += seconds
rng = np.random.default_rng(9521)
bed = np.zeros((round(end * RATE), 2), "f")


def at(name, delta=0):
    return starts[name] + delta


def time(duration):
    return np.arange(round(duration * RATE), dtype="f") / RATE


def mix(start, data, pan=0):
    a = round(start * RATE)
    dest = bed[a : a + len(data)]
    dest += data[: len(dest), None] * np.sqrt([1 - pan, 1 + pan])


def hiss(a, b, amp, freq, fade=0.25):
    t = time(b - a)
    env = np.clip(np.minimum(t, t[-1] - t) / fade, 0, 1)
    for side in (-0.77, 0.77):
        n = int((b - a) * freq)
        raw = np.interp(t * freq, np.arange(n + 1), rng.standard_normal(n + 1))
        mix(a, amp * raw * env * (0.76 + 0.18 * np.sin(2.28 * t + side)), side)


def servo(a, dur, pan=0):
    t = time(dur)
    env = np.clip(np.minimum(t, t[-1] - t) / 0.23, 0, 1)
    p = np.cumsum(2 * np.pi / RATE * (94 + 99 * env + 3 * np.sin(t * 23)))
    mix(a, env * (0.023 * np.sin(p) + 0.009 * np.sin(p * 3.23)), pan)
    hiss(a, a + dur, 0.015, 1140)


def click(a, level=0.16, pan=0):
    t = time(0.53)
    mix(
        a,
        level
        * (
            np.exp(-22 * t) * np.sin(678 * t)
            + 0.41 * np.exp(-41 * t) * np.sin(2328 * t)
            + rng.normal(size=len(t)) * np.exp(-240 * t) * 0.46
        ),
        pan,
    )


def tone(a, pan, frequency=835):
    t = time(0.132)
    mix(a, 0.048 * np.sin(t * np.pi / 0.132) ** 2 * np.sin(frequency * 2 * np.pi * t), pan)


def write(path, audio):
    with wave.open(str(OUT / path), "wb") as out:
        out.setparams((2, 2, RATE, 0, "NONE", ""))
        out.writeframes(np.ascontiguousarray(audio, dtype="<i2").tobytes())


hiss(0, end, 0.024, 64, 0.6)
for a, b in [("unlock", "stone"), ("solve", "pulse"), ("update", "dock"), ("orbits", "alone")]:
    hiss(at(a) - 0.33, at(b) + 0.32, 0.014, 308, 0.44)
for name, delay, dur, side in [
    ("unlock", 0.17, 1.28, -0.35),
    ("extend", 0.24, 2.88, -0.25),
    ("sweep", -0.27, 3.8, -0.4),
    ("slew", 0.18, 1.94, 0.45),
    ("turret", -0.32, 3.59, 0.18),
    ("shutter", 0.12, 1.86, 0.13),
    ("quiet", 0.07, 1.91, 0.12),
    ("recall", 0.48, 2.86, -0.37),
    ("dock", 2.55, 0.77, -0.58),
    ("dock", 3.21, 0.77, 0.58),
]:
    a = at(name, delay)
    servo(a, dur, side)
    click(a + dur, 0.13, side)
click(at("launch"), 0.27, -0.32)
hiss(at("launch") - 0.13, at("launch", 1.31), 0.057, 870, 0.23)
for name, delay, pan in [
    ("speck", 1.54, -0.58),
    ("second", 1.16, 0.58),
    ("solve", 4.13, 0),
    ("hazard", 0.1, 0),
    ("hazard", 0.46, 0),
    ("hazard", 0.82, 0),
    ("update", 3.56, 0.23),
    ("clear", 0.01, 0.22),
    ("quiet", 0.41, 0),
    ("wind", 3.78, 0),
]:
    tone(at(name, delay), pan, 560 if name == "hazard" else 835)
for name, delay in [("pulse", 1.1), ("plume", 0.79), ("crust", 0.55)]:
    a = at(name, delay)
    hiss(a - 0.71, a, 0.022, 2150, 0.32)
    click(a, 0.24)
    t = time(1.62)
    mix(a, 0.169 * np.sin(2 * np.pi * (44 * t + 4.1 * (1 - np.exp(-21 * t)))) * np.exp(-4.3 * t))
    hiss(a, a + 1.1, 0.035, 1297, 0.087)
hiss(at("miss", 0.74), at("miss", 2.92), 0.054, 114, 0.94)
tone(at("dock", 4.12), 0)
for j in range(7):
    click(at("orbits", 0.23 + 0.82 * j), 0.032)
# Pad both ends of the standalone episode. In the feature, interpolate the
# room-tone bridge at the exact sample where the original cut was split.
with wave.open(str(OUT.parent / "voyage5/mix.wav"), "rb") as f:
    assert f.getframerate() == RATE and f.getnchannels() == 2
    old = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2).copy()
import csv

with (OUT.parent / "voyage5/edit.csv").open() as f:
    split = int(next(r["timeline_in"] for r in csv.DictReader(f) if r["reel"] == "burn")) * (RATE // 24)
audio = (np.tanh(2.1 * bed) * 29000).astype("<i2")
write("outbound.wav", audio)
k = RATE // 3
fade = np.linspace(0, 1, k)[:, None]
audio[:k] += np.int16(old[split : split + k] * (1 - fade))
audio[-k:] += np.int16(old[split - k : split] * fade)
write("mix.wav", np.concatenate((old[:split], audio, old[split:])))
