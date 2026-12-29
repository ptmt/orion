"""Make a compact illustrated breakdown from the actual theatrical cut."""

from io import BytesIO
import subprocess as sp
from PIL import Image, ImageDraw
from edit import OUT, FINAL, FPS, face, timeline, timecode

ROWS = [
    (
        "01",
        "Li Yan",
        "Her eyes move first. She turns, then looks down the ladder.",
        [("react", 5, "Alarm"), ("react", 21, "Head turn"), ("react", 50, "Looking down")],
    ),
    (
        "02",
        "Ilya",
        "He raises his hand to his temple. His fingers curl as he lowers his head.",
        [("dizzy", 3, "At the table"), ("dizzy", 17, "Hand to temple"), ("dizzy", 32, "Eyes shut")],
    ),
    (
        "03",
        "Mara",
        "She struggles to keep her head up and tries to turn. Camera 06 catches her fall.",
        [("stumble", 18, "Losing strength"), ("stumble", 45, "Turning away"), ("mara", 72, "Workshop")],
    ),
    (
        "04",
        "Call for help",
        "Three views of one movement. Li Yan presses the call button and her hand slips.",
        [
            ("reach", 16, "At the entrance"),
            ("call", 46, "Call received"),
            ("floor", 86, "At the threshold"),
        ],
    ),
    (
        "05",
        "Waking up",
        "Three weeks later, Mara’s eyelids flutter. She opens her eyes and looks around.",
        [("wake", 36, "First attempt"), ("iris", 85, "Breathing in"), ("wake", 129, "Looking around")],
    ),
]


def make():
    sheet = Image.new("RGB", (1584, 1728), "#10151c")
    draw = ImageDraw.Draw(sheet)
    draw.text((49, 29), "O R I O N     /     05", font=face(23, True), fill="#edb780")
    draw.text((1533, 30), "CLOSE-UPS     •     24 FPS", anchor="ra", font=face(19, True), fill="#a9baca")
    cut = {(name, t): a + t - start for name, start, end, a, _ in timeline() for t in range(start, end)}
    for index, (num, title, note, strip) in enumerate(ROWS):
        y = 87 + index * 325
        draw.line((49, y, 1534, y), fill="#354351", width=1)
        draw.text((49, y + 36), num, font=face(20, True), fill="#f7b976", anchor="lm")
        draw.text((110, y + 34), title, font=face(29), anchor="lm", fill="#f4f6fb")
        draw.text((1534, y + 35), note, font=face(19), anchor="rm", fill="#becbd9")
        for col, (reel, offset, label) in enumerate(strip):
            f = cut[reel, offset]
            data = sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    str(f / FPS),
                    "-i",
                    FINAL,
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=480:200:flags=lanczos",
                    "-c:v",
                    "png",
                    "-f",
                    "image2pipe",
                    "-",
                ]
            )
            x = 49 + 503 * col
            sheet.paste(Image.open(BytesIO(data)), (x, y + 69))
            draw.text((x, y + 292), timecode(f)[3:], font=face(17, True), anchor="lm", fill="#efbc84")
            draw.text((x + 120, y + 291), label, font=face(20), anchor="lm", fill="#eaf1f8")
    sheet.save(OUT / "coverage.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    make()
