"""Lighting continuity sheet drawn from the delivered H.264 frames."""

import subprocess as sp
from PIL import Image, ImageDraw

PAIRS = [
    ((845, "D1", "Earthrise at the desks"), (1931, "D1", "Last light over the Moon")),
    ((969, "D6", "Camera service"), (6345, "D6", "Loss of main power")),
    ((5432, "D5", "Morning run"), (5852, "D5", "Last seconds on bus A")),
    ((5561, "D3", "The shared table"), (6295, "D3", "Emergency lights")),
    ((5656, "D2", "A recording from home"), (6024, "D2", "Down the shaft")),
    ((6999, "D4", "Night watch"), (7412, "B1", "Three weeks later")),
]


def sheet(movie, destination, edit):
    board = Image.new("RGB", (1512, 2184), "#0d161c")
    pen = ImageDraw.Draw(board)
    pen.text(
        (28, 20),
        "O R I O N    /    L I V I N G   A B O A R D",
        font=edit.face(24, True),
        fill="#edbc8e",
    )
    pen.text(
        (1483, 21),
        "INTERIOR LIGHTING    /    CUT 24",
        anchor="ra",
        font=edit.face(20, True),
        fill="#adc4ca",
    )
    for row, pair in enumerate(PAIRS):
        for col, (frame, station, description) in enumerate(pair):
            x, y = 28 + 736 * col, 74 + row * 349
            data = sp.check_output(
                [
                    *edit.FF,
                    "-ss",
                    str(frame / 24),
                    "-i",
                    movie,
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=720:300:flags=lanczos",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            board.paste(Image.frombytes("RGB", (720, 300), data), (x, y))
            pen.text(
                (x + 3, y + 310), station, font=edit.face(20, True), fill="#edbc8e"
            )
            pen.text((x + 52, y + 308), description, font=edit.face(21), fill="#eaf0ee")
            pen.text(
                (x + 715, y + 310),
                edit.timecode(frame)[3:],
                font=edit.face(18, True),
                fill="#adc4ca",
                anchor="ra",
            )
    board.save(destination)


if __name__ == "__main__":
    from cut24 import MASTER, OUT, edit

    sheet(MASTER, OUT / "interiors.png", edit)
