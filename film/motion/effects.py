"""Re-time the local Foley for the assembly, optics and pass at 48 kHz stereo."""

import csv
from pathlib import Path
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "renders"
OLD, OUT = ROOT / "voyage12", ROOT / "voyage13"
N = 2000
RATE = 48000


def marks(root):
    with (root / "edit.csv").open() as f:
        return {r["reel"]: int(r["timeline_in"]) * N for r in csv.DictReader(f)}


before, now = marks(OLD), marks(OUT)
with wave.open(str(OLD / "mix.wav"), "rb") as w:
    assert w.getparams()[:3] == (2, 2, RATE)
    src = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2)
assert before["watch"] == now["watch"]
dst = src.astype("f") / 32768
a, b = now["tandem"], now["watch"]
dst[a:b] = 0


def ramp(size):
    return np.sin(np.linspace(0, np.pi / 2, size))[:, None] ** 2


def lay(at, signal, pan=0):
    dst[at : at + len(signal)] += signal[:, None] * np.sqrt([1 - pan, 1 + pan])


def air(start, end, hz, level, pan, fade):
    length = end - start
    t = np.arange(length) / RATE
    rng = np.random.default_rng(start + hz)
    noise = np.interp(t * hz, np.arange(int(t[-1] * hz) + 2), rng.normal(size=int(t[-1] * hz) + 2))
    env = np.sin(np.minimum(1, np.minimum(t, t[-1] - t) / fade) * np.pi / 2) ** 2
    lay(start, level * env * noise, pan)


def impulse(at, hz, amp, damping, pan):
    t = np.arange(RATE // 2) / RATE
    impact = (np.sin(2 * np.pi * hz * t) + 0.4 * np.sin(2 * np.pi * hz * 2.7 * t)) * np.exp(
        -damping * t
    )
    impact += np.random.default_rng(at).normal(size=len(t)) * 0.55 * np.exp(-290 * t)
    lay(at, impact * amp, pan)


# Movement and pad contact are heard through the structure. No arc welding.
dst[a : a + N * 7] = src[a : a + N * 7] / 32768 * (1 - ramp(N * 7))
for d, pan in [(0, -0.55), (1, 0.55)]:
    air(a - 5 * N, now["pair"] + 3 * N, 78 + d * 7, 0.017, pan, 0.31)
    air(a + 38 * N, now["saddle"] + N * 29, 480 + d * 20, 0.011, pan, 0.47)
stop = a + 116 * N
impulse(stop, 92, 0.074, 19, -0.19)
impulse(stop + 3 * N, 518, 0.045, 37, -0.19)
j = now["pair"]
k = now["rise13"]
transfer = src[before["pair"] : before["apron"]].astype("f") / 32768
transfer[: 3 * N] *= ramp(3 * N)
transfer[-8 * N :] *= 1 - ramp(8 * N)
dst[j:k] += transfer
# Begin at the tracking mount. The exterior stays quiet. Let the cabin
# return ahead of the cut to Yan and Ilya.
for offset, pan in [(0, -0.6), (1, 0.6)]:
    air(k - 5 * N, now["flight13"] + 6 * N, 55 + offset, 0.009, pan, 0.39)
    air(now["scope13"] - 5 * N, now["scope13"] + 53 * N, 395 + offset, 0.006, pan, 0.57)
    air(now["flight13"] - N * 20, b, 37 + offset, 0.005, pan, 1.14)
impulse(now["scope13"] - 3 * N, 185, 0.023, 42, 0.35)
dst[b - 38 * N : b] += src[b - 38 * N : b] / 32768 * ramp(38 * N)
assert np.max(np.abs(dst)) < 1
out = np.rint(dst * 32768).astype("<i2")
assert np.array_equal(out[b:], src[b:])
with wave.open(str(OUT / "mix.wav"), "wb") as w:
    w.setparams((2, 2, RATE, 0, "NONE", ""))
    w.writeframes(out.tobytes())
print("Contact and sensor frames", stop // N, stop // N + 3, "PCM peak", abs(out.astype("i")).max())
