"""Conform cached chapters by stream copy. Reuse the two locked sections of V5."""

import sys, subprocess as sp, json, wave, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "voyage"))
import edit

FF = edit.FF
OUT = ROOT / "renders/voyage6"
REELS = OUT / "reels"
CACHE = OUT / "cache"
EP = OUT / "outbound"
OLD = ROOT / "renders/voyage5"
FILM = ROOT / "references/Orion-voyage-v6.mp4"
CLIP = ROOT / "references/Orion-outbound.mp4"
MOON = ROOT / "references/Orion-lunar-v6.mp4"
DOCK = ROOT / "references/Orion-docking.mp4"
PLAN = json.loads((HERE / "cuts.json").read_text())
NEW = [(q[0], 0, q[1] * 24) for q in PLAN]
MARKS = {r[0]: r[3] for r in PLAN if len(r) > 3}
ORIGINAL = list(edit.timeline())
FIRST = next(a for n, _, _, a, b in ORIGINAL if n == "scope")
LAST = next(a for n, _, _, a, b in ORIGINAL if n == "burn")
RECALL = next(a for n, _, _, a, b in edit.timeline(NEW) if n == "recall")
SECURE = next(b for n, _, _, a, b in edit.timeline(NEW) if n == "dock")
STATION = next(a for n, _, _, a, b in ORIGINAL if n == "surface")
CUT = []
for name, lo, hi in edit.CUT:
    if name == "burn":
        CUT.extend(NEW)
    CUT.append((name, 0, hi - lo) if name == "scope" else (name, lo, hi))


def cache_section(name, lo, hi, *, cache=CACHE):
    source = OLD / "picture.mp4"
    target = cache / (name + ".mp4")
    if not target.exists() or source.stat().st_mtime > target.stat().st_mtime:
        temp = target.with_suffix(".part.mp4")
        sp.run(
            [*FF, "-ss", str(lo / 24), "-i", source, "-frames:v", str(hi - lo), *edit.ENC, temp],
            check=True,
        )
        edit.check(temp, hi - lo)
        temp.replace(target)
    edit.check(target, hi - lo)
    return target


def mux(target, files, audio, metadata, frames, *, work=OUT, bitrate="192k"):
    with wave.open(str(audio), "rb") as f:
        assert f.getnframes() == frames * 2000 and f.getframerate() == 48000
    cache = work / "cache"
    cache.mkdir(exist_ok=True)
    order = cache / (target.stem + ".ffconcat")
    order.write_text(
        "ffconcat version 1.0\n" + "".join(f"file '{os.path.relpath(f,cache)}'\n" for f in files)
    )
    temp = work / (target.stem + ".part.mp4")
    chapters = ["-i", metadata, "-map_metadata", "2", "-map_chapters", "2"] if metadata else []
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            order,
            "-i",
            audio,
            *chapters,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            bitrate,
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    edit.check(temp, frames)
    temp.replace(target)


def excerpt(target, files, start, end):
    audio = CACHE / (target.stem + ".wav")
    with wave.open(str(OUT / "mix.wav"), "rb") as f, wave.open(str(audio), "wb") as sound:
        sound.setparams(f.getparams())
        f.setpos(start * 2000)
        sound.writeframes(f.readframes((end - start) * 2000))
    mux(target, files, audio, None, end - start)


def main():
    total = edit.lists(OUT, CUT, {**edit.CHAPTERS, **MARKS})
    count = edit.lists(EP, NEW, MARKS, "Orion | Outbound")
    for n, start, end in NEW:
        edit.check(REELS / (n + ".mp4"), end)
    chapter = [REELS / (r[0] + ".mp4") for r in NEW]
    mux(CLIP, chapter, OUT / "outbound.wav", EP / "chapters.txt", count)
    opening = cache_section("assembly", 0, FIRST)
    ending = cache_section("flight", LAST, ORIGINAL[-1][-1])
    scope = OUT / "scope.mp4"
    edit.check(scope, 145)
    flyby = OUT / "pass.mp4"
    folder = OUT / "graded/frames/pass"
    if not flyby.exists() or any(p.stat().st_mtime > flyby.stat().st_mtime for p in folder.glob("*.png")):
        sp.run(
            [
                *FF,
                "-framerate",
                "24",
                "-start_number",
                "28",
                "-i",
                folder / "%04d.png",
                "-vf",
                "scale=1440:600:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=0.82,vignette=PI/6",
                *edit.ENC,
                flyby,
            ],
            check=True,
        )
    edit.check(flyby, 84)
    mux(FILM, [opening, scope, flyby, *chapter, ending], OUT / "mix.wav", OUT / "chapters.txt", total)
    excerpt(MOON, [cache_section("station", STATION, FIRST), scope, flyby], STATION, LAST)
    recovery = [file for file, (_, _, _, a, b) in zip(chapter, edit.timeline(NEW)) if RECALL <= a and b <= SECURE]
    excerpt(DOCK, recovery, LAST + RECALL, LAST + SECURE)


if __name__ == "__main__":
    main()
