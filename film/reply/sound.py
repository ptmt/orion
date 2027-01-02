"""Conform Cut 29 dialogue and production, Cut 28 replays and new bedside foley."""

import csv
import subprocess as sp
import numpy as np
from scipy import signal
from cut30 import OUT, R, at, OLD, total, sound_frames

RATE = 48000
SPF = 2000


def read(path):
    data = sp.check_output(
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
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def edge(clip, n):
    n = min(n, len(clip) // 2)
    ramp = np.sin(np.linspace(0, np.pi / 2, n, dtype="f"))[:, None] ** 2
    clip[:n] *= ramp
    clip[-n:] *= ramp[::-1]
    return clip


def mix():
    master = read(R / "voyage29/mix.wav")
    assert len(master) == 10812 * SPF
    bed = np.zeros((total * SPF, 2), "f")
    stream = sound_frames()
    # Do not carry the opening of the Sol cue backwards into the passage replay.
    # Take the unscored contact microphone mix for this whole uninterrupted stretch.
    before = read(R / "voyage28/mix.wav")
    with (R / "voyage28/edit.csv").open() as f:
        start28 = next(int(r["timeline_in"]) for r in csv.DictReader(f) if r["reel"] == "near")
    with (OUT / "audio.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["start", "end", "mix", "source_frame"])
        i = 0
        while i < total:
            start = stream[i]
            if start is None:
                i += 1
                continue
            j = i + 1
            while j < total and stream[j] == start + j - i:
                j += 1
            replay = at["near"] <= i < at["clear"]
            audio = before if replay else master
            src = start28 + start - OLD["near"] if replay else start
            writer.writerow([i, j, 28 if replay else 29, src])
            region = bed[i * SPF : j * SPF]
            region[:] = audio[src * SPF : (src + j - i) * SPF]
            # Keep continuous runs intact, including lines across cuts. Fade into
            # the already running outbound cue once Ilya has finished speaking.
            edge(region, 640)
            if i == at["inbound"] + 12:
                region[:24000] *= np.linspace(0.08, 1, 24000)[:, None]
            i = j

    field = R / "voyage27/field"

    def room(name, f, n, offset, db, fade):
        clip = read(field / (name + ".mp3"))[offset : offset + n * SPF].copy()
        assert len(clip) == n * SPF
        clip *= 10 ** (db / 20) / max(1e-8, np.sqrt(np.mean(clip**2)))
        bed[f * SPF : (f + n) * SPF] += edge(clip, round(fade * RATE))

    room("air", 0, 56, 0, -45, 0.14)
    room("factory", at["hall"] - 9, 24, 0, -38, 0.32)
    room("air", at["place"] - 10, total - at["place"] + 10, 0, -43, 0.41)
    room("cloth", at["offer"] - 7, 17, 48000, -37, 0.18)
    room("quiet", at["listen"] + 18, 110, 0, -39, 0.54)
    # Let the viewer lose the cabin for half a second on the deck impact.
    # Preserve the physical transient nine frames into the wrist shot.
    b = at["black"] * SPF
    bed[b - 12 * SPF : b] *= np.linspace(1, 0, 12 * SPF)[:, None] ** 2
    b = at["sent17"] * SPF
    bed[b : b + 26 * SPF] *= np.linspace(0.18, 1, 26 * SPF)[:, None]
    metal = read(field / "metal.mp3").mean(axis=1)

    def tap(frame, hit, db, pan, top):
        centre = round(hit * RATE)
        raw = metal[centre - 2400 : centre + 18000]
        x = signal.sosfilt(
            signal.butter(2, [130, top], fs=RATE, btype="bandpass", output="sos"), raw
        )
        # Align the actual attack to the contact frame even after filtering.
        peak = abs(x[:4500]).argmax()
        a = frame * SPF + 400 - peak
        x *= 10 ** (db / 20) / abs(x).max()
        stereo = np.column_stack([x * (1 - pan), x * (1 + pan)])
        bed[a : a + len(x)] += edge(stereo, 1600)

    for f in (9, at["listen"] + 9):
        tap(f, 0.3586, -14, -0.24, 2400)
        tap(f + 11, 1.3104, -15, -0.24, 2400)
    tap(at["reply"] + 37, 0.3586, -17, 0.14, 6100)
    tap(at["reply"] + 48, 1.3104, -16, 0.14, 6100)
    # Keep headroom for true peaks after AAC encoding.
    bed *= 10 ** (-1.5 / 20)
    assert np.isfinite(bed).all() and np.max(np.abs(bed)) < 0.97
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-i",
            "-",
            "-c:a",
            "pcm_s24le",
            OUT / "mix.wav",
        ],
        input=memoryview(bed),
        check=True,
    )
    print(len(bed), "samples per channel, peak", np.max(abs(bed)))


if __name__ == "__main__":
    mix()
