"""Reopen the saved takes. Inspect control slopes, optical paths and the contact sequence."""

from pathlib import Path
import math, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parents[2] / "renders/voyage13"
sys.path.insert(0, str(OUT.parents[1] / "film/lunar"))
from zenith import Track


def read(name, first, last):
    bpy.ops.wm.open_mainfile(
        filepath=str(OUT / (name + ".blend")), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    assert (s.frame_start, s.frame_end, s.render.fps, s.render.fps_base) == (first, last, 24, 1)
    assert all(o.data.body.isascii() for o in s.objects if o.type == "FONT")
    marks = sorted((m.frame, m.camera) for m in s.timeline_markers)
    assert marks[0][0] == first
    for (a, cam), b in zip(marks, [m[0] for m in marks[1:]] + [last + 1]):
        if cam.name in ("Weeks", "Mara sees light"):
            continue
        action = cam.animation_data.action
        for channel in action.layers[0].strips[0].channelbags[0].fcurves:
            for k in channel.keyframe_points[1:-1]:
                d1 = k.co - k.handle_left
                d2 = k.handle_right - k.co
                assert k.interpolation == "BEZIER" and abs(d1.y / d1.x - d2.y / d2.x) < 0.00015
        pts = []
        steps = []
        for f in range(a, b):
            s.frame_set(f)
            assert s.camera == cam and cam.data.dof.focus_distance > cam.data.clip_start
            pts.append(tuple(cam.matrix_world.translation))
            q = cam.matrix_world.to_quaternion()
            if f > a:
                steps.append(math.degrees(2 * math.acos(min(1, abs(q.dot(prev))))))
            prev = q
        pts = np.array(pts)
        speed = np.linalg.norm(np.diff(pts, axis=0), axis=1) * 24
        chord = pts[-1] - pts[0]
        bend = np.linalg.norm(np.cross(pts - pts[0], chord), axis=1).max() / np.linalg.norm(chord)
        print(
            cam.name,
            "arc offset %.4f m, speed %.3f to %.3f m/s, turn %.3f deg/frame"
            % (bend, speed.min(), speed.max(), max(steps)),
            flush=True,
        )
        assert max(steps) < 5 and bend > 0.001 and speed.max() > speed.min() * 1.04
    return s


def flight():
    s = read("flight", 1, 202)
    moon = next(o for o in s.objects if o.name.startswith("Moon"))
    track = Track()
    assert abs(track.speed - 27.32) < 0.01 and abs(track.pose(0)["d"] - 100) < 0.01
    print("Perilune", track.pose(0)["d"], "km. Speed", track.speed, "km/s")
    for f in range(1, 203):
        s.frame_set(f)
        cam = s.camera.matrix_world.translation
        center = (moon.location - 0.99 * cam) * 100
        expected = Vector((27320 * (1 + (f - 1) / 24), 0, 0))
        assert (center - expected).length < 0.2
        assert math.hypot(cam.y, cam.z) > 40


def tank():
    s = read("tank", 1, 144)
    led = (
        bpy.data.materials["Seat sensor"]
        .node_tree.nodes["Principled BSDF"]
        .inputs["Emission Color"]
    )
    load = s.objects["Tank path"]
    assert s.objects["Working fluid 06B"].parent == load
    assert len([o for o in s.objects if o.name.startswith("Handler ")]) >= 12
    assert s.objects["Label 06B"].parent == s.objects["Working fluid 06B"]
    q = Matrix.Rotation(math.radians(-165), 3, "X")

    def edge(o):
        return np.array([tuple(q @ v.co - Vector((0, 6.57, 0))) for v in o.data.vertices])

    shoes = [o for o in s.objects if o.name.startswith("06B load shoe")]
    pads = [o for o in s.objects if o.name.startswith("06B cradle liner")]
    assert len(shoes) == len(pads) == 4
    for sh, pad in zip(sorted(shoes, key=lambda o: o.name), sorted(pads, key=lambda o: o.name)):
        assert sh.parent == load and pad.parent is None
        shoe, liner = edge(sh), edge(pad)
        assert np.allclose(shoe[3::4, 1:], liner[::4, 1:], atol=2e-6)
        assert min(shoe[:, 0]) < min(liner[:, 0]) < max(shoe[:, 0]) < max(liner[:, 0])
    for f in range(1, 145):
        s.frame_set(f)
        d = 0.026 * max(0, 4.8 - (f - 1) / 24) ** 2
        p = q @ load.location
        assert (p - Vector((0.05 * d, d, 0))).length < 2e-5
        for obj in ["Tug", "Tug.001"]:
            assert ((q @ s.objects[obj].location) - p - Vector((0, 6.57, 0))).length < 2e-5
        assert (led.default_value[1] > led.default_value[0]) == (f >= 120)
        if f in (1, 73, 116, 117, 120):
            print(f, "radial displacement", round(p.y * 1000, 4), "mm")
        if f >= 73:
            c = q @ s.camera.location - p - Vector((0, 6.57, 0))
            assert math.hypot(c.y, c.z) > 1.65 and c.x < 64.45


def grip():
    s = read("grip", 106, 135)
    post = BVHTree.FromObject(s.objects["D4Marigold"], bpy.context.evaluated_depsgraph_get())
    gap = []
    for f in range(111, 136):
        s.frame_set(f)
        gap.append(post.find_nearest(s.camera.matrix_world.translation)[-1])
    print("Rail clearance", min(gap), "m")
    assert min(gap) > 0.045


def contact():
    s = read("contact", 1, 146)
    for f in range(1, 147):
        s.frame_set(f)
        assert s.objects["SENT"].hide_render == (f < 44)
        if f == 1:
            assert 0.775 < s.camera.data.dof.focus_distance < 0.814
        if f >= 83 and f <= 108:
            assert s.camera.location.z > 0.26


def bedside():
    s = read("bedside", 1, 211)
    for f, day in [(40, "1,878"), (56, "1,885"), (71, "1,892"), (87, "1,899")]:
        s.frame_set(f)
        assert not s.objects[day].hide_render
    s.frame_set(165)
    point = s.objects["Sealed delivery line"].data.splines[0].points[-1].co.xyz
    p = s.camera.matrix_world.inverted() @ point
    assert abs(s.camera.data.dof.focus_distance + p.z) < 0.001


for test in (flight, tank, grip, contact, bedside):
    if "--" not in sys.argv or test.__name__ in sys.argv[sys.argv.index("--") + 1 :]:
        test()
