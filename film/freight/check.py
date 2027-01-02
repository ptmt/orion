"""Reopen the saved sets and audit the transfer in metres, frames and radians."""

import sys
from pathlib import Path
from math import radians, tau
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shots import SETS, spans

OUT = HERE.parents[1] / "renders/voyage28"
EPS = 2e-5


def test(scene, unit):
    o = scene.objects
    assert (scene.render.resolution_x, scene.render.resolution_y, scene.render.fps) == (
        1920,
        800,
        24,
    )
    assert scene.frame_start == 1 and scene.frame_end == list(spans(unit))[-1][2]
    for part in o:
        if part.type == "FONT" and not part.hide_render:
            assert part.data.body.isascii(), part.name
    times = {name: (a, b) for name, a, b, _ in spans(unit)}
    if unit == "yard":
        moving = o["A07"]
        head = o["Wrist"]
        fingers = [p for p in head.children if p.name.startswith("Finger")]
        assert len(fingers) == 8
        jaw = min(fingers[0].children, key=lambda c: abs(c.location.x + 0.192))
        assert abs(jaw.location.x + 0.192) < EPS
        assert any(p.name.endswith("06B") and p.hide_render for p in o)
        previous = -2.1
    for name, start, end, _ in spans(unit):
        cam = None
        last = None
        for f in range(start, end + 1):
            scene.frame_set(f)
            assert scene.camera.name == name, (f, name, scene.camera.name)
            rotation = scene.camera.matrix_world.to_quaternion()
            if cam is not None:
                assert cam.rotation_difference(rotation).angle < radians(2), (f, name)
            cam = rotation
            dog = o["Hold down"].location.y
            if unit == "pack":
                if f == 1:
                    assert abs(dog + 0.238) < EPS
                if f >= times["tie"][1] - 9:
                    assert abs(dog) < EPS
            if unit == "orbit":
                assert abs(dog) < EPS
                ship = o["Cargo vehicle"]
                offset = o["Upper stage"].location.x - ship.location.x
                if name == "shell":
                    assert (
                        abs(
                            o["Shroud half"].location.y
                            + o["Shroud half.001"].location.y
                        )
                        < EPS
                    )
                if name == "coast":
                    assert abs(offset - 1.10 * (f - start) / 24) < EPS
                if name == "unfold":
                    assert offset > 2.8 and o["Solar hinge"].rotation_euler.y < 0
                else:
                    assert abs(o["Solar hinge"].rotation_euler.y) < EPS
            if unit != "yard":
                continue
            dock = o["Cargo vehicle"].location
            assert previous - EPS <= dock.x <= EPS
            previous = dock.x
            if f >= times["berth"][1] - 16:
                assert abs(dock.x) < EPS
            p = moving.matrix_world.translation
            if last is not None:
                assert (p - last).length * 24 < 0.30, (name, f)
            last = p
            assert p.x <= EPS and abs(p.z) < EPS
            assert abs(o["Moving bridge"].location.y - head.location.y) < EPS
            assert abs(o["Linear carriage"].location.z - head.location.z) < EPS
            if f <= times["free"][1]:
                assert (p - dock - Vector((0, -1.12, 2))).length < EPS
            if f < times["free"][0]:
                assert abs(dog) < EPS
            if f >= times["extract"][0]:
                assert dog < -0.23
            if times["reach"][1] - 3 <= f <= times["clearance"][0]:
                assert (head.location - p - Vector((0, 0.81, -2))).length < EPS
                # The hook clears the neck and catches the underside of the flange.
                assert 0.064 < jaw.location.y - 0.054 < 0.093
            if name in ("traverse", "locate"):
                assert abs(p.x + 0.48) < EPS
            if f >= times["joint"][0]:
                assert abs(p.y) < EPS
            if f >= times["lock"][0]:
                assert p.length < EPS
            if name == "lock":
                bolt = o["A07 captive bolt"]
                assert (
                    abs(bolt.location.x + 0.1245 - 0.0035 * bolt.rotation_euler.x / tau)
                    < EPS
                )
                assert abs(o["Socket"].rotation_euler.x - bolt.rotation_euler.x) < EPS
            if name == "clearance" and head.location.x < -EPS:
                assert jaw.location.y - 0.054 > 0.093
            if name == "rim":
                assert (
                    head.location - o["D25"].location - Vector((0, 0.86, -8.72))
                ).length < EPS
            if name == "built":
                assert o["D25"].location.length < EPS
        print(name, start, end, "OK", flush=True)


for unit in (sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else SETS):
    bpy.ops.wm.open_mainfile(
        filepath=str(OUT / (unit + ".blend")), load_ui=False, use_scripts=False
    )
    test(bpy.context.scene, unit)
