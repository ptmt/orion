"""Native photography of the original Blender performances."""

from pathlib import Path
import bpy, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import OLD, R, PEOPLE, actor, coiffure, setup, shoot

SHOTS = {
    "wave": ([(142, 193)], [168]),
    "shield": ([(1, 94)], [51]),
    "decks": ([(1, 276)], [27, 78, 109, 156, 203, 242]),
    "gravity": ([(1, 120)], [67]),
    "returning": ([(1, 60)], [30]),
    "watch": ([(1, 132)], [46]),
    "portrait": ([(1, 120)], [13, 85]),
    "awake": ([(1, 47)], [23]),
    "alarm": ([(1, 158)], [32]),
    "console": ([(384, 480)], [429]),
    "descent": ([(1, 110), (136, 190)], [46, 81, 151]),
    "grip": ([(111, 135)], [120]),
    "contact": ([(1, 146)], [10, 37, 96]),
    "ward": ([(1, 52), (92, 138)], [24, 111]),
    "bedside": ([(1, 211)], [15, 66, 136, 179]),
}


def render(name, proof):
    path = {
        "wave": R / "voyage4/wave.blend",
        "shield": R / "cinema/shield/Orion-shield.blend",
    }.get(name, OLD / (name + ".blend"))
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    setup(s, proof, name in {"portrait", "awake", "decks", "wave"})
    if name in {"wave", "shield"}:
        actor(s.objects["Crew body"], 0)
    elif name in {"ward", "bedside", "grip", "descent", "contact"}:
        from cache import finish_legacy

        finish_legacy(s)
    else:
        for o in list(s.objects):
            if o.type == "ARMATURE" and o.name in PEOPLE:
                body = next(
                    p
                    for p in o.users_collection[0].objects
                    if p.name.startswith("body")
                )
                actor(body, PEOPLE.index(o.name))
                if name != "portrait":
                    coiffure(s, o, PEOPLE.index(o.name))
    shoot(s, name, *SHOTS[name], proof)


args = sys.argv[sys.argv.index("--") + 1 :]
for name in [a for a in args if not a.startswith("--")] or SHOTS:
    render(name, "--proof" in args)
