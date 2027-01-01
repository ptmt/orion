"""Reopen the saved takes without rendering and check framing and capture timing."""

from pathlib import Path
import bpy

OUT = Path(__file__).resolve().parents[2] / "renders/voyage7"


def check_cuts(name, spans, *, folder=OUT, size=(1440, 600)):
    bpy.ops.wm.open_mainfile(filepath=str(folder / (name + ".blend")))
    scene = bpy.context.scene
    assert (scene.render.resolution_x, scene.render.resolution_y, scene.render.fps) == (*size, 24)
    assert scene.frame_start == 1 and scene.frame_end == spans[-1][0]
    for end, camera in spans:
        scene.frame_set(end)
        assert scene.camera.data.name == camera, (end, scene.camera.data.name)
    for o in scene.objects:
        if o.type == "FONT" and not o.library and not o.override_library:
            assert o.data.body.isascii(), o.data.body
    print(name, "camera cuts", [(m.frame, m.camera.data.name) for m in scene.timeline_markers])
    return scene


def check_capture(scene, first_lock=81):
    for unit, closed in [("01", first_lock), ("02", first_lock + 16)]:
        body = scene.objects["Scout " + unit]
        jaws = [o for o in body.parent.children_recursive if o.name.startswith("Linear carriage")]
        assert len(jaws) == 2
        previous = float("inf")
        for f in range(1, scene.frame_end + 1):
            scene.frame_set(f)
            gap = -body.location.y
            assert -1e-6 <= gap <= previous + 1e-6
            previous = gap
            for jaw in jaws:
                # The pin has to be centered before the bushing starts moving.
                if jaw.location.z < 0.87699:
                    assert abs(gap) < 1e-6 and abs(jaw.location.x - 0.49) < 1e-6
                if f >= closed:
                    assert abs(jaw.location.z - 0.527) < 1e-6
                lamp = next(o for o in jaw.children if o.name.startswith("Secure"))
                assert (lamp.scale.x > 0.5) == (f >= closed)
        print(unit, "latched", closed, "held to end of take")


if __name__ == "__main__":
    check_capture(check_cuts("capture", [(44, "Return"), (84, "Port bushing"), (120, "Starboard")]))
    watch = check_cuts("watch", [(72, "Two seats"), (110, "Last ridge"), (132, "Two seats")])
    assert watch.objects["Li Yan"].type == watch.objects["Ilya"].type == "ARMATURE"
    assert any(image.packed_file for image in bpy.data.images if image.name.startswith("0001"))
    print("Monitor texture packed")
