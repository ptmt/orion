"""Master the mix, copy the picture and verify the completed film before release."""

import json
import re
import subprocess as sp
from mix import OUT, ROOT, N, RATE, frames

MOVIES = ROOT / "references"
BASE = MOVIES / "Orion-voyage-v26.mp4"
FILM = MOVIES / "Orion-voyage-v27.mp4"
MIX = OUT / "mix.wav"


def measure(path):
    report = sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            path,
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        stderr=sp.PIPE,
        text=True,
        check=True,
    ).stderr.split("Summary:")[-1]
    result = {
        name: float(re.search(key + r"\s+([-\d.]+)", report)[1])
        for name, key in [("LUFS", "I:"), ("LRA", "LRA:"), ("dBTP", "Peak:")]
    }
    print(path.name, result, flush=True)
    return result


def probe(path):
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_chapters",
                "-show_streams",
                "-of",
                "json",
                path,
            ]
        )
    )


def picture(path):
    return sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-map",
            "0:v:0",
            "-c",
            "copy",
            "-f",
            "hash",
            "-",
        ]
    )


def chapters(info):
    return [
        (
            c["tags"]["title"],
            round(float(c["start_time"]) * 24),
            round(float(c["end_time"]) * 24),
        )
        for c in info["chapters"]
    ]


def main():
    premix = OUT / "premix.wav"
    gain = -21 - measure(premix)["LUFS"]
    ff = ["ffmpeg", "-v", "error", "-y", "-xerror"]
    sp.run(
        [
            *ff,
            "-i",
            premix,
            "-af",
            f"volume={gain}dB,alimiter=limit=0.68:attack=5:release=90:level=false:latency=true",
            "-c:a",
            "pcm_s24le",
            MIX,
        ],
        check=True,
    )
    assert int(probe(MIX)["streams"][0]["duration_ts"]) == N
    measure(MIX)
    tmp = OUT / "master.mp4"
    sp.run(
        [
            *ff,
            "-i",
            BASE,
            "-i",
            MIX,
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
            "-metadata:s:a:0",
            "language=und",
            "-metadata:s:a:0",
            "handler_name=Orion | Field recordings and score",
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
    assert abs(float(audio["duration"]) * RATE - N) < 1
    assert abs(float(audio["start_time"])) < 1 / RATE
    assert len(info["chapters"]) == 12 and chapters(info) == chapters(probe(BASE))
    assert picture(tmp) == picture(BASE)
    sp.run(
        [*ff, "-i", tmp, "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True
    )
    levels = measure(tmp)
    assert -21.7 <= levels["LUFS"] <= -20.3 and levels["dBTP"] < -1
    tmp.replace(FILM)
    print("Verified picture, all chapters, audio timing and full decode.")


if __name__ == "__main__":
    main()
