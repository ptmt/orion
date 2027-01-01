"""Re-edit effects only. All time positions are picture frames unless specified."""

import csv
from pathlib import Path
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OLD, OUT = (ROOT / "renders" / f"voyage{v}" for v in (11, 12))
N = 2000
RATE = 48000


def events(root):
    with (root / "edit.csv").open() as fp:
        return [
            (r["reel"], int(r["timeline_in"]), int(r["timeline_out"])) for r in csv.DictReader(fp)
        ]


def main():
    before, after = events(OLD), events(OUT)
    start = {name: a for name, a, b in reversed(before)}
    cue = {name: a for name, a, b in reversed(after)}
    with wave.open(str(OLD / "mix.wav"), "rb") as f:
        assert f.getparams()[:3] == (2, 2, RATE)
        source = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
    result = np.zeros((N * after[-1][2], 2), dtype="<i2")
    low, end = cue["ladder"], cue["stern"]
    result[: low * N] = source[: low * N]
    result[end * N :] = source[start["stern"] * N :]
    mix = np.zeros(((end - low) * N, 2), dtype="f")
    rng = np.random.default_rng(1284)

    def ix(f):
        return round((f - low) * N)

    def transfer(a, b, from_frame, fade_in=1, fade_out=1):
        block = source[from_frame * N : (from_frame + b - a) * N].astype("f") / 32768
        for sign, n in [(1, fade_in), (-1, fade_out)]:
            if n:
                count = round(N * n)
                block[::sign][:count] *= np.sin(np.linspace(0, np.pi / 2, count))[:, None] ** 2
        mix[ix(a) : ix(b)] = block

    transfer(low, cue["pause"], low, 0, 1.4)
    transfer(cue["pause"], cue["dizzy"], start["pause"] + 6)
    transfer(cue["dizzy"], cue["stumble"], start["dizzy"] + 9)
    transfer(cue["stumble"], cue["landing"], start["stumble"] + 8)
    transfer(cue["landing"], cue["sent12"], start["landing"], 1.2, 6)
    transfer(cue["localB"], cue["railB1"], start["localB"], 2, 8)
    transfer(cue["wake"], cue["povB1"], start["wake"], 5, 5)
    transfer(cue["povB1"] + 46, end, start["awake"] + 47, 5, 0)
    # Room perspective recedes during the fall. Bring it back with the lift.
    for a, b, gain in [("door", "sent12", 0.54), ("wake", "povB1", 0.58)]:
        span = mix[ix(cue[a]) : ix(cue[b])]
        span *= np.linspace(1, gain, len(span))[:, None]

    def lay(f, x, pan=0):
        k = ix(f)
        assert k >= 0 and k + len(x) <= len(mix)
        mix[k : k + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])

    def texture(f, n, rate, amp, pan, fade=0.25):
        count = round(n * N)
        t = np.arange(count) / RATE
        grain = np.interp(
            t * rate, np.arange(int(rate * n / 24) + 2), rng.standard_normal(int(rate * n / 24) + 2)
        )
        edge = min(fade, n / 48)
        env = np.sin(np.clip(np.minimum(t, t[-1] - t) / edge, 0, 1) * np.pi / 2) ** 2
        lay(f, grain * amp * env, pan)

    def tap(f, rate, level, pan, decay=29):
        t = np.arange(20000) / RATE
        x = (np.sin(2 * np.pi * rate * t) + 0.47 * np.sin(2 * np.pi * rate * 2.39 * t)) * np.exp(
            -decay * t
        )
        x += rng.standard_normal(len(t)) * 0.65 * np.exp(-290 * t)
        lay(f, level * x, pan)
        lay(f + 0.82, level * x * 0.18, -pan)

    # Receding corridor. The mechanical clicks stay in sync with the hand,
    # including the spring reaching its stop six frames after the latch.
    for pan in (-0.68, 0.68):
        texture(cue["react"], cue["localB"] - cue["react"] + 7, 215, 0.0034, pan, 0.9)
    for name, n, length, level in [
        ("pause", 17, 28, 0.016),
        ("landing", 2, 27, 0.02),
        ("grip12", -2, 23, 0.023),
        ("door", 25, 24, 0.024),
        ("reach12", 3, 19, 0.028),
    ]:
        texture(cue[name] + n, length, 1760, level, -0.31, length / 48)
    touch = cue["reach12"] + 43
    assert touch == cue["send12"] + 22
    texture(cue["grip12"], 23, 4100, 0.010, 0.12)
    tap(cue["grip12"] + 22, 331, 0.041, 0.14)
    tap(touch, 874, 0.105, 0.32)
    tap(touch + 6, 1210, 0.037, 0.25)
    texture(cue["fall12"] + 3, 42, 970, 0.018, -0.22, 0.42)
    tap(cue["wrist12"] + 10, 113, 0.094, -0.25, 18)
    tap(cue["wrist12"] + 15, 187, 0.039, 0.41)
    # One low vent remains audible through the hold. Avoid replaying an impact.
    texture(cue["sent12"] - 8, 53, 92, 0.0033, 0.18, 0.33)
    tap(cue["localB"] + 20, 221, 0.048, -0.18)
    # Sound bridge from the rescue mechanism before the picture changes.
    texture(cue["lift"] - 6, 16, 1300, 0.012, -0.29, 0.21)

    # Quiet ward air, two discrete pump strokes and three weekly changes.
    # No simulated ECG, dose counter or calendar-driven pumping.
    for pan in (-0.56, 0.56):
        texture(cue["railB1"] - 9, cue["wake"] + 16 - cue["railB1"], 285, 0.009, pan, 0.42)
        texture(cue["railB1"] - 7, cue["wake"] + 12 - cue["railB1"], 1400, 0.0036, pan, 0.35)
    for f in (12, 36):
        tap(cue["meter"] + f, 643, 0.042, 0.32)
        texture(cue["meter"] + f - 1, 4, 2700, 0.013, 0.26, 0.055)
    for offset in (16, 31, 47):
        texture(cue["weeks12"] + offset - 1, 3, 830, 0.011, -0.2, 0.051)
    texture(cue["armB1"] + 23, 37, 1150, 0.008, -0.15, 0.67)
    # Hearing from B1. The room returns through the first focused look.
    k = cue["povB1"]
    for pan in (-0.74, 0.74):
        texture(k - 8, 62, 168, 0.008, pan, 0.45)
        texture(k + 13, 41, 860, 0.006, pan, 0.76)
    texture(k + 3, 35, 2017, 0.013, 0.07, 0.63)
    texture(k + 8, 26, 463, 0.008, 0.1, 0.49)
    peak = np.max(np.abs(mix))
    assert peak < 1, peak
    result[low * N : end * N] = np.rint(mix * 32768).astype("<i2")
    for tag in ["wrist12", "sent12", "localB", "povB1"]:
        a, b = next((a, b) for name, a, b in after if name == tag)
        print(tag, round(10 * np.log10(np.mean(mix[ix(a) : ix(b)] ** 2)), 2), "dBFS")
    print("Incident peak", round(20 * np.log10(peak), 2), "dBFS")
    with wave.open(str(OUT / "mix.wav"), "wb") as f:
        f.setparams((2, 2, RATE, 0, "NONE", ""))
        f.writeframes(result.tobytes())


if __name__ == "__main__":
    main()
