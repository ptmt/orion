"""Rephotograph the launch on the furnished D1 and D6 set."""

from pathlib import Path
import runpy
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("weight", "inserts")]
args = sys.argv[sys.argv.index("--") + 1 :]
sys.argv = (
    [__file__, "--", "--keep", "--metal"]
    if "--cpu" not in args
    else [__file__, "--", "--keep"]
)
import stage

s = stage.scene
out = stage.ROOT / "renders/voyage24"
out.mkdir(exist_ok=True)
assert "Living | D1" in bpy.data.collections
# Restrict the ray tree to the two rooms photographed in this sequence.
for col in list(s.collection.children):
    if col.name.startswith(
        tuple(x + str(n) for n in range(2, 6) for x in ("D", "Living | D"))
    ):
        s.collection.children.unlink(col)
for o in list(s.objects):
    if o.type != "LIGHT":
        continue
    name = o.name.split(".")[0]
    # Let the sky be the key on the downstage side. Keep a warm return
    # on the chairs, the metal lip and skin, with the opposite wall in shade.
    scale = {
        "Desk daylight": 0.31,
        "Seat bounce": 0.27,
        "D1 return": 0.52,
        "Reveal wash": 0.48,
        "Face bounce": 0.41,
        "Workshop fill": 0.27,
        "D6 service": 0.51,
        "Bench": 0.72,
        "Rim": 0.78,
        "Screen return": 1.32,
        "D6 return": 1.4,
        "Tool wash": 0.7,
    }
    o.data.energy *= scale.get(name, 1)
    if name == "Desk daylight":
        o.location.x += 1.2
    if name == "Seat bounce":
        o.location.x -= 1.5
s.view_settings.exposure = -0.87
s.cycles.use_animated_seed = False
s.cycles.diffuse_bounces = 2
s.render.use_motion_blur = False
bpy.context.preferences.filepaths.save_version = 0


def expose(name, length):
    folder = out / name
    folder.mkdir(exist_ok=True)
    s.frame_start, s.frame_end = 1, length
    s.render.resolution_x, s.render.resolution_y = (
        (1200, 500) if name == "gravity" else (960, 400)
    )
    s.cycles.samples = 6 if name == "gravity" else 4
    s.render.filepath = str(folder / "####")
    s.render.use_overwrite = False
    s.frame_set(1)
    if "--proof" in args:
        for i in {
            "decks": [42, 72, 119, 166, 201, 245],
            "gravity": [66],
            "returning": [32],
        }[name]:
            s.frame_set(i)
            s.render.filepath = str(out / f"{name}-{i}.png")
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.wm.save_as_mainfile(
            filepath=str(out / (name + ".blend")), compress=True
        )
        if "--sets" not in args:
            bpy.ops.render.render(animation=True)


stage.render = expose
expose("decks", 276)
for script in ("gravity", "return_view"):
    runpy.run_path(str(HERE.parent / "weight" / (script + ".py")))
