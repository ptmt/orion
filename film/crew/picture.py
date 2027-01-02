"""Conform Cut 29. Preserve untouched 24 fps reels without transcoding."""

from bisect import bisect_left
import json
import subprocess as sp
import sys

from PIL import Image
from timeline import AT, CUT, OLD, R, N, OUT, MOVIE, CHAPTERS, export

FF = ["ffmpeg", "-v", "error", "-xerror", "-y"]
ENC = [
    "-an",
    "-c:v",
    "libx264",
    "-preset",
    "fast",
    "-threads",
    "5",
    "-crf",
    "14",
    "-pix_fmt",
    "yuv420p",
]
REELS = OUT / "reels"
REELS.mkdir(exist_ok=True)
sys.path.insert(0, str(R.parent / "film/exteriors"))
from sets import CREW_INSERTS

assert set(CUT) - set(OLD) == CREW_INSERTS
TRAVEL = json.loads((OUT / "travel.json").read_text())
LOCKS = {"torque", "watch", "console", "door"}


def negative(k):
    for v in (28, 26, 25):
        path = R / f"voyage{v}/reels/{k}.mp4"
        if path.is_file():
            return path
    raise FileNotFoundError(k)


def check(path, n):
    data = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", "-show_chapters", path]
        )
    )
    v = data["streams"][0]
    assert (v["width"], v["height"], v["r_frame_rate"], v["time_base"], v["nb_frames"]) == (
        1920,
        800,
        "24/1",
        "1/12288",
        str(n),
    ), path
    return data


def positions(k):
    """Invert only rectilinear moves. A constant step through the cut prevents a stop."""
    if k not in TRAVEL or k in LOCKS:
        return
    path = TRAVEL[k]
    d = path["distance"]
    assert path["departure"] < 0.0001, k
    n = len(d)
    assert n == CUT[k]
    if d[-1] < 0.002 or k == "wake":
        return
    if max(abs(x / d[-1] - i / (n - 1)) for i, x in enumerate(d)) < 0.001:
        return
    # Stay inside the moving part. Limit skips near the ends of the old ease.
    margin = round(n * 0.095)
    left, right = d[margin], d[-1 - margin]
    step = (right - left) / (n - 1)
    result = []
    for i in range(n):
        pos = left + step * i
        j = bisect_left(d, pos)
        u = (pos - d[j - 1]) / (d[j] - d[j - 1])
        result.append(j - 1 + u)
    assert all(0 < b - a < 2.6 for a, b in zip(result, result[1:])), k
    return result


def retime(k, path, points, *, source=None):
    # Process Y, U and V planes together as bytes. Never warp a subject or pan a still.
    size = (1920, 1200)
    opts = ["-f", "rawvideo", "-pix_fmt", "yuv420p"]
    with sp.Popen(
        [*FF, "-threads", "2", "-i", source or negative(k), *opts, "-"], stdout=sp.PIPE
    ) as src, sp.Popen(
        [*FF, *opts, "-s", "1920x800", "-r", "24", "-i", "-", *ENC, path], stdin=sp.PIPE
    ) as dst:
        index = -1
        upper = None
        for p in points:
            while index <= int(p):
                lower = upper
                upper = Image.frombytes("L", size, src.stdout.read(size[0] * size[1]))
                index += 1
            dst.stdin.write(Image.blend(lower, upper, p - int(p)).tobytes())
        src.stdout.read()
        dst.stdin.close()
        assert src.wait() == dst.wait() == 0, k


def expose(k, mode, points):
    target = REELS / (k + ".mp4")
    if mode == "old":
        return negative(k)
    if target.exists():
        check(target, CUT[k])
        return target
    tmp = target.with_suffix(".part.mp4")
    if mode == "linear":
        retime(k, tmp, points)
    elif k == "door":
        # Cut from the lintel to the beds. Keep the three seconds on the deck clock.
        vf = (
            "split=3[a][b][c];[a]trim=start_frame=4:end_frame=5,setpts=PTS-STARTPTS,loop=21:size=1[a1];"
            "[b]trim=start_frame=52:end_frame=53,setpts=PTS-STARTPTS,loop=32:size=1[b1];"
            "[a1][b1]concat=n=2:v=1:a=0[room];[c]crop=334:58:70:44[clock];"
            "[room][clock]overlay=70:44:shortest=1,fps=24"
        )
        sp.run(
            [*FF, "-i", negative(k), "-filter_complex", vf, "-frames:v", str(CUT[k]), *ENC, tmp],
            check=True,
        )
    elif k == "crossed":
        sp.run(
            [
                *FF,
                "-i",
                negative("wind"),
                "-vf",
                "select=eq(n\\,119),setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=95",
                *ENC,
                tmp,
            ],
            check=True,
        )
    else:
        if k in LOCKS or k == "passage":
            inputs = ["-framerate", "24", "-start_number", "0", "-i", OUT / k / "%04d.png"]
        else:
            source = k + "Feed" if k in {"hello", "school", "sister"} else k
            inputs = ["-loop", "1", "-framerate", "24", "-i", OUT / (source + ".png")]
        vf = "scale=1920:800:flags=lanczos,setsar=1"
        if k in LOCKS or k in {"tube", "hatch", "passage", "seal", "nav", "flight", "link"}:
            vf += ",vignette=PI/6"
        sp.run([*FF, *inputs, "-frames:v", str(CUT[k]), "-vf", vf, *ENC, tmp], check=True)
    check(tmp, CUT[k])
    tmp.replace(target)
    print(k, mode, flush=True)
    return target


def write_order(path, files):
    path.write_text("ffconcat version 1.0\n" + "".join(f"file '{p}'\n" for p in files))


def publish(files):
    export()
    manifest = OUT / "picture.ffconcat"
    write_order(manifest, files)
    temp = OUT / "master.mp4"
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            manifest,
            "-i",
            OUT / "mix.wav",
            "-i",
            OUT / "chapters.txt",
            "-i",
            OUT / "captions.srt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "3:s",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=eng",
            "-metadata:s:a:0",
            "language=eng",
            "-disposition:s:0",
            "0",
            # An explicit timescale avoids overflowing long chapters when
            # timed text adds a microsecond clock to the MP4.
            "-movie_timescale",
            "48000",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    meta = check(temp, N)
    v, a, sub = meta["streams"][:3]
    assert a["channels"] == 2 and int(a["sample_rate"]) == 48000
    assert abs(float(a["duration"]) - N / 24) < 0.002 and sub["codec_name"] == "mov_text"
    for c, k in zip(meta["chapters"], [k for k in CUT if k in CHAPTERS], strict=True):
        assert (
            abs(float(c["start_time"]) - AT[k] / 24) < 0.001 and c["tags"]["title"] == CHAPTERS[k]
        )
    sp.run([*FF, "-i", temp, "-f", "null", "-"], check=True)
    temp.replace(MOVIE)


def excerpts():
    for name, left, right in [("boarding", "hello", "outpost18"), ("sol", "replay", "burn21")]:
        order = OUT / (name + ".ffconcat")
        files = [
            (REELS / (k + ".mp4") if k not in OLD else negative(k))
            for k in CUT
            if AT[left] <= AT[k] < AT[right]
        ]
        assert all(
            not positions(k) and k not in LOCKS for k in CUT if AT[left] <= AT[k] < AT[right]
        )
        write_order(order, files)
        target = MOVIE.with_name(f"Orion-{name}-v29.mp4")
        n = AT[right] - AT[left]
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                order,
                "-ss",
                str(AT[left] / 24),
                "-t",
                str(n / 24),
                "-i",
                OUT / "mix.wav",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "320k",
                "-movflags",
                "+faststart",
                target,
            ],
            check=True,
        )
        meta = check(target, n)
        assert abs(float(meta["streams"][1]["duration"]) - n / 24) < 0.002
        sp.run([*FF, "-i", target, "-f", "null", "-"], check=True)


def build():
    files = []
    exposure = {}
    for k in CUT:
        points = positions(k)
        mode = (
            "locked" if k in LOCKS else "insert" if k not in OLD else "linear" if points else "old"
        )
        exposure[k] = dict(mode=mode, source_frames=points)
        if "--linear" in sys.argv and mode != "linear":
            continue
        if "--inserts" in sys.argv and mode != "insert" and k != "door":
            continue
        files.append(expose(k, mode, points))
    if len(files) == len(CUT):
        (OUT / "conform.json").write_text(json.dumps(exposure, indent=2))
        publish(files)
        excerpts()


if __name__ == "__main__":
    if "--excerpts" in sys.argv:
        excerpts()
    else:
        build()
