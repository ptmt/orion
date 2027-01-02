"""One 24 fps clock for Cut 29, captions, score and the three short transmissions."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "renders"
OUT = R / "voyage29"
OUT.mkdir(exist_ok=True)
MOVIE = ROOT / "references/Orion-voyage-v29.mp4"
with (R / "voyage28/edit.csv").open() as f:
    OLD = {r["reel"]: r for r in csv.DictReader(f)}

# Insert before the named negative. The station release and the ignition
# contacts play at their original speed and keep their original sync.
BEFORE = {
    "release21": [
        ("hello", 120),
        ("transferMap", 144),
        ("tube", 72),
        ("passage", 72),
        ("hatch", 72),
        ("seal", 108),
    ],
    "desks22": [("school", 96), ("link", 108)],
    "taps22": [("nav", 96), ("flight", 96)],
    "earth": [("replay", 96)],
    "alone21": [("crossed", 96), ("sister", 114), ("sun", 108), ("open", 192)],
}
CHAPTERS = {k: r["chapter"] for k, r in OLD.items() if r["chapter"]}
CHAPTERS.update(hello="All Four Aboard", replay="Goodbye, Sol")
CUT = {}
AT = {}
N = 0
for k, row in OLD.items():
    for name, length in [*BEFORE.get(k, []), (k, int(row["out"]))]:
        AT[name] = N
        CUT[name] = length
        N += length

# Each voice file contains dry takes separated by silence. The first
# two callouts use the distinct low register as the ship's automatic log.
RECORDINGS = {
    "Kai": "music-27s-403ffa806d0e",
    "Mara": "music-22s-1f73672d792d",
    "Ilya": "music-22s-c4f6c6123be9",
    "Li Yan": "music-22s-4ed7c2bb30ba",
}
RECORDINGS["Orion"] = RECORDINGS["Li Yan"]
# Anchor, frame offset, speaker, source seconds and caption.
LINES = [
    (
        "report",
        5,
        "Mara",
        0.10,
        4.76,
        "I told Mum I'd wave. She said, “With both hands,|so I know it's you.”",
    ),
    ("hello", 2, "Kai", 0.10, 4.95, "Hey, it's Kai. You asked how we get in.|I had to ask too."),
    ("tube", 12, "Mara", 5.1, 8.85, "Kai, grab the orange rail. Mind your head."),
    ("hatch", -9, "Ilya", 0.75, 3.8, "You can put the camera down now, Kai."),
    ("seal", 8, "Orion", 0.12, 4.0, "Station Four, this is Orion. All four aboard."),
    ("release21", 14, "Kai", 5.2, 9.95, "That's my last ride home.|And I just sent it back."),
    ("school", 4, "Kai", 10.18, 14.05, "My little sister got the whole school up for this."),
    ("link", 18, "Orion", 4.43, 10.26, "Earth, we're taking the first human crew|to another star."),
    ("nav", 0, "Ilya", 4.93, 8.73, "Every person who's ever lived is back there."),
    ("flight", 0, "Ilya", 9.05, 12.95, "Well, except for the four of us."),
    ("gravity23", -45, "Li Yan", 10.75, 12.89, "Start the drive."),
    ("lens22", 4, "Mara", 9.31, 13.18, "I can feel it through the soles of my feet."),
    ("watch", 27, "Li Yan", 13.28, 17.29, "That's the last time the Moon will light this room."),
    (
        "speck",
        4,
        "Mara",
        13.58,
        17.59,
        "Hold that picture. There.|See it moving against the stars?",
    ),
    ("second", 0, "Ilya", 13.48, 16.47, "Wait for the second bearing."),
    ("clear", 2, "Ilya", 17.45, 21.69, "Clear. I think I forgot to breathe."),
    ("crossed", -6, "Li Yan", 17.56, 21.91, "We've crossed the heliopause. Look back."),
    ("sister", 2, "Kai", 14.29, 18.75, "She wants a selfie with the sun. Hang on."),
    ("sun", 0, "Kai", 18.98, 22.94, "I'm in the way. Here, you take it."),
    ("open", 93, "Mara", 18.02, 21.79, "Leave it running a little longer."),
    ("gym", -34, "Kai", 23.19, 26.99, "Five years, and I'm still running past Florida."),
]


def captions():
    def stamp(frame):
        ms = round(frame * 1000 / 24)
        return f"00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}"

    end = 0
    for i, (k, offset, who, a, b, line) in enumerate(LINES, 1):
        start = AT[k] + offset
        assert start >= end, (k, who)
        end = start + round((b - a) * 24)
        assert end <= N
        yield f"{i}\n{stamp(start)} --> {stamp(end)}\n{who.upper()}  {line.replace('|',chr(10))}\n\n"


def export():
    with (OUT / "edit.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(["reel", "in", "out", "timeline_in", "timeline_out", "chapter"])
        for k, n in CUT.items():
            writer.writerow([k, 0, n, AT[k], AT[k] + n, CHAPTERS.get(k, "")])
    (OUT / "captions.srt").write_text("".join(captions()))
    with (OUT / "chapters.txt").open("w") as f:
        print(";FFMETADATA1\ntitle=Orion • Four Aboard", file=f)
        marks = [(AT[k], CHAPTERS[k]) for k in CUT if k in CHAPTERS]
        for (start, title), (end, _) in zip(marks, marks[1:] + [(N, "")]):
            print(f"[CHAPTER]\nTIMEBASE=1/24\nSTART={start}\nEND={end}\ntitle={title}", file=f)
            print(f"{start//1440:02}:{start//24%60:02}:{start%24:02} {title}")
    print(N, "frames", len(CUT), "shots")


if __name__ == "__main__":
    export()
