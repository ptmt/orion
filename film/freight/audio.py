"""Insert structure-borne cues between two untouched ranges of the Cut 27 master."""

from pathlib import Path
import subprocess as sp
import sys
import wave
import numpy as np
from shots import SETS, spans

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sound"))
from mix import clip, metal, edges, frames, OUT as PREVIOUS, RATE

OUT = PREVIOUS.parent / "voyage28"
SAMPLES = RATE // 24
BYTES = 2 * 3 * SAMPLES


def effects():
    at = {}
    count = 0
    for unit in SETS:
        for name, a, b, _ in spans(unit):
            at[name] = (count + a - 1) / 24
        count += b
    x = np.zeros((count * SAMPLES, 2), dtype="f")
    clip(
        x,
        "factory",
        0,
        10.6,
        at["ascent"] + 0.08,
        -30,
        band=(57, 9200),
        fade=(0.04, 0.22),
    )
    # No air path outside the vehicles. Wide cuts drop the pickup.
    for name, length, offset, speed, level, high in [
        ("ascent", 3, 12, 0.54, -24, 252),
        ("shell", 1.33, 26, 0.61, -37, 430),
        ("unfold", 2.32, 31, 0.81, -42, 495),
        ("berth", 8.65, 46, 0.57, -39, 520),
        ("extract", 13.23, 66, 0.53, -39, 635),
        ("rim", 2.45, 17, 0.74, -42, 540),
    ]:
        clip(
            x,
            "mine",
            at[name],
            offset,
            length,
            level,
            speed=speed,
            band=(32, high),
            fade=(0.23, 0.32),
        )
    for name, start, length, offset, speed, level, pan in [
        ("tie", 4, 32, 8.5, 0.87, -30, 0.17),
        ("unfold", 0, 58, 4.75, 0.49, -39, -0.28),
        ("berth", 36, 14, 54.83, 0.69, -32, 0.28),
        ("reach", 0, 45, 37.2, 0.72, -34, -0.26),
        ("free", 5, 26, 8.5, 0.81, -32, 0.24),
        ("extract", 0, 60, 35.83, 0.62, -35, -0.24),
        ("traverse", 0, 66, 58.8, 0.4, -37, 0.18),
        ("locate", 0, 46, 54.83, 0.49, -35, 0.27),
        ("joint", 0, 48, 9.23, 0.53, -36, -0.23),
        ("lock", 5, 31, 37.2, 1.26, -29, -0.19),
        ("lock", 35, 12, 8.5, 0.84, -34, -0.08),
        ("clearance", 12, 37, 35.83, 0.72, -36, -0.32),
        ("rim", 0, 46, 54.83, 0.67, -35, 0.25),
    ]:
        clip(
            x,
            "motor",
            at[name] + start / 24,
            offset,
            length / 24,
            level,
            pan,
            speed=speed,
            band=(93, 2900),
            fade=(0.072, 0.11),
        )
    for name, frame, hit, level, speed, pan in [
        ("tie", 35, 4.53, -14, 0.72, 0.21),
        ("tie", 38, 2.39, -20, 0.91, -0.36),
        ("shell", 6, 1.31, -13, 0.48, -0.4),
        ("shell", 7, 5.30, -16, 0.62, 0.4),
        ("coast", 1, 2.39, -16, 0.39, -0.12),
        ("berth", 37, 4.53, -13, 0.42, 0.1),
        ("berth", 49, 5.30, -16, 0.65, 0.26),
        ("reach", 45, 2.39, -19, 0.72, 0.26),
        ("reach", 56, 1.31, -15, 0.69, -0.19),
        ("free", 30, 4.53, -17, 0.83, 0.3),
        ("joint", 48, 4.53, -15, 0.45, 0.2),
        ("lock", 34, 2.39, -12, 0.8, -0.25),
        ("clearance", 11, 5.30, -18, 0.86, 0.12),
        ("rim", 46, 1.31, -16, 0.43, -0.17),
    ]:
        metal(
            x,
            at[name] + frame / 24,
            hit,
            level,
            speed,
            pan,
            top=7500 if name == "tie" else 3600,
        )
    for name, frame, speed, level in [
        ("tie", 35, 1.14, -15),
        ("berth", 37, 0.75, -14),
        ("joint", 48, 0.82, -18),
        ("rim", 46, 0.9, -18),
    ]:
        clip(
            x,
            "lock",
            at[name] + frame / 24 - 0.48 / speed,
            1.40,
            1.39 / speed,
            level,
            speed=speed,
            band=(35, 1800),
            peak=True,
        )
    edges(x, 0.02, 0.15)
    print("New effects", count, "frames, peak", float(abs(x).max()))
    return x


def build():
    raw = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", PREVIOUS / "mix.wav", "-f", "s24le", "-"]
    )
    split = frames["bay17"] * BYTES
    assert len(raw) == frames["end"] * BYTES
    x = effects()
    # Reflect the waveform over the two new boundaries and taper inside the insert.
    n = 960
    window = np.cos(np.linspace(0, np.pi / 2, n))[:, None] ** 2
    for sign in (-1, 1):
        a, b = sorted([split, split + sign * n * 6])
        triples = np.frombuffer(raw[a:b], np.uint8).reshape(-1, 2, 3).astype(np.int32)
        values = (triples @ np.array([256, 65536, 16777216], np.int32)) / 2**31
        if sign == -1:
            x[:n] += window * values[::-1]
        else:
            x[-n:] += window[::-1] * values[::-1]
    assert np.abs(x).max() < 0.8
    encoded = (
        np.rint(x * 2**23).astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    )
    with wave.open(str(OUT / "mix.wav"), "wb") as w:
        w.setparams((2, 3, RATE, 0, "NONE", ""))
        w.writeframes(raw[:split] + encoded + raw[split:])


if __name__ == "__main__":
    build()
