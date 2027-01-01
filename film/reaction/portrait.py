"""Two reverse angles for the moment the last crater leaves the screen."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from set8 import stage, OUT
import watch, detail

stage.OUT = OUT
from stage import scene, camera, light, key, render
from math import sin, exp
import bpy


def ramp(f, a, b):
    u = min(1, max(0, (f - a) / (b - a)))
    return u * u * (3 - 2 * u)


def model(actor, yan):
    body = next(o for o in actor.col.objects if o.name.startswith("body"))
    skin = actor.skin
    nodes = skin.node_tree.nodes
    bs = nodes["Principled BSDF"]
    bs.inputs["Subsurface Weight"].default_value = 0.18
    bs.inputs["Subsurface Scale"].default_value = 0.003
    bs.inputs["Roughness"].default_value = 0.48
    tint = body.data.color_attributes["Tint"]
    for v in body.data.vertices:
        x, y, z = v.co
        if z < 0.54:
            continue
        chin = exp(-(((z - 0.602) / 0.034) ** 2))
        v.co.x *= 1 + (-0.042 if yan else 0.185) * chin
        if y > -0.078:
            continue
        v.co.y += (0.003 if yan else -0.0025) * exp(-((z - 0.65) ** 2 + x * x) / 0.00033)
        lip = exp(-(((z - 0.62) / 0.009) ** 2) - (x / 0.019) ** 4)
        beard = (1 - ramp(z, 0.60, 0.637)) * ramp(abs(x), 0.008, 0.028) if not yan else 0
        socket = exp(-(((abs(x) - 0.03) / 0.018) ** 2) - ((z - 0.679) / 0.01) ** 2)
        r, g, b, _ = tint.data[v.index].color
        tint.data[v.index].color = (
            r * (1 - 0.39 * beard - 0.13 * socket),
            g * (1 - 0.10 * lip - 0.32 * beard - 0.26 * socket),
            b * (1 - 0.24 * beard - 0.26 * socket),
            1,
        )
    body.modifiers["Smooth"].render_levels = 2
    body.shape_key_add(name="Rest")
    smile = body.shape_key_add(name="Half smile")
    brow = body.shape_key_add(name="Question")
    for v in body.data.vertices:
        x, y, z = v.co
        if y > -0.09 or z < 0.56:
            continue
        side = 1 if (x > 0) == yan else 0.68
        corner = exp(-(((abs(x) - 0.021) / 0.011) ** 2) - ((z - 0.621) / 0.017) ** 2) * side
        cheek = exp(-(((abs(x) - 0.041) / 0.022) ** 2) - ((z - 0.646) / 0.016) ** 2)
        p = smile.data[v.index].co
        p.z += 0.008 * corner + 0.0028 * cheek
        p.x += 0.003 * corner * (1 if x > 0 else -1)
        p.y += 0.003 * corner - 0.0024 * cheek
        brow.data[v.index].co.z += (
            0.004 * side * exp(-(((abs(x) - 0.028) / 0.027) ** 2) - ((z - 0.699) / 0.012) ** 2)
        )
    for o in actor.col.objects:
        if o.name.startswith("Brow"):
            o.data.bevel_depth = 0.00046 if yan else 0.00065
    detail.complexion(actor, yan, body)
    detail.cornea(actor, yan)
    detail.groom(actor, yan)
    detail.fringe(actor, yan)
    return smile, brow


def act(actor, yan):
    smile, brow = model(actor, yan)
    bpy.context.scene.frame_set(1)
    actor.rig.animation_data_clear()

    def pose(bone, frame, v):
        b = actor.rig.pose.bones[bone]
        b.rotation_mode = "XYZ"
        key(b, frame, rotation_euler=v)

    s = 1 if yan else -1
    for f in range(1, 121):
        t = f if yan else f - 56
        look = ramp(t, 10, 14) if yan else ramp(t, 13, 16)
        turn = ramp(t, 16, 40) if yan else ramp(t, 19, 42)
        response = ramp(t, 30, 53)
        blink = (ramp(t, 18, 20) - ramp(t, 21, 25)) if yan else (ramp(t, 39, 41) - ramp(t, 42, 46))
        breath = sin(f * 0.067 + 0.6 * s)
        yaw = s * (0.11 + 0.65 * turn - 0.045 * response)
        nod = ramp(t, 29, 39) - ramp(t, 39, 55)
        pose("spine01", f, (0.012 * breath, 0.019 * s * turn, 0.039 * s * turn))
        pose("neck01", f, (0.016 * breath, -0.035 * s * turn, yaw * 0.26))
        pose("head", f, (0.05 - 0.032 * turn + 0.044 * nod, -s * (0.022 + 0.063 * turn), yaw * 0.74))
        pose("jaw", f, (-0.005 + 0.011 * (1 - response), 0, 0))
        for sign, suffix in [(1, ".L"), (-1, ".R")]:
            pose(
                "eye" + suffix,
                f,
                (
                    0.023 + 0.052 * nod - 0.046 * turn,
                    0.0,
                    s * (0.064 + 0.36 * look - 0.11 * turn - 0.032 * ramp(t, 43, 45)) - 0.027 * sign,
                ),
            )
            pose("orbicularis03" + suffix, f, (0.09 + 0.596 * blink + 0.019 * response, 0, 0))
            pose("orbicularis04" + suffix, f, (-0.17 * blink - 0.065 * response, 0, 0))
        key(smile, f, value=response * (0.92 if yan else 0.78))
        lift = ramp(t, 6, 16) - ramp(t, 24, 46)
        key(brow, f, value=lift)
        for o in actor.col.objects:
            if o.name.startswith("Brow"):
                origin = o.get("anchor", tuple(o.location))
                o["anchor"] = origin
                key(o, f, location=(origin[0], origin[1], origin[2] + 0.0035 * lift))


detail.background()
for side in (-1, 1):
    actor = watch.crew(side)
    act(actor, side > 0)
    light(
        "Panel edge",
        (side * 0.091, 0.536, 1.33),
        (side * 0.37, 0.12, 1.21),
        1.73,
        (0.47, 0.67, 1),
        0.23,
        0.38,
    )
    light(
        "Aisle",
        (side * 0.589, -0.21, 1.46),
        (side * 0.375, 0.08, 1.211),
        4.5,
        (1, 0.43, 0.167),
        0.3,
        0.12,
    )
light("Return", (0, 0.82, 1.01), (0, 0, 1.2), 0.45, (1, 0.58, 0.34), 1, 0.19)
light("Catchlight", (-0.06, 0.69, 1.48), (0.26, 0.1, 1.2), 0.47, (0.71, 0.89, 1), 0.16, 0.031)
camera(1, "Yan", (-0.016, 0.849, 1.215), (0.302, 0.103, 1.189), 60, 3.9)
camera(57, "Ilya", (0.04, 0.95, 1.24), (-0.288, 0.106, 1.225), 64, 4.3)
scene.view_settings.exposure = -0.86
render("portrait", 120)
