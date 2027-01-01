"""Decode the deliverables, compare their edits and publish contact sheets."""

from conform import CUT, NEW, FILM, CLIP, MOON, MARKS, OUT, STATION, LAST, FIRST, OLD, PLAN, REELS, edit
from conform import DOCK, RECALL, SECURE
import json, subprocess as sp, zipfile
from PIL import Image, ImageChops, ImageStat, ImageDraw


def validate(path, n, marks):
    edit.check(path, n)
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_chapters", "-of", "json", path]
        )
    )
    video, audio = meta["streams"][:2]
    assert video["avg_frame_rate"] == "24/1" and float(video["start_time"]) == 0
    assert audio["channels"] == 2 and int(audio["sample_rate"]) == 48000
    assert abs(float(audio["duration"]) * 24 - n) < 0.1
    assert [(round(float(c["start_time"]) * 24), c["tags"]["title"]) for c in meta["chapters"]] == marks
    sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", path, "-map", "0:a", "-f", "null", "-"], check=True)


def proxy(file, w=120, h=50):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        file,
        "-vf",
        f"extractplanes=y,scale={w}:{h}",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as pipe:
        while data := pipe.stdout.read(w * h):
            yield Image.frombytes("L", (w, h), data)
        assert pipe.wait() == 0


def proof(file, cut, labels, dest, columns, *, edition="CUT  06", offsets=None, unit="SHOTS"):
    events = list(edit.timeline(cut))
    width = 396
    sheet = Image.new(
        "RGB", (columns * width + 44, 100 + ((len(events) + columns - 1) // columns) * 207), "#0a1119"
    )
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (30, 24),
        "O R I O N     /     " + ("OUTBOUND" if cut == NEW else edition),
        font=edit.face(24, True),
        fill="#ecc084",
    )
    draw.text(
        (sheet.width - 32, 26),
        f"{len(events)} {unit}    /    24 FPS",
        font=edit.face(19, True),
        fill="#a5bbc4",
        anchor="ra",
    )
    frames = {}
    for j, (name, lo, hi, a, b) in enumerate(events):
        offset = {
            "scope": 94,
            "pulse": 30,
            "plume": 24,
            "crust": 17,
            "miss": 43,
            "shutter": 65,
            "dock": 107,
            "wind": 114,
            **(offsets or {}),
        }.get(name, (b - a) // 2)
        assert 0 <= offset < b - a, (name, offset)
        frames[a + offset] = (j, name, a)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        file,
        "-vf",
        "scale=384:160",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as pipe:
        for i in range(events[-1][-1]):
            data = pipe.stdout.read(384 * 160 * 3)
            assert len(data) == 384 * 160 * 3
            if i in frames:
                j, name, a = frames[i]
                x = 29 + j % columns * width
                y = 78 + j // columns * 207
                sheet.paste(Image.frombytes("RGB", (384, 160), data), (x, y))
                draw.text(
                    (x + 4, y + 168), edit.timecode(a)[3:], font=edit.face(15, True), fill="#efb365"
                )
                draw.text(
                    (x + 102, y + 167), labels.get(name, name.title()), font=edit.face(17), fill="#e8f0f3"
                )
        assert not pipe.stdout.read(1) and pipe.wait() == 0
    sheet.save(dest, quality=95, subsampling=0)


def main():
    for path, cut, labels in [(FILM, CUT, {**edit.CHAPTERS, **MARKS}), (CLIP, NEW, MARKS)]:
        events = list(edit.timeline(cut))
        validate(path, events[-1][-1], [(a, labels[n]) for n, _, _, a, b in events if n in labels])
    validate(MOON, LAST - STATION, [])
    validate(DOCK, SECURE - RECALL, [])
    full = list(proxy(FILM))
    assert len(full) == sum(b - a for _, a, b in CUT)
    for path, start, n in [
        (MOON, STATION, LAST - STATION),
        (CLIP, LAST, sum(b for _, _, b in NEW)),
        (DOCK, LAST + RECALL, SECURE - RECALL),
    ]:
        clip = list(proxy(path))
        assert len(clip) == n
        err = max(
            ImageStat.Stat(ImageChops.difference(v, full[start + j])).mean[0] for j, v in enumerate(clip)
        )
        print(path.name, n, "frames, max edit difference", err, flush=True)
        assert err < 0.1
    for name, _, _, a, b in edit.timeline(CUT):
        assert any(ImageChops.difference(full[a], x).getbbox() for x in full[a + 1 : b]), name
    labels = {r[0]: r[2] for r in PLAN}
    proof(CLIP, NEW, labels, OUT / "outbound/boards.jpg", 3)
    proof(FILM, CUT, labels, OUT / "boards.jpg", 4)
    for cut, folder, audio, zipname in [
        (NEW, OUT / "outbound", "outbound.wav", "Orion-outbound"),
        (CUT, OUT, "mix.wav", "Orion-edit-v6"),
    ]:
        with zipfile.ZipFile(OUT / (zipname + ".zip"), "w") as archive:
            for n in sorted({i[0] for i in cut}):
                path = next(
                    p / (n + ".mp4") for p in (REELS, OUT, OLD / "reels") if (p / (n + ".mp4")).is_file()
                )
                archive.write(path, "reels/" + path.name)
            for item in ["edit.csv", "Orion.edl", "chapters.txt", "boards.jpg"]:
                archive.write(folder / item, item)
            archive.write(OUT / audio, "mix.wav")
        with zipfile.ZipFile(OUT / (zipname + ".zip")) as archive:
            assert archive.testzip() is None
    print(len(CUT), "shots. All checks passed.")


if __name__ == "__main__":
    main()
