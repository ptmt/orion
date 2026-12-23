"""Inspect the 16-bit source stems and locate the docking transient."""

import wave
import numpy as np
from pathlib import Path

for name in ("score", "helmet", "lock"):
    f = Path(__file__).resolve().parents[2] / "renders/berth" / (name + ".wav")
    with wave.open(str(f)) as w:
        s = w.getframerate()
        a = (
            np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
            .astype(float)
            .reshape(-1, w.getnchannels())
            / 32768
        )

    def db(a):
        return np.round(20 * np.log10(1e-7 + a)).astype(int)

    def rms(a, axis=None):
        return db(np.sqrt(np.mean(a**2, axis=axis)))

    print(f.name, "max", db(np.max(np.abs(a))), "rms", rms(a), "at", np.argmax(np.max(np.abs(a), axis=1)) / s)
    seconds = a[: len(a) // s * s].reshape(-1, 10, s // 10, w.getnchannels())
    print(rms(seconds, (2, 3)) if len(seconds) < 20 else rms(seconds, (1, 2, 3)))
    if f.stem == "lock":
        print(
            sorted(
                (int(db(np.max(np.abs(x)))), i / 100)
                for i, x in enumerate(a.reshape(-1, s // 100, w.getnchannels()))
            )[-15:]
        )
