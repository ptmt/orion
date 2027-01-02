"""Audit the saved cameras, placement, guide tool and survey in Blender."""

import sys
from pathlib import Path
from math import tau, radians
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from plan import SHOTS, spans

OUT = HERE.parents[1] / "renders/voyage26"
for unit in SHOTS:
    bpy.ops.wm.open_mainfile(
        filepath=str(OUT / (unit + ".blend")), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    o = s.objects
    assert (s.render.resolution_x, s.render.resolution_y, s.render.fps) == (
        1920,
        800,
        24,
    )
    assert (s.frame_start, s.frame_end) == (1, list(spans(unit))[-1][2])
    for part in o:
        if part.type == "FONT" and not part.hide_render:
            assert part.data.body.isascii(), part.name
    last = 2
    for name, start, end, _ in spans(unit):
        cam = None
        for f in range(start, end + 1):
            s.frame_set(f)
            assert s.camera.name == ("Seat and release" if unit == "driver" else name)
            angle = s.camera.matrix_world.to_quaternion()
            if cam is not None:
                assert cam.rotation_difference(angle).angle < radians(2), (name, f)
            cam = angle
            if unit == "table":
                body = o["A07 | flight face"]
                back = body.matrix_world.translation
                travel = back.z - o["Shield"].matrix_world.translation.z
                assert -1e-6 <= travel <= last + 1e-6
                assert abs((back - Vector((13, 0, back.z))).length) < 1e-5
                assert abs(o["Lifting frame"].location.z - back.z - 0.1) < 1e-5
                if f == 1:
                    assert abs(travel - 1.76) < 1e-5
                if f >= 216:
                    assert abs(travel) < 1e-6
                last = travel
            if unit == "driver":
                drive = o["Torque carriage"].matrix_world.translation
                bolt = o["Fastener"].matrix_world.translation
                assert (drive.xy - bolt.xy).length < 1e-6 and drive.z > bolt.z
                assert (
                    abs(
                        bolt.z
                        - (1.756 + 0.0035 * (1 - o["Drive"].rotation_euler.x / tau))
                    )
                    < 2e-6
                )
                if 17 <= f <= 49:
                    assert abs(drive.z - bolt.z - 0.0015) < 2e-6
        print(name, start, end, "OK", flush=True)
