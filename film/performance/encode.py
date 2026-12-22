"""Cut the rendered frames into a clean plate with optional Russian dialogue."""

from array import array
import argparse
import json
from math import exp, sin, tau
from pathlib import Path
from random import Random
import subprocess
import wave

from cutlist import FPS, LENGTHS, JUMP, GALLEY

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/performance"
RATE = 48000


def ambience():
    """Quiet ventilation, launch, hand contact, a lid click and the dispenser."""
    rng = Random(1899)
    samples = array("f", [0]) * (15 * RATE)
    low = mid = 0
    for i in range(len(samples)):
        t = i / RATE
        noise = rng.uniform(-1, 1)
        low += 0.032 * (noise - low)
        mid += 0.18 * (noise - mid)
        air = 0.08 * low + 0.012 * mid + 0.019 * sin(tau * 78 * t + 0.25 * sin(2 * t))
        if t < 6:
            # Small swells passing D5 and D4.
            air *= 1 + sum(0.78 * exp(-(((t - at) / 0.24) ** 2)) for at in (1.66, 2.69))
        else:
            air = air * 0.61 + 0.006 * sin(tau * 117.65 * t)
        samples[i] = air * min(1, t * 3, (15 - t) * 2)

    def tap(at, hz, level, decay):
        for j in range(int(6 * RATE / decay)):
            t = j / RATE
            samples[round(at * RATE) + j] += (
                level
                * min(1, t * 660)
                * exp(-t * decay)
                * (sin(tau * hz * t) + 0.26 * sin(tau * hz * 2.7 * t) + 0.38 * rng.uniform(-1, 1))
            )

    for at, hz, amp, d in [
        (0.64, 133, 0.079, 22),
        (0.863, 68, 0.22, 14),
        (0.89, 219, 0.062, 21),
        (5.12, 362, 0.164, 13),
        (5.14, 871, 0.053, 11),
        (6.16, 141, 0.068, 25),
        (9.36, 725, 0.05, 30),
        (9.52, 527, 0.043, 18),
        (9.65, 790, 0.036, 17),
    ]:
        tap(at, hz, amp, d)
    audio = OUT / "ambience.wav"
    with wave.open(str(audio), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", ""))
        stream.writeframes(array("h", (round(s * 32767) for s in samples)).tobytes())
    return audio


def subs(offset=0):
    path = OUT / "dialogue.srt"

    def stamp(ms):
        s, ms = divmod(ms + offset * 1000, 1000)
        return f"00:{s//60:02}:{s%60:02},{ms:03}"

    path.write_text(
        f"1\n{stamp(9550)} --> {stamp(11200)}\nНа четверых?\n\n"
        f"2\n{stamp(13240)} --> {stamp(14820)}\nНа одного.\n"
    )
    return path


def encode(inputs, graph, target, duration, offset=0, dialogue=True):
    subtitle_input, subtitle_map = [], []
    if dialogue:
        subtitle_input = ["-i", str(subs(offset))]
        subtitle_map = [
            "-map",
            f"{inputs.count('-i')}:s",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=rus",
            "-disposition:s:0",
            "0",
        ]
    metadata = ["-map_chapters", "-1"]
    if offset:
        chapters = OUT / "chapters.txt"
        chapters.write_text(
            ";FFMETADATA1\n"
            + "".join(
                f"[CHAPTER]\nTIMEBASE=1/1\nSTART={a}\nEND={b}\ntitle={title}\n"
                for a, b, title in [
                    (0, 29, "За столом"),
                    (29, 65, "На одного"),
                    (65, 120, "Земля"),
                    (120, 175, "Провожающие"),
                ]
            )
        )
        metadata = ["-i", str(chapters), "-map_chapters", str(inputs.count("-i") + 1)]
    partial = target.with_suffix(".new.mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *inputs,
        *subtitle_input,
        *metadata,
        "-filter_complex",
        graph,
        "-map",
        "[picture]",
        "-map",
        "[room]",
        *subtitle_map,
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-movflags",
        "+faststart",
        str(partial),
    ]
    subprocess.run(cmd, check=True)
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(partial)]
        )
    )["streams"]
    assert int(streams[0]["nb_frames"]) == duration * FPS
    assert abs(float(streams[1]["duration"]) - duration) < 0.03
    if subtitle_input:
        assert streams[2]["codec_name"] == "mov_text"
    partial.replace(target)
    print(target)


def plates():
    """Export directly from lossless frames so each clip starts with a keyframe."""
    dest = OUT / "plates"
    dest.mkdir(exist_ok=True)
    number = 1
    for shot, cuts in [("jump", JUMP), ("galley", GALLEY)]:
        ends = [f for f, _ in cuts[1:]] + [LENGTHS[shot] + 1]
        for (start, name), end in zip(cuts, ends):
            path = dest / f"{number:02}-{name.lower().replace(' ', '-')}.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    str(FPS),
                    "-start_number",
                    str(start),
                    "-i",
                    str(OUT / shot / "frames/%04d.png"),
                    "-frames:v",
                    str(end - start),
                    "-c:v",
                    "libx264",
                    "-crf",
                    "12",
                    "-pix_fmt",
                    "yuv420p",
                    str(path),
                ],
                check=True,
            )
            number += 1
    print(dest)


def sequence(shot, n):
    frames = OUT / shot / "frames"
    for i in range(1, n + 1):
        if not (frames / f"{i:04d}.png").is_file():
            raise SystemExit(f"Missing frame {i} of {shot}")
    return [
        "-framerate",
        str(FPS),
        "-start_number",
        "1",
        "-t",
        str(n / FPS),
        "-i",
        str(frames / "%04d.png"),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--opening", action="store_true", help="also preview the insert in the 2:51 cut"
    )
    parser.add_argument(
        "--plates", action="store_true", help="also export one silent clip per camera setup"
    )
    parser.add_argument("--tracking", action="store_true", help="only encode the uncut jump")
    args = parser.parse_args()
    if args.tracking and (args.plates or args.opening):
        parser.error("Use --tracking on its own for the continuous take")
    clip = ROOT / "references/Orion-interior.mp4"
    if args.tracking:
        encode(
            sequence("tracking", LENGTHS["jump"]) + ["-i", str(ambience())],
            "[0:v]null[picture];[1:a]atrim=end=6,afade=t=out:st=5.78:d=0.22[room]",
            ROOT / "references/Orion-ascent.mp4",
            6,
            dialogue=False,
        )
        return
    inputs = []
    for shot, n in LENGTHS.items():
        inputs.extend(sequence(shot, n))
    inputs += ["-i", str(ambience())]
    encode(inputs, "[0:v][1:v]concat=n=2:v=1:a=0[picture];[2:a]anull[room]", clip, 15)
    if args.plates:
        plates()
    if args.opening:
        # Keep the original version intact. 2B and 2C occupy 00:33–00:44.
        inputs = ["-i", str(ROOT / "references/Orion-opening.mp4"), "-i", str(clip)]
        graph = (
            "[0:v]trim=end=33,setpts=PTS-STARTPTS[v0];"
            "[0:v]trim=start=44,setpts=PTS-STARTPTS[v2];"
            "[1:v]scale=960:400,setsar=1[v1];"
            "[v0][v1][v2]concat=n=3:v=1:a=0[picture];"
            "[0:a]atrim=end=33,asetpts=PTS-STARTPTS[a0];"
            "[0:a]atrim=start=44:end=171,asetpts=PTS-STARTPTS[a2];"
            "[1:a]atrim=end=15[a1];[a0][a1][a2]concat=n=3:v=0:a=1[room]"
        )
        encode(inputs, graph, OUT / "Orion-opening.mp4", 175, 33)


if __name__ == "__main__":
    main()
