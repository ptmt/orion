"""Conform model renders to 24 fps. Cut points are zero-based, end exclusive."""

import argparse
import csv
from pathlib import Path
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
EXTERIORS = ROOT / "renders/voyage2"
OUT = ROOT / "renders/voyage5"
REELS = OUT / "reels"
FINAL = ROOT / "references/Orion-voyage-v5.mp4"
SCENE = ROOT / "references/Orion-incident-v5.mp4"
FPS, W, H = 24, 1440, 600
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
ENC = [
    "-an",
    "-c:v",
    "libx264",
    "-preset",
    "fast",
    "-crf",
    "15",
    "-pix_fmt",
    "yuv420p",
    "-movflags",
    "+faststart",
]
# Allow only the original local renders. In particular no composite lunar plates.
MOVIES = {
    **{n: f"renders/cinema/Orion-{n}.mp4" for n in ("shield", "burn")},
    "weld": "renders/assembly/Orion-weld.mp4",
    "surface": "renders/voyage2/surface.mp4",
    "scope": "renders/lunar/zenith/telescope-daylight.mp4",
    "stern": "references/Orion-stern-4K.mp4",
    "console": "references/Orion-console.mp4",
}
# First file number and frame count, including trim handles.
EXISTING = {"pair": (1, 92), "fleet": (1, 84)}
PASSES = {
    **EXISTING,
    "bolt": (8, 62),
    "wave": (142, 52),
    "clamp": (51, 62),
    "valve": (1, 42),
    "pass": (28, 84),
    "depart": (1, 132),
}
ROOMS = dict(
    order=62,
    brace=48,
    stumble=53,
    call=108,
    lower=86,
    pause=66,
    dizzy=58,
    rungs=73,
    entry=63,
    reach=108,
    drip=84,
    therapy=116,
    wake=156,
    iris=156,
    power=34,
    react=59,
    backup=76,
    haul=30,
    cot=81,
    optics=80,
    climb=98,
    gym=68,
    ward=78,
    mess=86,
    lake=75,
    ladder=64,
    glasses=64,
    dose=56,
    ilya=48,
    spoon=48,
    run=81,
    memory=52,
    mara=82,
    floor=108,
    lift=121,
    refuge=99,
)

# Retain the full time base on each pair of cameras. Cut on movement.
CUT = [
    ("shield", 0, 94),
    ("bolt", 0, 62),
    ("wave", 0, 52),
    ("clamp", 0, 58),
    ("weld", 28, 66),
    ("pair", 0, 90),
    ("valve", 0, 42),
    ("fleet", 11, 76),
    ("surface", 14, 132),
    ("scope", 21, 166),
    ("pass", 0, 84),
    ("burn", 106, 192),
    ("optics", 4, 76),
    ("climb", 5, 95),
    ("gym", 6, 42),
    ("ward", 4, 58),
    ("mess", 6, 75),
    ("lake", 0, 43),
    ("memory", 10, 52),
    ("ladder", 0, 34),
    ("glasses", 34, 64),
    ("dose", 4, 45),
    ("power", 0, 34),
    ("order", 0, 50),
    ("react", 0, 58),
    ("lower", 6, 77),
    ("brace", 0, 48),
    ("run", 0, 81),
    ("pause", 0, 65),
    ("dizzy", 0, 58),
    ("ilya", 0, 18),
    ("spoon", 18, 48),
    ("stumble", 0, 53),
    ("mara", 0, 82),
    ("rungs", 0, 64),
    ("entry", 0, 55),
    ("reach", 0, 24),
    ("call", 24, 58),
    ("floor", 58, 108),
    ("backup", 0, 67),
    ("lift", 0, 118),
    ("haul", 0, 30),
    ("cot", 23, 80),
    ("refuge", 0, 82),
    ("drip", 0, 65),
    ("therapy", 0, 116),
    ("wake", 0, 55),
    ("iris", 55, 102),
    ("wake", 102, 156),
    ("stern", 19, 112),
    ("console", 383, 480),
    ("depart", 0, 132),
]
CHAPTERS = dict(
    shield="Shield Assembly",
    clamp="Orbital Assembly and Refueling",
    surface="Lunar Flyby",
    burn="Six Decks",
    dose="Gamma-Ray Burst",
    refuge="Cell Therapy",
    stern="Engine Cutoff",
)
LABELS = {
    "shield": ("EARTH     /     SHIELD ASSEMBLY", "O R I O N"),
    "pair": ("STARSHIP  52 m     /     ORION  115 m", "Propellant Transfer"),
    "surface": ("MOON", "Far Side Station"),
    "burn": ("MISSION DAY 1,878", "Aboard Orion"),
    "wake": ("MISSION DAY 1,899", "Three Weeks Later"),
    "stern": ("MISSION DAY 1,944", "Engine Cutoff"),
    "depart": ("BOUND FOR ALPHA CENTAURI A", "0.50 c"),
}


# Elapsed ship time on the first frame of each continuous action.
# Subsequent angles share the same clock until the next jump.
CLOCKS = {
    "react": (6, "D1"),
    "lower": (37, "D2"),
    "brace": (72, "D5"),
    "pause": (111, "D3"),
    "dizzy": (148, "D3"),
    "stumble": (223, "D6"),
    "rungs": (261, "D4"),
    "entry": (307, "D4"),
}


def timecode(f):
    return f"{f//86400:02}:{f//1440%60:02}:{f//24%60:02}:{f%24:02}"


def timeline(cut=CUT):
    t = 0
    for name, start, end in cut:
        yield name, start, end, t, t + end - start
        t += end - start


def lists(output=OUT, cut=CUT, markers=CHAPTERS, title="Orion"):
    output.mkdir(parents=True, exist_ok=True)
    edl = ["TITLE: ORION VOYAGE", "FCM: NON-DROP FRAME", ""]
    chapters = []
    with (output / "edit.csv").open("w", newline="") as file:
        table = csv.writer(file)
        table.writerow(["reel", "in", "out", "timeline_in", "timeline_out", "chapter"])
        for i, (name, start, end, a, b) in enumerate(timeline(cut), 1):
            if name in markers:
                chapters.append((a, markers[name]))
            table.writerow([name, start, end, a, b, markers.get(name, "")])
            times = " ".join(map(timecode, (start, end, a, b)))
            edl.extend(
                [f"{i:03}  {name.upper():8} V     C        {times}", f"* FROM CLIP NAME: {name}.mp4", ""]
            )
    (output / "Orion.edl").write_text("\n".join(edl))
    entries = [";FFMETADATA1", f"title={title}"]
    for (a, title), (end, _) in zip(chapters, chapters[1:] + [(b, None)]):
        entries.extend(["[CHAPTER]", "TIMEBASE=1/24", f"START={a}", f"END={end}", f"title={title}"])
    (output / "chapters.txt").write_text("\n".join(entries) + "\n")
    print(timecode(b), b, "frames", flush=True)
    return b


def check(path, n):
    probe = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,r_frame_rate,nb_frames",
            "-of",
            "csv=p=0",
            path,
        ],
        text=True,
    ).strip()
    if probe != f"{W},{H},24/1,{n}":
        raise ValueError(f"{path}: {probe}, expected {n} frames")


def conform(name):
    dest = REELS / (name + ".mp4")
    vf = [f"scale={W}:{H}:flags=lanczos", "setsar=1"]
    if name in MOVIES:
        source = ROOT / MOVIES[name]
        inputs = ["-i", source]
        n = int(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=nb_frames",
                    "-of",
                    "csv=p=0",
                    source,
                ]
            )
        )
        stamp = source.stat().st_mtime
    else:
        location = OUT
        if name in PASSES:
            location = EXTERIORS if name in EXISTING else ROOT / "renders/voyage4"
            if name == "pass":
                location /= "graded"
        folder = location / "frames" / name
        if name in PASSES:
            first, n = PASSES[name]
            ext = "png"
        else:
            first, n, ext = 0, ROOMS[name], "jpg"
        stamp = max((folder / f"{f:04}.{ext}").stat().st_mtime for f in range(first, first + n))
        inputs = ["-framerate", "24", "-start_number", str(first), "-i", folder / ("%04d." + ext)]
    if dest.exists() and dest.stat().st_mtime > stamp:
        check(dest, n)
        return
    if name in PASSES:
        vf += ["eq=contrast=1.05:saturation=0.82", "vignette=PI/6"]
    if name == "stern":
        vf += ["hue=h=25:s=0.93"]
    if name == "scope":
        vf = ["scale=1440:810:flags=lanczos", "crop=1440:600", "setsar=1"]
    if name in ROOMS:
        vf += ["eq=contrast=1.045:saturation=0.88"]
    print("Conform", name, n, flush=True)
    tmp = dest.with_suffix(".part.mp4")
    sp.run([*FF, *inputs, "-vf", ",".join(vf), "-frames:v", str(n), *ENC, tmp], check=True)
    check(tmp, n)
    tmp.replace(dest)


def face(size, mono=False):
    for path in (
        ("/System/Library/Fonts/Menlo.ttc", "DejaVuSansMono.ttf")
        if mono
        else ("/System/Library/Fonts/HelveticaNeue.ttc", "DejaVuSans.ttf")
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    raise RuntimeError("Install DejaVu Sans")


def label(name):
    tag, line = LABELS[name]
    plate = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(plate)
    draw.ellipse((-380, 365, 635, 816), fill=(0, 5, 12, 164))
    plate = plate.filter(ImageFilter.GaussianBlur(83))
    draw = ImageDraw.Draw(plate)
    draw.rectangle((74, 469, 99, 471), fill="#ffab60")
    draw.text((112, 470), tag, font=face(18, True), anchor="lm", fill="#ffcd94")
    draw.text((73, 512), line, font=face(39), anchor="lm", fill="#f8fbff")
    return plate


FEEDS = {"power": "05", "run": "05", "mara": "06", "lift": "06"}


def clock_plate(seconds, deck):
    tile = Image.new("RGBA", (248, 41))
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle((0, 0, 245, 40), radius=3, fill=(4, 12, 22, 148))
    draw.rectangle((0, 2, 2, 38), fill="#f39757")
    draw.text(
        (14, 20), f"+{seconds//60:02}:{seconds%60:02}", font=face(23, True), anchor="lm", fill="#ffffff"
    )
    draw.text((229, 21), f"DECK  {deck[1]}", font=face(16, True), anchor="rm", fill="#c2dae8")
    return tile


def recorder(frame, name, offset):
    draw = ImageDraw.Draw(frame)
    for x, sx in [(34, 1), (W - 34, -1)]:
        for y, sy in [(23, 1), (H - 23, -1)]:
            draw.line([(x + sx * 29, y), (x, y), (x, y + sy * 18)], fill="#afbcbf", width=2)
    if offset % 24 < 17:
        draw.ellipse((W - 242, 44, W - 230, 56), fill="#f77c64")
    draw.text(
        (W - 51, 51),
        f"REC   /   CAM {FEEDS[name]}",
        font=face(19, True),
        anchor="rm",
        fill="#f3fcff",
        stroke_width=1,
        stroke_fill="#1f2e36",
    )


def assemble(n):
    sheet = Image.new("RGB", (4 * 360, ((len(CUT) + 3) // 4) * 174), (12, 17, 24))
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb24"]
    with sp.Popen(
        [*FF, *raw, "-s", f"{W}x{H}", "-r", "24", "-i", "-", *ENC, OUT / "picture.mp4"], stdin=sp.PIPE
    ) as writer:
        clock = None
        for index, (name, start, end, a, b) in enumerate(timeline()):
            if name in CLOCKS:
                seconds, deck = CLOCKS[name]
                clock = seconds * FPS - a
            elif name == "backup":
                clock = None
            tile = None
            title = label(name) if name in LABELS and not (name == "wake" and start) else None
            cmd = [
                *FF,
                "-ss",
                str(start / FPS),
                "-i",
                REELS / (name + ".mp4"),
                "-frames:v",
                str(end - start),
                *raw,
                "-",
            ]
            with sp.Popen(cmd, stdout=sp.PIPE) as reader:
                for t in range(a, b):
                    buf = reader.stdout.read(W * H * 3)
                    if len(buf) != W * H * 3:
                        raise EOFError((name, t))
                    frame = Image.frombytes("RGB", (W, H), buf)
                    if clock is not None:
                        if tile is None or (t + clock) % FPS == 0:
                            tile = clock_plate((t + clock) // FPS, deck)
                        frame.paste(tile, (54, 34), tile)
                    if name in FEEDS:
                        recorder(frame, name, t - a)
                    if name == "wake" and end == ROOMS[name] and t >= b - 15:
                        frame = frame.point(lambda v: v * (b - t - 1) / 15)
                    elif name == "stern" and t < a + 11:
                        frame = frame.point(lambda v: v * (t - a) / 11)
                    if title:
                        fade = min(1, (t - a) / 9, (min(b, a + 86) - t) / 9)
                        if fade > 0:
                            frame = Image.blend(
                                frame,
                                Image.alpha_composite(frame.convert("RGBA"), title).convert("RGB"),
                                fade,
                            )
                    if t < 10 or t >= n - 18:
                        frame = frame.point(lambda v: v * min(1, t / 10, (n - 1 - t) / 18))
                    if t == (a + b) // 2:
                        x, y = index % 4 * 360, index // 4 * 174
                        sheet.paste(frame.resize((358, 149)), (x, y))
                        ImageDraw.Draw(sheet).text(
                            (x + 7, y + 152),
                            f"{timecode(a)}    {name.upper()}",
                            font=face(13, True),
                            fill="#cbd5df",
                        )
                    writer.stdin.write(frame.tobytes())
                if reader.wait():
                    raise RuntimeError(name)
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError("Encoder failed")
    sheet.save(OUT / "boards.jpg", quality=93)
    check(OUT / "picture.mp4", n)


def incident():
    # Keep the exact picture edits and sample boundaries. Include the two
    # pre-alarm views of the ladder to establish the direction of travel.
    starts = {name: a for name, _, _, a, _ in timeline()}
    a, b = starts["ladder"], starts["stern"]
    length = b - a
    tmp = OUT / "incident.mp4"
    sp.run(
        [
            *FF,
            "-ss",
            str(a / FPS),
            "-i",
            OUT / "picture.mp4",
            "-ss",
            str(a / FPS),
            "-i",
            OUT / "mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-t",
            str(length / FPS),
            "-vf",
            "fade=in:s=0:n=9",
            "-af",
            f"afade=in:d=0.25,afade=out:st={length/FPS-.4}:d=0.39",
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    check(tmp, length)
    tmp.replace(SCENE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lists", action="store_true")
    parser.add_argument("--reels", nargs="+", choices=[*MOVIES, *ROOMS, *PASSES])
    args = parser.parse_args()
    n = lists()
    if args.lists:
        return
    REELS.mkdir(exist_ok=True)
    for name in args.reels or list(dict.fromkeys(row[0] for row in CUT)):
        conform(name)
    if args.reels:
        return
    import wave

    with wave.open(str(OUT / "mix.wav"), "rb") as mix:
        if mix.getnframes() * FPS != n * mix.getframerate():
            raise ValueError("Rebuild mix.wav after changing the edit length")
    assemble(n)
    tmp = OUT / "master.mp4"
    sp.run(
        [
            *FF,
            "-i",
            OUT / "picture.mp4",
            "-i",
            OUT / "mix.wav",
            "-i",
            OUT / "chapters.txt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    check(tmp, n)
    tmp.replace(FINAL)
    incident()


if __name__ == "__main__":
    main()
