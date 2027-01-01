"""Numerical checks on the cameras, mesh clearances and signal order of Cut 12."""

from pathlib import Path
import csv
import json
import math
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage12"


def load(setname, first, last, version=12):
    path = ROOT / f"renders/voyage{version}" / (setname + ".blend")
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    assert (s.frame_start, s.frame_end, s.render.fps, s.render.fps_base) == (first, last, 24, 1)
    assert all(o.data.body.isascii() for o in s.objects if o.type == "FONT")
    prev = None
    for f in range(first, last + 1):
        s.frame_set(f)
        c = s.camera
        q = c.matrix_world.to_quaternion()
        assert c.data.dof.focus_distance > c.data.clip_start
        if prev == c:
            assert abs(q.dot(lastq)) > math.cos(math.radians(4) / 2), (setname, f)
        prev, lastq = c, q
    print(setname, first, last, "camera and lettering OK", flush=True)
    return s


def vertices(s, name):
    ob = s.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    v = np.empty(3 * len(ob.data.vertices), "f")
    ob.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3).T


def contact():
    s = load("contact", 1, 146)
    pad = next(
        o
        for o in s.objects
        if o.type == "MESH" and o.animation_data and abs(o.location.x + 2.625) < 1e-4
    )
    floor = s.objects["D4Water jacket"]
    v = np.array([v.co[:] for v in floor.data.vertices])
    assert np.min(np.abs(v[:, 2] - 0.2)) < 0.0001
    gaps = []
    for f in range(1, 147):
        s.frame_set(f)
        col = s.objects["Call reflection"].data.color
        assert (col.g > col.r) == (f >= 44) == (not s.objects["SENT"].hide_render)
        x, y, z = vertices(s, "reach")
        assert z.min() >= 0 and z[y > 1.15].min() >= 0.1999, (f, z[y > 1.15].min())
        if f == 44:
            zone = np.hypot(x - pad.location.x, z - pad.location.z) < 0.046
            gap = float(y[zone].min() - (pad.location.y + 0.0135))
            assert abs(gap) < 0.001, gap
            assert 0.0055 < 1.4725 - pad.location.y < 0.0061
            print("Contact gap in mm", 1000 * gap)
        if f >= 50:
            assert abs(pad.location.y - 1.4725) < 1e-5
        if 83 <= f <= 108:
            gaps.append(float(z[(x > -2.11) & (y > 1.85)].min() - 0.2))
        if f == 108:
            assert z[(x < -2.46) & (y > 1.87)].min() < 0.203
    print("Right hand/cuff clearance above raised floor in mm", min(gaps) * 1000, max(gaps) * 1000)
    assert max(gaps) < 0.004


def grip():
    s = load("grip", 106, 135)
    rail = s.objects["D4Marigold"].data
    v = np.array([v.co[:] for v in rail.vertices])
    r = np.hypot(v[:, 0] + 2.49, v[:, 1] + 0.68)
    assert np.max(np.abs(r[r < 0.06] - 0.025)) < 0.0006
    from mathutils.bvhtree import BVHTree

    post = BVHTree.FromObject(s.objects["D4Marigold"], bpy.context.evaluated_depsgraph_get())
    clearance = []
    edges = []
    for f in range(106, 136):
        s.frame_set(f)
        clearance.append(post.find_nearest(s.camera.matrix_world.translation)[-1])
        x, y, z = vertices(s, "rungs")
        mask = (x < -2.37) & (z > 1.16)
        edges.append(float(np.hypot(x[mask] + 2.49, y[mask] + 0.68).min() - 0.025))
    print("Left hand sampled vertex clearance in mm", min(edges) * 1000, max(edges) * 1000)
    assert min(clearance) > 0.055
    print("Min shaft camera clearance from orange hardware, m", min(clearance))
    assert min(edges) > 0 and max(edges) < 0.016


def ward():
    s = load("bedside", 1, 211)
    cells = [
        o
        for o in s.objects
        if o.parent == s.objects["D4 | face"]
        and o.type == "MESH"
        and o.animation_data
        and abs(o.location.z + 0.106) < 0.001
    ]
    assert len(cells) == 22
    for f in range(40, 109):
        s.frame_set(f)
        i = sum(f >= start for start in [56, 71, 87]) * 7
        day = [
            o.data.body
            for o in s.objects
            if o.type == "FONT" and o.data.body.startswith("1,") and not o.hide_render
        ]
        assert day == [f"{1878+i:,}"] and sum(not o.hide_render for o in cells) == i + 1
    s.frame_set(166)
    p = s.camera.matrix_world.translation
    assert 1.13 < p.z < 1.14
    graph = bpy.context.evaluated_depsgraph_get()
    for sign in (-1, 1):
        hit, pt, _, _, thing, _ = s.ray_cast(graph, p, Vector((0, 0, sign)))
        print("Camera", tuple(p), "surface", tuple(pt), thing.name)
        assert hit and (thing.name == "refuge" and p.z - pt.z > 0.01 if sign == -1 else pt.z > 1.47)
        print("B1 camera clearance", sign, thing.name, (pt - p).length)
    end = s.objects["Sealed delivery line"].data.splines[0].points[-1].co.xyz
    assert (end - Vector((-1.902, 2.818, 0.897))).length < 1e-5
    print("Four calendar dates, 21 elapsed days, coupling endpoint OK")


def alarms():
    s = load("alarm", 1, 158, 11)
    for f, label in [
        (17, "MONITORING"),
        (18, "RADIATION ALERT"),
        (111, "CHECKING"),
        (112, "IN PROGRESS"),
    ]:
        s.frame_set(f)
        assert any(
            o.data.body == label and not o.hide_render for o in s.objects if o.type == "FONT"
        )
    with (OUT / "edit.csv").open() as fp:
        pos = {r["reel"]: int(r["timeline_in"]) for r in csv.DictReader(fp)}
    assert (
        pos["pulseD4"] + 17
        < pos["power"]
        < pos["shelter"]
        < pos["send12"] + 22
        < pos["sent12"]
        < pos["localB"] + 20
        < pos["lift"]
    )
    assert pos["localB"] + 20 - pos["send12"] - 22 == 123
    g = json.loads((ROOT / "ship_model.json").read_text())["mission"]["acceleration_g"] * 9.80665
    assert (
        abs(g - json.loads((ROOT / "renders/gamma/build/motion.json").read_text())["gravity"])
        < 1e-6
    )
    assert abs(g - 0.980665) < 1e-6
    cutoff_days = 299792458 * math.atanh(0.5) / (g * 86400)
    assert 1878 < 1899 < cutoff_days and math.ceil(cutoff_days) == 1944
    print("Ship days to 0.50 c", cutoff_days)
    print("Signal order OK. Assumed deck acceleration", g, "m/s^2")


if __name__ == "__main__":
    import sys

    for test in (alarms, ward, contact, grip):
        if "--" not in sys.argv or test.__name__ in sys.argv[sys.argv.index("--") + 1 :]:
            test()
