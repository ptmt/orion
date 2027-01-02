"""Measure optical centres on the source sets without writing to earlier editions."""

import bpy, sys, csv, json
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/exteriors"))
from sets import SETS, source_path


def rows(v):
    with (ROOT / f"renders/voyage{v}/sources.csv").open() as f:
        return list(csv.DictReader(f))


count = {r["shot"]: int(r["out"]) - int(r["in"]) for r in rows(28)}
sets = {}
for v in [25, 26, 28]:
    for r in rows(v):
        k = r["shot"]
        src = r["source"]
        if k not in count or src == "retained" or "/" in src and not src.endswith("/pack"):
            continue
        sets[k] = (ROOT / f"renders/voyage{v}/{Path(src).name}.blend", int(r["first"]))
for n, (_, i, keys) in SETS.items():
    for k in keys.split():
        sets[k] = (source_path(n), i)
        i += count[k]

last = None
paths = {}
for k in count:
    if k not in sets:
        continue
    path, i = sets[k]
    if path != last:
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        last = path
    s = bpy.context.scene
    if k == "pair":
        s.timeline_markers.clear()
        s.camera = s.objects["pair"]
    s.frame_set(i)
    cam = s.camera
    a = cam.animation_data
    curves = {}
    if a and a.action:
        curves = {
            c.array_index: c
            for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
            if c.data_path == "location"
        }
    p = []
    for f in range(i, i + count[k]):
        if (
            cam.delta_location.length
            or cam.parent
            or cam.constraints
            or (a and (a.drivers or a.nla_tracks))
        ):
            s.frame_set(f)
            p.append(s.camera.matrix_world.translation.copy())
        else:
            p.append(
                Vector(
                    [curves[j].evaluate(f) if j in curves else cam.location[j] for j in range(3)]
                )
            )
    s.frame_set(i + count[k] - 1)
    assert cam == s.camera and (p[-1] - cam.matrix_world.translation).length < 0.0001, k
    span = p[-1] - p[0]
    dist = [0]
    for a, b in zip(p, p[1:]):
        dist.append(dist[-1] + (b - a).length)
    bend = max((x - p[0]).cross(span.normalized()).length for x in p)
    paths[k] = dict(distance=dist, departure=bend, scene=str(path.relative_to(ROOT)), start=i)
    if dist[-1] > 0.0001:
        print("PATH", k, round(dist[-1], 4), round(bend / dist[-1], 5), flush=True)
(ROOT / "renders/voyage29/travel.json").write_text(json.dumps(paths, indent=2))
