"""Reassemble clean effects, the two long music cues and isolated dialogue at 48 kHz."""

import subprocess as sp
import numpy as np
from scipy import signal
from scipy.io import wavfile
from timeline import AT, CUT, OLD, R, N, OUT, LINES, RECORDINGS

RATE = 48000
SPF = 2000


def read(path):
    pcm = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(pcm, "<f4").reshape(-1, 2).copy()


def edge(x, seconds=0.015):
    n = min(len(x) // 2, round(seconds * RATE))
    ramp = np.sin(np.linspace(0, np.pi / 2, n, dtype="f")) ** 2
    x[:n] *= ramp[:, None]
    x[-n:] *= ramp[::-1, None]
    return x


def level(x, target):
    return x * (10 ** (target / 20) / max(1e-6, np.sqrt(np.mean(x * x))))


def mix():
    master = read(R / "voyage28/mix.wav")
    assert len(master) == int(OLD["depart21"]["timeline_out"]) * SPF
    # Return to the unscored stems for the two passages with new orchestration.
    for left, right in [("valve", "taps22"), ("secure", "optics")]:
        a, b = [int(OLD[k]["timeline_in"]) for k in (left, right)]
        samples = slice((a - 1130) * SPF, (b - 1130) * SPF)
        region = master[a * SPF : b * SPF]
        unscored = np.zeros_like(region)
        for track in ("production", "rooms", "machines", "people"):
            rate, x = wavfile.read(R / f"voyage27/{track}.wav", mmap=True)
            assert rate == RATE
            unscored += x[samples] * (10 ** (9.3 / 20) / 32768)
        region += edge(unscored - region, 0.32)

    bed = np.zeros((N * SPF, 2), "f")
    for k, row in OLD.items():
        a, b = int(row["timeline_in"]), int(row["timeline_out"])
        start = AT[k]
        bed[start * SPF : (start + b - a) * SPF] = master[a * SPF : b * SPF]
    del master
    air = read(R / "voyage27/field/air.mp3")
    for k in CUT:
        if k in OLD:
            continue
        a, b = AT[k] * SPF, (AT[k] + CUT[k]) * SPF
        bed[a:b] = level(air[: b - a], -40 if k not in ("open", "sun", "sister") else -49)
        ramp = np.linspace(0, 1, 480)[:, None]
        for t in (a, b):
            bed[t - 480 : t] *= 1 - ramp
            bed[t : t + 480] *= ramp

    def put(at, clip, db, fade):
        a = round(at * RATE)
        bed[a : a + len(clip)] += edge(level(clip, db), fade)

    metal = read(R / "voyage27/field/metal.mp3")
    put(AT["seal"] / 24, metal[round(4.44 * RATE) : round(5.2 * RATE)], -28, 0.04)
    for k in ("passage", "hatch"):
        cloth = read(R / "voyage27/field/cloth.mp3")
        put(AT[k] / 24 - 0.16, cloth[RATE : RATE * 2], -35, 0.12)
    for cue, end, db in [("arch", "drive23", -24), ("sol", "burn21", -24)]:
        audio = read(R / f"voyage28-ambient/{cue}.wav")
        put(AT[end] / 24 - len(audio) / RATE, audio, db, 1.1)

    recordings = {stem: read(OUT / (stem + ".wav")) for stem in set(RECORDINGS.values())}
    duck = np.ones(len(bed), "f")
    clips = []
    for k, offset, who, lo, hi, _ in LINES:
        x = recordings[RECORDINGS[who]][round(lo * RATE) : round(hi * RATE)].mean(axis=1)
        assert len(x) == round((hi - lo) * RATE)
        band = (250, 4200) if who == "Orion" else (100, 11000)
        x = signal.sosfilt(signal.butter(2, band, fs=RATE, btype="bandpass", output="sos"), x)
        x = level(x, -21.5)
        x = 0.76 * np.tanh(x / 0.76)
        pan = {"Mara": 0.10, "Ilya": 0.13, "Kai": -0.10}.get(who, 0)
        x = edge(np.column_stack([x * (1 - pan), x * (1 + pan)]), 0.024)
        a = (AT[k] + offset) * SPF
        b = a + len(x)
        clips.append((a, b, x))
        # Smooth dialogue dips over the full music bed, including the edited joins.
        first, last = a - 12000, b + 19000
        gain = np.interp(np.arange(first, last), [first, a, b, last], [1, 0.39, 0.39, 1])
        np.minimum(duck[first:last], gain, out=duck[first:last])
    bed *= duck[:, None]
    for a, b, x in clips:
        bed[a:b] += x
    peak = np.max(np.abs(bed))
    assert np.isfinite(peak)
    print("Premix peak", peak)
    loud = np.abs(bed) > 0.78
    bed[loud] = np.sign(bed[loud]) * (0.78 + 0.1 * np.tanh((np.abs(bed[loud]) - 0.78) * 10))
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-i",
            "-",
            "-c:a",
            "pcm_s24le",
            OUT / "mix.wav",
        ],
        input=memoryview(bed),
        check=True,
    )


if __name__ == "__main__":
    mix()
