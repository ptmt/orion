"""Orion v28-ambient. Layer the new music over the four unscored Cut 27 tracks."""

from pathlib import Path
import sys
import subprocess as sp
import json

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sound"))
from publish import measure, probe, picture, chapters
from mix import ROOT, RATE, N, frames, edges, db

WORK = ROOT / "renders/voyage28-ambient"
PREVIOUS = ROOT / "renders/voyage27"
BASE = ROOT / "references/Orion-voyage-v27.mp4"
FILM = BASE.with_name("Orion-voyage-v28-ambient.mp4")
FF = ["ffmpeg", "-v", "error", "-xerror", "-y"]
CUES = json.loads((HERE / "cues.json").read_text())
FX_GAIN = 9.3  # Same nominal gain before limiting as the Cut 27 master.
END = N / RATE


def read(name, folder=WORK):
    rate, data = wavfile.read(folder / (name + ".wav"))
    count = round(CUES[name]["seconds"] * RATE) if folder == WORK else N
    assert (rate, data.shape, data.dtype) == (RATE, (count, 2), np.dtype("int16")), name
    return data.astype("f") / 32768


def automate(x, points):
    """Cosine interpolation between time and gain pairs. Times in seconds."""
    for (t, g), (end, h) in zip(points, points[1:]):
        a, b = round(t * RATE), round(end * RATE)
        assert 0 <= a < b <= len(x)
        u = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, b - a, endpoint=False, dtype="f"))
        x[a:b] *= db(g + u * (h - g))[:, None]
    x[: round(points[0][0] * RATE)] *= db(points[0][1])
    x[round(points[-1][0] * RATE) :] *= db(points[-1][1])


def music():
    track = np.zeros((N, 2), "f")

    def add(name, start, points, fade, offset=0, length=None):
        data = read(name)
        a = round(start * RATE)
        head = round(offset * RATE)
        tail = len(data) if length is None else head + round(length * RATE)
        assert 0 <= head < tail <= len(data) and 0 <= a <= N - (tail - head)
        # Tighten the stereo image below the low strings, leaving space for the hull.
        x = signal.sosfilt(
            signal.butter(2, 27, fs=RATE, btype="high", output="sos"),
            data[head:tail],
            axis=0,
        ).astype("f")
        mid = x.mean(axis=1)
        side = 0.5 * (x[:, 0] - x[:, 1])
        bass = signal.sosfiltfilt(signal.butter(2, 135, fs=RATE, output="sos"), side)
        side = 0.85 * side - 0.57 * bass
        x[:, 0] = mid + side
        x[:, 1] = mid - side
        automate(x, points)
        edges(x, *fade)
        track[a : a + len(x)] += x

    # End the swell exactly on the cut outside D1. Dip under the desk contacts.
    add(
        "arch",
        frames["drive23"] / 24 - 60,
        [
            (0, 12),
            (8, 15),
            (12, 16),
            (16, 5),
            (20, 2),
            (24, -6),
            (28, -7),
            (34, -4),
            (39, -4),
            (44, -3),
            (47, -6),
            (51, -9),
            (55, -6),
            (56.95, -9),
            (57.65, -14),
            (58.9, -12),
            (59.78, -3),
        ],
        (1.3, 0.135),
    )
    # Leave the outpost, window and long lens almost silent. The second movement
    # rises over the crew, then narrows around the warning tones and discharges.
    add(
        "cross",
        91.25,
        [
            (0, -19),
            (3, 7),
            (6, 11),
            (7.94, -10),
            (10, -8),
            (12, -4),
            (16, -5),
            (22, -5),
            (26, -5),
            (31, 1),
            (39, 7),
            (46, 6),
            (52, 0),
            (58, -6),
            (60, -8),
            (63, -5),
            (68, -3),
            (71, -4),
            (75, -3),
            (79, 2),
        ],
        (2.4, 1.3),
    )
    # Place the upper strings over the outbound map and the full organ on the
    # solitary hull. Keep a little piano behind the six decks.
    alert = frames["pulseD4"] / 24
    add(
        "sol",
        alert - 62,
        [
            (0, 6),
            (8, 8),
            (13, 8),
            (18, 4),
            (24, 1),
            (28, 0),
            (32, 1),
            (35, 1.5),
            (38, -1),
            (40, 0),
            (46, 8),
            (49, 10),
            (55, 13),
            (62, 13),
        ],
        (1.6, 0.38),
    )
    # The first coda note follows the rescue. Hold the final ringing chord
    # through engine cutoff, letting the reverb finish before the last frame.
    add(
        "coda",
        END - 31.7,
        [
            (0, 17),
            (5, 21),
            (10, 22),
            (14, 16),
            (16.8, 15),
            (17.76, -4),
            (18.7, -2),
            (24, -2),
            (25.9, -3),
            (28, 1),
            (31.7, 1),
        ],
        (0.015, 0.72),
    )

    # Excerpts from the continuous analog pedal tie the four movements together.
    add("halo", 1.3, [(0, -9), (9, -11), (16, -10), (21, -9)], (3.1, 1.4), 0, 21.8)
    add("halo", 91.25, [(0, -13), (6, -10), (12, -16)], (2.2, 3.8), 22, 14)
    add("halo", 124.5, [(0, -14), (7, -11), (17, -9), (25, -13)], (3.7, 4.2), 4, 29)
    add(
        "halo",
        232.9,
        [(0, -15), (10, -13), (17, -17), (20, -9), (22.5, -2)],
        (3.4, 0.045),
        11,
        alert - 232.9,
    )
    add("halo", END - 30, [(0, -18), (9, -15), (15, -13)], (3.2, 2.1), 29, 16.9)
    # Clear a pocket for each calibrated impulse without changing the effects.
    for name, delay in [("pulse", 1.10), ("plume", 0.79), ("crust", 0.55)]:
        k = frames[name] * 2000 + round(delay * RATE)
        automate(
            track[k - 12000 : k + 48000], [(0, 0), (0.235, -5), (0.4, -5), (1.25, 0)]
        )
    assert not np.any(track[frames["drive23"] * 2000 : round(91.25 * RATE)])
    assert not np.any(track[frames["pulseD4"] * 2000 : round((END - 31.7) * RATE)])
    assert np.abs(track).max() < 1
    return track


def premix():
    score = music()
    wavfile.write(WORK / "score.wav", RATE, score)
    fx = np.zeros_like(score)
    for name in ("production", "rooms", "machines", "people"):
        fx += read(name, PREVIOUS)
    edges(fx, 0.12, 0.65)
    # Confirm the complete effects bed against the earlier pre-limiter mix.
    prior = read("score", PREVIOUS)
    edges(prior, 0.12, 0.65)
    delta = np.abs(fx + prior - read("premix", PREVIOUS)).max()
    print("Maximum Cut 27 reconstruction error in PCM steps", delta * 32768, flush=True)
    assert delta * 32768 <= 3.1
    fx *= db(FX_GAIN)
    fx += score
    wavfile.write(WORK / "premix.wav", RATE, fx)
    measure(WORK / "score.wav")
    measure(WORK / "premix.wav")


def publish():
    master = WORK / "mix.wav"
    tmp = WORK / "check.mp4"
    sp.run(
        [
            *FF,
            "-i",
            WORK / "premix.wav",
            "-af",
            "alimiter=limit=0.68:attack=5:release=90:level=false:latency=true",
            "-c:a",
            "pcm_s24le",
            master,
        ],
        check=True,
    )
    assert int(probe(master)["streams"][0]["duration_ts"]) == N
    measure(master)
    sp.run(
        [
            *FF,
            "-i",
            BASE,
            "-i",
            master,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "0",
            "-map_chapters",
            "0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-metadata",
            "title=Orion | Leaving Sol",
            "-metadata:s:a:0",
            "handler_name=Orion | Ambient score and field recordings",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    info = probe(tmp)
    video, audio = info["streams"][:2]
    assert int(video["nb_frames"]) == frames["end"] and video["r_frame_rate"] == "24/1"
    assert audio["channels"] == 2 and int(audio["sample_rate"]) == RATE
    assert (
        abs(float(audio["duration"]) * RATE - N) < 1
        and abs(float(audio["start_time"])) < 1 / RATE
    )
    assert len(info["chapters"]) == 12 and chapters(info) == chapters(probe(BASE))
    assert picture(tmp) == picture(BASE)
    sp.run(
        [*FF, "-i", tmp, "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True
    )
    levels = measure(tmp)
    assert -21.5 <= levels["LUFS"] <= -16 and levels["dBTP"] < -1
    mp3 = WORK / "Orion-v28-ambient.mp3"
    sp.run([*FF, "-i", master, "-codec:a", "libmp3lame", "-q:a", "2", mp3], check=True)
    decoded = sp.check_output([*FF, "-i", mp3, "-f", "s16le", "-"])
    assert len(decoded) == N * 4
    tmp.replace(FILM)
    print("Verified picture, all chapters, audio timing and full decode.")


if __name__ == "__main__":
    premix()
    publish()
