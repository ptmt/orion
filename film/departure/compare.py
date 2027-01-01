"""Frame-aligned lighting comparisons. The station insert shifts Cut 21 by 264 frames."""

from cut21 import prev, MASTER, OUT, CUT, LENGTH, at, edit, Image, ImageDraw, sp
from pathlib import Path
import io


def still(source, frame):
    png = sp.check_output(
        [
            *edit.FF,
            "-ss",
            str(frame / 24),
            "-i",
            source,
            "-frames:v",
            "1",
            "-c:v",
            "png",
            "-f",
            "image2pipe",
            "-",
        ]
    )
    return Image.open(io.BytesIO(png)).convert("RGB")


def board():
    sheet = Image.new("RGB", (1496, 1456), "#0a1119")
    pen = ImageDraw.Draw(sheet)
    for x, label, col in [
        (20, "CUT 20     /     PREVIOUS", "#a9baca"),
        (756, "CUT 21     /     INSPECTION LIGHTS AND RADIATORS", "#89e0d7"),
    ]:
        pen.text((x, 25), label, font=edit.face(20, True), fill=col)
    for n, (name, offset, title) in enumerate(
        [
            ("alone", 111, "01     DAY 72      /     127 AU FLOWN"),
            ("burn", 54, "02     DAY 1,878   /     TANK INSPECTION"),
            ("stern", 68, "03     DAY 1,944   /     BEFORE CUTOFF"),
            ("depart", 10, "04     DAY 1,944   /     AFTER CUTOFF"),
        ]
    ):
        y = 64 + n * 346
        pen.text((20, y + 10), title, font=edit.face(17, True), fill="#ffbf79")
        for x, path, frame in [
            (20, prev.MASTER, at(prev.CUT, name)),
            (756, MASTER, at(CUT, name + "21")),
        ]:
            sheet.paste(
                still(path, frame + offset).resize(
                    (720, 300), Image.Resampling.LANCZOS
                ),
                (x, y + 37),
            )
    sheet.save(OUT / "lighting.png")


def movie():
    # Keep both versions at the source frame rate. The console is common.
    clips = []
    for name in ("alone", "burn", "stern", "depart"):
        dest = OUT / "cache" / (name + "-pair.mp4")
        args = []
        for path, frame in [
            (prev.MASTER, at(prev.CUT, name)),
            (MASTER, at(CUT, name + "21")),
        ]:
            args += ["-ss", str(frame / 24), "-i", path]
        strip = Image.new("RGB", (56, 800), "#0b151d")
        pen = ImageDraw.Draw(strip)
        for pos, label, color in [(180, "20", "#c9d4db"), (580, "21", "#89e0d7")]:
            pen.text(
                (28, pos), "CUT", font=edit.face(16, True), anchor="mm", fill=color
            )
            pen.text(
                (28, pos + 31), label, font=edit.face(23, True), anchor="mm", fill=color
            )
        strip.save(OUT / "cache" / "versions.png")
        sp.run(
            [
                *edit.FF,
                *args,
                "-i",
                OUT / "cache/versions.png",
                "-filter_complex",
                "[0:v]scale=960:400,setsar=1[a];[1:v]scale=960:400,setsar=1[b];[a][b]vstack,pad=1016:800:56:0[c];[c][2:v]overlay=0:0[out]",
                "-map",
                "[out]",
                "-frames:v",
                str(LENGTH[name]),
                *edit.ENC,
                dest,
            ],
            check=True,
        )
        clips.append(dest)
    (OUT / "cache/pairs.txt").write_text("".join(f"file '{p.name}'\n" for p in clips))
    dst = OUT / "Orion-lighting-compare.mp4"
    sp.run(
        [
            *edit.FF,
            "-f",
            "concat",
            "-i",
            OUT / "cache/pairs.txt",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            dst,
        ],
        check=True,
    )
    count = int(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_entries",
                "stream=nb_frames",
                "-of",
                "csv=p=0",
                dst,
            ]
        )
    )
    assert count == 455


if __name__ == "__main__":
    board()
    movie()
