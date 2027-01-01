"""Reopen the delivered Blender files and sample actual keyed states."""

import json
from pathlib import Path
from math import tau, radians
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/voyage11"


def load(name, frames):
    bpy.ops.wm.open_mainfile(filepath=str(OUT / (name + ".blend")), load_ui=False, use_scripts=False)
    s = bpy.context.scene
    assert (s.frame_start, s.frame_end, s.render.fps) == (1, frames, 24)
    assert not any(any("А" <= c <= "я" for c in o.data.body) for o in s.objects if o.type == "FONT")
    prev = None
    for f in range(1, frames + 1):
        s.frame_set(f)
        rot = s.camera.matrix_world.to_quaternion()
        if prev == s.camera:
            assert abs(rot.dot(last)) > np.cos(radians(4) / 2), (name, f)
        last, prev = rot, s.camera
    print(name, frames, "camera and lettering OK", flush=True)
    return s


def main():
    mission = json.loads((ROOT / "ship_model.json").read_text())["mission"]
    gravity = mission["acceleration_g"] * 9.80665
    cache = json.loads((ROOT / "renders/gamma/build/motion.json").read_text())
    assert abs(gravity - cache["gravity"]) < 1e-6 and abs(gravity - 0.980665) < 1e-6
    s = load("sector", 84)
    bolt = s.objects["Fastener"]
    tool = s.objects["Torque carriage"]
    for f in range(1, 85):
        s.frame_set(f)
        angle = bolt.rotation_euler.x
        assert abs(bolt.location.x - (5.894 - 0.0035 * (1 - angle / tau))) < 1e-6
        assert abs(angle - s.objects["Drive"].rotation_euler.x) < 1e-5
        assert tool.location.x < bolt.location.x
        assert (bolt.location - tool.location).to_tuple()[1:] == (0.0, 0.0)
        if 17 <= f <= 49:
            assert abs(bolt.location.x - tool.location.x - 0.0015) < 1e-6
        if f >= 49:
            assert abs(angle - tau) < 1e-5 and abs(bolt.location.x - 5.894) < 1e-6
    load("descent", 190)
    s = load("call", 108)
    pad = next(
        o
        for o in s.objects
        if o.type == "MESH" and o.animation_data and abs(o.location.x + 2.625) < 1e-4
    )
    for f in [39, 43, 44, 45, 50]:
        s.frame_set(f)
        c = s.objects["Call reflection"].data.color
        assert (c.g > c.r) == (f >= 44)
        if f == 44:
            actor = s.objects["reach"].evaluated_get(bpy.context.evaluated_depsgraph_get())
            co = np.empty(3 * len(actor.data.vertices), dtype="f")
            actor.data.vertices.foreach_get("co", co)
            x, y, z = co.reshape(-1, 3).T
            radius = np.hypot(x - pad.location.x, z - pad.location.z)
            gap = y[radius < 0.046].min() - (pad.location.y + 0.0135)
            print("Switch contact error (mm)", gap * 1000)
            assert abs(gap) < 0.001
        if f == 50:
            assert abs(pad.location.y - 1.4725) < 0.0001
    s = load("hold", 27)
    assert s.objects["Call reflection"].data.color.g > 0.95
    s = load("alarm", 158)
    for f, tag in [(17, "MONITORING"), (18, "RADIATION ALERT"), (111, "CHECKING"), (112, "IN PROGRESS")]:
        s.frame_set(f)
        assert any(o.data.body == tag and not o.hide_render for o in s.objects if o.type == "FONT")
    s = load("ward", 263)
    for f, day in [(1, "1,878"), (216, "1,899")]:
        s.frame_set(f)
        assert [
            o.data.body
            for o in s.objects
            if o.type == "FONT" and o.data.body.startswith("1,") and not o.hide_render
        ] == [day]
    print("Continuity checked", flush=True)


main()
