"""Rephotograph the local emergency sets in Cycles. Keep the original performances."""

from pathlib import Path
import sys
import math
import bpy
import os

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/emergency"))
from set11 import scene as s, stage, key, light, dolly, paint, text, solid

OUT = ROOT / "renders/voyage12"
OUT.mkdir(exist_ok=True, parents=True)
stage.OUT = OUT
s.timeline_markers.clear()
s.render.resolution_x, s.render.resolution_y = 1440, 600
s.render.motion_blur_shutter = 0.38
s.render.use_persistent_data = True
s.view_settings.exposure = -0.52
s.world.color = (0.003, 0.005, 0.008)
s.cycles.max_bounces = 2
s.cycles.use_animated_seed = False


def cam(name, mm, stop, *marks):
    return dolly(name, mm, stop, [(f, p, a, focus[0] if focus else a) for f, p, a, *focus in marks])


def lamp(name, power):
    data = s.objects[name].data
    data.animation_data_clear()
    if isinstance(power, list):
        for f, e in power:
            key(data, f, energy=e)
    else:
        data.energy = power


def contact():
    from support import settle

    settle(s.objects["reach"])
    # Key from the room and a returning warm edge from the ladder repeater.
    lamp("Alarm bounce", 2)
    lamp("Bay door", 5)
    lamp("Cold rim", 1)
    lamp("Threshold spill", 4)
    lamp("Under berth", 1.5)
    lamp("Ladder beacon", [(1, 24), (21, 8), (41, 21), (62, 8), (88, 24), (111, 7), (145, 14)])
    light(
        "Shelter slit", (-2.51, 2.13, 1.56), (-2.16, 1.57, 1.24), 2.6, (0.48, 0.82, 1), 0.065, 0.51
    )
    light("Floor strip", (-2.55, 2.48, 0.19), (-2, 2.12, 0.18), 1.6, (0.31, 0.73, 1), 0.35, 0.043)
    light("Warning edge", (-1.83, 1.32, 1.48), (-2.15, 1.55, 1.14), 4, (1, 0.19, 0.035), 0.12, 0.32)
    lamp("Warning edge", [(1, 6), (21, 1), (41, 4), (62, 0.7), (88, 6), (111, 0.7), (145, 4)])
    # Letters sit on the panel itself. They acknowledge only a stored call.
    m = paint("Call stored", (0.09, 0.92, 0.6), glow=3.0)
    label = text(None, m, (-2.625, 1.440, 1.052), "SENT", 0.032, (math.pi / 2, 0, math.pi))
    for f, hide in [(43, True), (44, False)]:
        key(label, f, hide_render=hide)
    # A second visual cue on the top strip so the state survives the hand occlusion.
    for sign in (-1, 1):
        for j in range(2):
            bar = solid(
                None,
                m,
                (-2.625 + sign * (0.059 + 0.006 * j), 1.44, 1.253),
                (0.003, 0.002, 0.014 + 0.007 * j),
                0.0006,
            )
            for f, hide in [(43, True), (44, False)]:
                key(bar, f, hide_render=hide)
    cam(
        "Last breath",
        48,
        1.65,
        (1, (-1.96, 2.28, 1.23), (-2.388, 1.54, 1.238), (-2.625, 1.45, 1.23)),
        (21, (-2.07, 2.28, 1.172), (-2.42, 1.58, 1.215), (-2.625, 1.45, 1.145)),
    )
    cam(
        "Contact",
        45,
        7.1,
        (22, (-2.794, 2.31, 1.19), (-2.606, 1.45, 1.15), (-2.625, 1.48, 1.15)),
        (55, (-2.683, 2.27, 1.15), (-2.612, 1.45, 1.148), (-2.625, 1.46, 1.15)),
    )
    cam(
        "Falling",
        30,
        4.5,
        (56, (-1.68, 2.68, 0.64), (-2.26, 1.74, 1.035), (-2.2, 1.87, 1.08)),
        (69, (-1.65, 2.66, 0.57), (-2.235, 1.79, 0.815), (-2.18, 2.01, 0.86)),
        (82, (-1.64, 2.65, 0.48), (-2.17, 1.93, 0.55), (-2.15, 2.12, 0.63)),
    )
    cam(
        "Impact",
        26,
        4.8,
        (83, (-1.68, 2.45, 0.346), (-2.082, 1.96, 0.30), (-2.10, 2.15, 0.42)),
        (98, (-1.67, 2.445, 0.315), (-2.064, 2.086, 0.26), (-2.1, 2.19, 0.25)),
        (108, (-1.67, 2.44, 0.308), (-2.062, 2.09, 0.25), (-2.1, 2.19, 0.25)),
    )
    cam(
        "No answer",
        44,
        4.2,
        (109, (-2.325, 2.336, 1.03), (-2.558, 1.45, 1.166), (-2.625, 1.51, 1.14)),
        (146, (-2.396, 2.328, 1.037), (-2.581, 1.45, 1.173), (-2.625, 1.44, 1.09)),
    )
    return "contact", 146


def save_only(name):
    if not os.environ.get("ORION_SETUP_ONLY"):
        return False
    (OUT / name).mkdir(exist_ok=True)
    s.render.filepath = str(OUT / name / "####")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    return True


def shoot(name, n):
    if stage.args.proof:
        s.render.resolution_x, s.render.resolution_y = 960, 400
    s.frame_end = n
    s.frame_set(1)
    if not save_only(name):
        stage.render(name, n)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    sys.modules["shoot"] = sys.modules[__name__]
    from bedside import bedside

    if Path(bpy.data.filepath).stem == "descent":
        from grip import insert

        insert()
    else:
        shoot(*{"call": contact, "ward": bedside}[Path(bpy.data.filepath).stem]())
