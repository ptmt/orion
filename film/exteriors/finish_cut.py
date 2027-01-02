"""Conform only verified 180-degree exteriors. Retain the other reels, sound and chapter timing."""

import csv
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from PIL import Image

from exposure import WIDTH, HEIGHT, FPS, SHUTTER, SAMPLES, SCALE, ROOT, WORK
from sets import source_path, SETS, LUNAR, RETAINED, SCOUTS

sys.path.insert(0, str(ROOT / "film/inspection"))
from cut19 import draw_hud, edit

RENDERS = ROOT / "renders"
MOVIES = ROOT / "references"
REELS = WORK / "reels"
SIZE = WIDTH, HEIGHT
FF = ["ffmpeg", "-v", "error", "-xerror", "-y"]
ENC = [
    "-c:v",
    "libx264",
    "-preset",
    "fast",
    "-crf",
    "12",
    "-pix_fmt",
    "yuv420p",
    "-movflags",
    "+faststart",
]
TRACK = json.loads((RENDERS / "voyage19/track.json").read_text())
LABELS = {
    "pair": edit.LABELS["pair"],
    "bow17": ("FORWARD OPTICS     /     M-17", "Laser deflection"),
    "escort": ("MISSION DAY 01     /     OUTBOUND", "Beyond the Moon"),
    "release21": ("EARTH ORBIT     /     STATION 04", "Departure"),
    "alone21": ("MISSION DAY 72     /     127 AU FLOWN", "Interstellar space"),
    **{k + "21": edit.LABELS[k] for k in ("burn", "stern", "depart")},
}
GRADE = {"ignite", "flight", "alone", "scout_escort"}


def timeline(version):
    with (RENDERS / f"voyage{version}/edit.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    result = {}
    frame = 0
    for row in rows:
        k = row["reel"]
        assert k not in result and int(row["timeline_in"]) == frame
        end = int(row["timeline_out"])
        assert end - frame == int(row["out"]) - int(row["in"])
        result[k] = end - frame
        frame = end
    return result


def sources():
    lengths = timeline(28)
    plates = {}
    for name, (_, first, keys) in SETS.items():
        for k in keys.split():
            assert k not in plates
            plates[k] = (name, first, lengths[k])
            first += lengths[k]
    for k in LUNAR:
        plates[k] = (k, 1, lengths[k])
    unclassified = set(lengths) - set(plates) - RETAINED
    if unclassified or set(plates) & RETAINED:
        raise ValueError(f"Check shot assignments: {unclassified}, {set(plates)&RETAINED}")
    return plates


def probe(path):
    data = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", "-show_chapters", path]
        )
    )
    return data["streams"], data["chapters"]


def check(path, n):
    streams, chapters = probe(path)
    v = streams[0]
    assert (v["width"], v["height"], v["r_frame_rate"], v["nb_frames"]) == (
        *SIZE,
        f"{FPS}/1",
        str(n),
    ), path
    return streams, chapters


def validate(name):
    folder = WORK / "frames" / name
    data = json.loads((folder / "settings.json").read_text())
    assert (data["fps"], data["width"], data["height"], data["shutter"]) == (
        FPS,
        WIDTH * SCALE,
        HEIGHT * SCALE,
        SHUTTER,
    ), name
    assert data["samples"] >= SAMPLES, name
    if name in SETS:
        assert ROOT / data["source"] == source_path(name)
        assert data["engine"] == "CYCLES" and data["position"] == "CENTER"
        assert data["source_modified"] == source_path(name).stat().st_mtime_ns
        assert data == json.loads((folder / "profile.json").read_text())
        assert (ROOT / data["source"]).stat().st_mtime <= (
            folder / "settings.json"
        ).stat().st_mtime, name
    for image_path in (
        folder / f"{data.get('start', 1):04d}.png",
        folder / f"{data.get('end', 1):04d}.png",
    ):
        with Image.open(image_path) as frame:
            assert frame.size == (WIDTH * SCALE, HEIGHT * SCALE), image_path
    return folder


def release_title(key, i, count):
    if key == "pair":
        return min(1, i / 9, (min(count, 86) - i) / 9)
    if key == "escort":
        u = min(1, i / (0.1 * (count - 1)), (count - 1 - i) / (0.18 * (count - 1)))
        return u * u * (3 - 2 * u)
    if key == "bow17":
        return min(1, i / 4, (count - 1 - i) / 5)
    hold = {"release21": 108, "alone21": 121, "depart21": 128}.get(key, count - 2)
    return max(0, min(i / 7, 1, (hold - i) / 11))


def encode(key, plate, titles=False):
    name, start, n = plate
    folder = validate(name)
    if name in GRADE:
        folder = WORK / "graded" / name
    frames = [folder / f"{f:04d}.png" for f in range(start, start + n)]
    stamp = max(p.stat().st_mtime for p in [*frames, Path(__file__)])
    output = REELS / ("captioned" if titles else "clean") / f"{key}.mp4"
    output.parent.mkdir(exist_ok=True, parents=True)
    if output.exists() and output.stat().st_mtime > stamp:
        check(output, n)
        return output
    tmp = output.with_suffix(".part.mp4")
    filters = ["setsar=1"]
    if not titles and key not in ("miss19", "unlock"):
        filters.insert(0, "scale=1920:800:flags=lanczos")
    if key in ("pair", "valve"):
        filters.append("eq=contrast=1.05:saturation=0.82")
    if name in SETS:
        filters.append("vignette=PI/6")
    if titles or key in ("miss19", "unlock"):
        if titles:
            edit.LABELS[key] = LABELS[key]
            title = edit.label(key).resize(SIZE, Image.Resampling.LANCZOS)
        cmd = [
            *FF,
            "-f",
            "rawvideo",
            "-s",
            "1920x800",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(FPS),
            "-i",
            "-",
        ]
        with sp.Popen([*cmd, "-vf", ",".join(filters), *ENC, tmp], stdin=sp.PIPE) as pipe:
            for i, path in enumerate(frames):
                with Image.open(path) as raw:
                    image = raw.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
                if key in ("miss19", "unlock"):
                    hud = Image.new("RGBA", (1440, 600))
                    if key == "unlock":
                        status = "STANDBY" if i / (n - 1) < 0.51 else "RELEASED"
                        draw_hud(hud, i, None, "BOW  /  03", "SCOUT 01    /    " + status)
                    else:
                        draw_hud(hud, i, TRACK)
                    image.paste(
                        hud.resize(SIZE, Image.Resampling.LANCZOS),
                        (0, 0),
                        hud.getchannel("A").resize(SIZE, Image.Resampling.LANCZOS),
                    )
                if titles:
                    opacity = release_title(key, i, n)
                    image.paste(title, (0, 0), title.getchannel("A").point(lambda x: x * opacity))
                pipe.stdin.write(image.tobytes())
            pipe.stdin.close()
            if pipe.wait():
                raise RuntimeError(key)
    else:
        sp.run(
            [
                *FF,
                "-framerate",
                str(FPS),
                "-start_number",
                str(start),
                "-i",
                folder / "%04d.png",
                "-frames:v",
                str(n),
                "-vf",
                ",".join(filters),
                *ENC,
                tmp,
            ],
            check=True,
        )
    check(tmp, n)
    tmp.replace(output)
    print("Developed", output.stem, n, flush=True)
    return output


def retained(key, version):
    if version == 28 and key in ("tie", "stack"):
        # Package the two ground inserts from their original PNGs if the
        # freight master is still being prepared by another process.
        path = RENDERS / f"voyage28/reels/{key}.mp4"
        if not path.exists():
            first, n = (1, 44) if key == "tie" else (45, 62)
            dst = REELS / f"{key}.mp4"
            sp.run(
                [
                    *FF,
                    "-framerate",
                    "24",
                    "-start_number",
                    str(first),
                    "-i",
                    RENDERS / "voyage28/pack/%04d.png",
                    "-frames:v",
                    str(n),
                    "-vf",
                    "setsar=1,vignette=PI/6",
                    *ENC,
                    dst,
                ],
                check=True,
            )
            return dst
    for v in ([28, 26, 25] if version == 28 else [26, 25]):
        path = RENDERS / f"voyage{v}/reels/{key}.mp4"
        if path.exists():
            return path
    raise FileNotFoundError(key)


def preview_scouts(plates):
    files = [encode(k, plates[k]) for k in SCOUTS]
    order = WORK / "scouts.ffconcat"
    order.write_text(
        "ffconcat version 1.0\n" + "".join(f"file '{p.relative_to(WORK)}'\n" for p in files)
    )
    tmp = WORK / "scouts.part.mp4"
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            order,
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    check(tmp, sum(plates[k][2] for k in SCOUTS))
    tmp.replace(MOVIES / "Orion-outbound-cycles-180.mp4")


def build(ambient):
    version = 26 if ambient else 28
    label = "v28-ambient" if ambient else "v28"
    directory = WORK / label
    directory.mkdir(exist_ok=True, parents=True)
    edit_list = timeline(version)
    coverage = sources()
    total = sum(edit_list.values())
    assert total == (8092 if ambient else 9222)
    assert set(coverage) - set(edit_list) == (
        {k for unit in ("yard", "orbit") for k in SETS[unit][2].split()} if ambient else set()
    )
    files = []
    with (directory / "sources.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["shot", "start", "frames", "angle", "source"])
        first = 0
        for key, n in edit_list.items():
            if key in coverage:
                assert coverage[key][2] == n
                path = encode(key, coverage[key], ambient and key in LABELS)
            else:
                path = retained(key, version)
            check(path, n)
            files.append(path)
            writer.writerow(
                [
                    key,
                    first,
                    n,
                    360 * SHUTTER if key in coverage else "",
                    str(path.relative_to(ROOT)),
                ]
            )
            first += n
    order = directory / "picture.ffconcat"
    order.write_text(
        "ffconcat version 1.0\n"
        + "".join(f"file '{os.path.relpath(f,directory)}'\n" for f in files)
    )
    original = MOVIES / f"Orion-voyage-{label}.mp4"
    if original.exists():
        check(original, total)
        tracks = ["-i", original, "-map_chapters", "1", "-c:a", "copy"]
    else:
        audio = RENDERS / f"voyage{label[1:]}/mix.wav"
        wav = probe(audio)[0][0]
        assert wav["sample_rate"] == "48000" and wav["channels"] == 2
        assert wav["time_base"] == "1/48000" and wav["duration_ts"] == total * 48000 // FPS
        tracks = [
            "-i",
            audio,
            "-i",
            RENDERS / f"voyage{version}/chapters.txt",
            "-map_chapters",
            "2",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
        ]
    dest = MOVIES / f"Orion-voyage-{label}-180.mp4"
    tmp = directory / "master.part.mp4"
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            order,
            *tracks,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    streams, chapters = check(tmp, total)
    a = next(s for s in streams if s["codec_type"] == "audio")
    assert int(a["sample_rate"]) == 48000 and abs(float(a["duration"]) - total / FPS) < 0.025
    if original.exists():
        assert chapters == probe(original)[1]

        def audio_hash(file):
            return sp.check_output(
                [*FF, "-i", file, "-map", "0:a:0", "-c", "copy", "-f", "hash", "-"]
            )

        assert audio_hash(original) == audio_hash(tmp)
    sp.run([*FF, "-i", tmp, "-f", "null", "-"], check=True)
    tmp.replace(dest)
    print("Verified", dest.name, total, len(chapters), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for key in sys.argv[1:]:
            encode(key, sources()[key])
    else:
        build(True)
        build(False)
