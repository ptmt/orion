"""Reopen the shots. Verify the performances and nozzle vectors at the saved keys."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent), str(here)]
from inserts.check import check_capture, check_cuts
from motion import motion

OUT = here.parents[1] / "renders/voyage8"


def portraits():
    scene = check_cuts("portrait", [(56, "Yan"), (120, "Ilya")], folder=OUT)
    for name, start, glance, blink, end in [("Li Yan", 1, 14, 20, 56), ("Ilya", 57, 72, 97, 120)]:
        actor = scene.objects[name]
        objects = actor.users_collection[0].objects

        def shapes(prefix):
            return next(o for o in objects if o.name.startswith(prefix)).data.shape_keys.key_blocks

        smile = shapes("body")["Half smile"]
        hair = shapes("Loose ends")["Settle"]

        def angle(bone):
            return actor.pose.bones[bone].rotation_euler.z

        scene.frame_set(start)
        head, eye = angle("head"), angle("eye.L")
        assert smile.value < 0.01
        scene.frame_set(glance)
        assert abs(angle("eye.L") - eye) > 0.3 and abs(angle("head") - head) < 0.02
        scene.frame_set(blink)
        assert actor.pose.bones["orbicularis03.L"].rotation_euler.x > 0.6
        scene.frame_set(start + 25)
        assert hair.value > 0.8
        scene.frame_set(start + 41)
        assert hair.value < -0.4
        scene.frame_set(end)
        assert abs(angle("head") - head) > 0.35 and smile.value > 0.7
        print(name, "gaze leads turn, blink, hair and smile keyed")


def awakening():
    scene = check_cuts("awake", [(47, "First light")], folder=OUT)
    tree = scene.objects["Cornea"].material_slots[0].material.node_tree
    ramp = next(n for n in tree.nodes if n.type == "VALTORGB").color_ramp
    upper = scene.objects["Mara"].pose.bones["orbicularis03.L"]
    scene.frame_set(1)
    assert upper.rotation_euler.x > 0.55 and ramp.elements[1].position > 0.34
    scene.frame_set(32)
    assert upper.rotation_euler.x < 0.1
    scene.frame_set(44)
    assert upper.rotation_euler.x > 0.44 and ramp.elements[1].position < 0.24
    print("Mara opens her eye, pupil contracts, second blink")


def docking():
    spans = [
        (44, "Drift"),
        (88, "Trim"),
        (144, "Counterpulse"),
        (192, "Seat"),
        (216, "Port bushing"),
        (252, "Starboard bushing"),
    ]
    scene = check_cuts("rcs", spans, folder=OUT, size=(1200, 500))
    check_capture(scene, 213)
    for name, side in [("Scout 01", 1), ("Scout 02", -1)]:
        body = scene.objects[name]
        vents = [o for o in body.children_recursive if o.name.startswith("Exhaust")]
        assert len(vents) == 24
        for f in range(1, 253):
            scene.frame_set(f)
            p, _, jets = motion((f - 1) / 24, side)
            assert (body.location - Vector(p[:3])).length < 1e-5
            assert abs(body.rotation_euler.x - p[3]) < 1e-5
            for jet in vents:
                # Read physical nozzle direction from the saved model.
                port = jet.parent
                direction = port.rotation_euler.to_matrix().col[2]
                axis = max(range(3), key=lambda i: abs(direction[i]))
                sign = round(direction[axis])
                demand = jets.get((axis, sign), 0)
                if axis == 2:
                    torque = sign if port.location.y > 0 else -sign
                    demand = max(demand, jets.get((3, torque), 0))
                assert abs(jet.scale.x - 0.0002 - demand * 0.94) <= demand * 0.081 + 1e-5, (
                    name,
                    f,
                    jet.name,
                )
        print(name, "nozzle timing and orientation verified")


portraits()
awakening()
docking()
check_cuts("base", [(1, "Base")], folder=OUT, size=(3840, 2160))
orbit = check_cuts("orbit", [(84, "Night limb")], folder=OUT)
ground = next(o for o in orbit.objects if o.name.startswith("Moon"))
assert len(ground.data.polygons) == 3000000
