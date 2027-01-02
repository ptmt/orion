"""Release both picture edits from verified exterior plates. Run from the repository root."""

import json
import os
from pathlib import Path
import subprocess as sp
import time
from exposure import ROOT, WORK
from sets import source_path, SETS, SCOUTS
from finish_cut import sources, build, GRADE, validate, encode, preview_scouts

HERE = Path(__file__).parent.resolve()
BLENDER = Path(os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender"))
PY = Path(
    os.environ.get("BLENDER_PYTHON", BLENDER.parents[1] / "Resources/5.2/python/bin/python3.13")
)


def blender(script, *args):
    sp.run(
        [
            BLENDER,
            "-b",
            "--factory-startup",
            "--offline-mode",
            "--disable-autoexec",
            "-t",
            "8",
            "--python-exit-code",
            "1",
            "-P",
            HERE / script,
            "--",
            *args,
        ],
        check=True,
        cwd=ROOT,
    )


def stage_scouts(plates):
    dependencies = [
        source_path("ignite"),
        HERE / "scouts.py",
        ROOT / "film/inserts/capture.py",
        ROOT / "film/inserts/stage.py",
    ]
    latest = max(p.stat().st_mtime for p in dependencies)
    for shot in SCOUTS:
        name, _, count = plates[shot]
        path = source_path(name)
        # Rewriting a cut with the same timing must not invalidate hours of renders.
        profile = WORK / "frames" / name / "profile.json"
        if profile.exists():
            retimed = json.loads(profile.read_text())["end"] != count
        else:
            retimed = not path.exists() or path.stat().st_mtime < (
                ROOT / "renders/voyage28/edit.csv"
            ).stat().st_mtime
        if not path.exists() or path.stat().st_mtime < latest or retimed:
            blender("scouts.py", shot)


def expose(name):
    # Use one Blender process per set to release GPU allocations between scenes.
    for attempt in range(3):
        try:
            blender("cycles.py", name)
            break
        except sp.CalledProcessError:
            if attempt == 2:
                raise
            time.sleep(20)
    frames = validate(name)
    if name in GRADE:
        output = WORK / "graded" / name
        processor = ROOT / (
            "film/voyage/daylight.py" if name == "flight" else "film/departure/finish.py"
        )
        latest = max(p.stat().st_mtime for p in (processor, HERE / "grade.py"))
        if any(
            not (output / p.name).exists()
            or (output / p.name).stat().st_mtime < max(latest, p.stat().st_mtime)
            for p in frames.glob("????.png")
        ):
            blender("grade.py", name)


def main():
    WORK.mkdir(exist_ok=True, parents=True)
    plates = sources()
    stage_scouts(plates)
    blender("check_sets.py")
    scouts = ["scout_" + shot for shot in SCOUTS]
    for name in scouts:
        expose(name)
    preview_scouts(plates)
    sp.run([PY, HERE / "optical.py"], check=True, cwd=ROOT)
    for name in SETS:
        if name in scouts:
            continue
        expose(name)
        for k, plate in plates.items():
            if plate[0] == name:
                encode(k, plate)
    build(True)
    build(False)


if __name__ == "__main__":
    main()
