"""One frame clock for picture, stereo, dialogue, access captions and chapters."""

import csv
from dataclasses import dataclass
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "crew"))
from timeline import AT as OLD, CUT as LENGTH, CHAPTERS, LINES, ROOT, R

OUT = R / "voyage30"
OUT.mkdir(exist_ok=True)
MOVIE = ROOT / "references/Orion-voyage-v30.mp4"


@dataclass(frozen=True)
class Shot:
    name: str
    start: int
    first: int
    length: int
    sound: int | None
    chapter: str

    @property
    def end(self):
        return self.start + self.length


shots = []
at = {}


def cut(name, first=0, end=None, *, sound=None, title=None):
    """In/out are zero based, end excluded. A sound override is absolute in Cut 29."""
    if end is None:
        end = LENGTH[name]
    if sound is None and name in OLD:
        sound = OLD[name] + first
    start = shots[-1].end if shots else 0
    assert name not in at and 0 <= first < end <= LENGTH.get(name, end)
    at[name] = start
    shots.append(
        Shot(
            name,
            start,
            first,
            end - first,
            sound,
            CHAPTERS.get(name, "") if title is None else title,
        )
    )


def run(first, last):
    names = list(OLD)
    for name in names[names.index(first) : names.index(last) + 1]:
        cut(name)


# The question comes before the factory. Stay tight through A07's first contact.
cut("still", 0, 56, title="The Rail")
cut("hall", 22)
cut("pickup", 7, 37)
cut("register", 16, 47)
cut("flush", 5)
cut("torque", 13, 79)
cut("datum", 12)
cut("upright", 9)
run("report", "tie")

# Carry the stripe through the fairing. Keep both sides of the transfer interlock.
cut("stack", 13, 49)
cut("ascent", 29, 65)
cut("shell", 6, 61)
cut("coast", 11, 50)
cut("unfold", 10)
cut("arrival", 21, 64)
cut("berth", 6)
cut("reach", 16, 57)
cut("free", 2)
cut("extract", 12, 50)
cut("traverse", 17, 56)
cut("locate", 15, 44)
cut("joint", 10, 50)
cut("lock", 4)
cut("clearance", 15, 45)
cut("middle", 14, 43)
cut("rim", 5)
cut("built", 9, 66)
cut("bay17", 8, 41)
cut("id17")
cut("seat17", 17, 61)
cut("pair", 14, 70)
cut("valve", 7)

# Kai speaks over Earth for one second before the vertical portrait appears.
cut("limb", 24, sound=OLD["limb"] + 48)
cut("hello", 24)
run("transferMap", "flight")
cut("signal", 0, 36, sound=OLD["taps22"])
run("yan22", "home23")

# Yan starts talking while the last strip of lunar ground is still outside.
cut("outpost18", 10, 60)
cut("pane18", 19, 127)
cut("prime20", 19, 147)
cut("limb17", 15, 78)
cut("hull17", 7, 43)
cut("course17", 10, sound=OLD["watch"] - 16)
cut("watch", 40)
run("yanview", "ilyaview")

# Leave a little of the search on Mara. Ilya sees the recomputation before we do.
cut("escort", 20, 98)
cut("unlock", 5, 65)
cut("launch", 12, 111)
cut("extend", 6, 91)
cut("wing", 30, 90)
cut("sweep", 24, 72)
cut("find", 0, 46, sound=OLD["speck"] - 24, title="Crossing Track")
cut("speck", 22, title="")
cut("slew", 0, 64)
cut("second")
cut("stone", 0, 64)
cut("solve", 25, 135)
cut("hazard", 8, 82)
cut("bow17", 10)
run("lift17", "crust")
cut("recoil", 0, 65)
cut("shut17")
cut("park17", 0, 56)
cut("update", 0, 74)
cut("wait", 0, 46, sound=OLD["update"] + 74)

# Show the recorded passage before giving the audience the all-clear.
# The tail of Ilya's line overlaps the first twelve frames of the return.
cut("near", 12)
cut("miss19", 0, 84)
cut("clear")
cut("inbound")
run("reverse", "alone21")

# D6 to D1. Enter cabin 02 with the player already running.
cut("burn21", 0, 68)
cut("optics")
cut("climb", 17)
run("gym", "ward")
cut("mess", 0, 73)
cut("lake", 36)
run("memory", "react")
cut("shaft", 6, 59)
cut("brace", 6)
cut("run", 5, 62)
cut("pause", 7)
cut("dizzy", 5)
run("ilya", "mara")
cut("landing", 6)
run("grip17", "wrist17")
cut("black", 0, 12)
run("sent17", "lift")
cut("haul")
cut("cot", 8, 51)
cut("berths", 0, 43)
run("rail17", "depart21")

# Match the drifting bag across decks. Hold past the second contact.
cut("place", 0, 84, title="Apricots")
cut("offer", 0, 56)
cut("listen", 0, 48)
cut("reply", 0, 83)
total = shots[-1].end
chapters = [(s.start, s.chapter) for s in shots if s.chapter]


def tc(f):
    return f"{f//1440:02}:{f//24%60:02}:{f%24:02}"


def stamp(f):
    ms = round(f * 1000 / 24)
    return f"00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}"


# Picture and sound edits can cross a reel boundary. Map lines by their audio.
def sound_frames():
    stream = []
    for shot in shots:
        if shot.sound is None:
            stream.extend([None] * shot.length)
        else:
            stream.extend(range(shot.sound, shot.sound + shot.length))
    stream[at["inbound"] : at["inbound"] + 12] = range(OLD["near"], OLD["near"] + 12)
    return stream


def cues():
    stream = sound_frames()
    for key, offset, who, a, b, line in LINES:
        src = OLD[key] + offset
        n = round((b - a) * 24)
        start = stream.index(src)
        assert stream[start : start + n] == list(range(src, src + n)), (who, key)
        yield start, start + n, who.upper() + "  " + line.replace("|", "\n")
    for key, offset, n, label in [
        ("still", 8, 33, "Two knocks on metal"),
        ("signal", 7, 28, "Two taps"),
        ("listen", 8, 33, "Two knocks on metal"),
        ("reply", 34, 35, "Two taps"),
    ]:
        yield at[key] + offset, at[key] + offset + n, f"[{label}]"


def export():
    with (OUT / "edit.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["reel", "in", "out", "timeline_in", "timeline_out", "chapter", "sound_in_v29"]
        )
        for s in shots:
            writer.writerow(
                [s.name, s.first, s.first + s.length, s.start, s.end, s.chapter, s.sound]
            )
    with (OUT / "chapters.txt").open("w") as f:
        print(";FFMETADATA1\ntitle=Orion • Two Taps", file=f)
        for (start, title), (end, _) in zip(chapters, chapters[1:] + [(total, "")]):
            print(f"[CHAPTER]\nTIMEBASE=1/24\nSTART={start}\nEND={end}\ntitle={title}", file=f)
            print(tc(start), title)
    with (OUT / "captions.srt").open("w") as f:
        previous = 0
        for i, (start, end, text) in enumerate(sorted(cues()), 1):
            assert previous <= start < end <= total, text
            print(f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n", file=f)
            previous = end
    print(len(shots), "reels", total, "frames", tc(total))


if __name__ == "__main__":
    export()
