"""9 m jump in the +Y trunk. Local origin is the centre of the D6 opening."""

from math import cos, sin, sqrt, pi
from pathlib import Path
import json
import bpy
from cutlist import JUMP as CUTS
from mathutils import Matrix, Vector
from acting import arm, bake, SCALE
from mara import Mara, rot, ramp, axes

MISSION = json.loads((Path(__file__).resolve().parents[2] / "ship_model.json").read_text())[
    "mission"
]
A = 9.80665 * MISSION["acceleration_g"]
FLIGHT = sqrt(18 / A)
LAUNCH = 0.875
REST = 0.871


def setup(sc, deck, light):
    for o in sc.objects:
        if o.location.y > 1.5 and o.name.startswith(
            ("Gate proxy", "Closed plug", "LATCHED", "Plug ")
        ):
            o.hide_render = True
            o.hide_set(True)
        if o.type == "LIGHT":
            o.data.energy *= 0.23
    for j in range(4):
        z = 3 * j
        light("Rail wash", (0.45, -1.34, z + 2.32), (0, -0.17, z + 1.23), 52, 0.94, (1, 0.68, 0.44))
        light("Deck edge", (-0.48, 0.76, z + 1.74), (0, -0.15, z + 1), 31, 0.64, (0.34, 0.66, 1))
        c = bpy.data.curves.new("Landing", "FONT")
        c.body = "D" + str(6 - j)
        c.size = 0.142
        c.align_x = c.align_y = "CENTER"
        c.materials.append(bpy.data.materials["Lettering"])
        ob = bpy.data.objects.new(c.body, c)
        sc.collection.objects.link(ob)
        ob.matrix_world = deck @ Matrix.Translation((0.935, -0.017, z + 0.012))
    light("Under deck", (-0.31, -0.27, 10.99), (0, -0.28, 7.27), 16, 0.48, (0.85, 0.88, 1))
    mara = Mara(deck @ Matrix.Scale(SCALE, 4))
    mara.col.name = "MARA   /   +Y trunk"
    mara.rig.data.name = "Mara • ascent"
    mara.deck = deck
    # Folded ration held in the left hand.
    finger = mara.joints["finger3-1.L"]
    mara.ellipsoid("Ration", finger, (0.057, 0.029, 0.074), mara.orange, "wrist.L")
    mara.ellipsoid("Seal", finger, (0.058, 0.031, 0.015), mara.tape, "wrist.L")
    return mara


def travel(t):
    elapsed = min(FLIGHT, max(0, t - LAUNCH))
    return A * elapsed * (FLIGHT - 0.5 * elapsed), elapsed / FLIGHT


def pose(mara, frame, t):
    p = mara.joints
    R = {}
    height, u = travel(t)
    arc = sin(pi * u)
    bend = 0.88 * ramp((t - 0.05) / 0.65) * sqrt(max(0, 1 - (max(0, t - 0.70) / 0.175) ** 2))
    catch = ramp((u - 0.75) / 0.25)
    settle = ramp((t - LAUNCH - FLIGHT) / 0.7)
    # Equal and opposite knee/hip flexion keeps the feet on the deck before release.
    drop = 0.79 * (1 - cos(bend)) + 0.051 * sin(bend)
    y = -0.33 + 0.14 * bend - 0.035 * u
    mara.rig.location = mara.deck @ Vector((0, y, REST + height - drop))
    mara.rig.keyframe_insert("location", frame=frame)
    R["spine03"] = rot("X", 0.32 * bend + 0.03 * settle)
    R["spine01"] = rot("Z", -0.13 * arc) @ rot("X", 0.47 * bend - 0.052 * arc)
    R["neck01"] = rot("X", 0.21 * bend - 0.28 + 0.21 * catch)
    R["head"] = rot("Z", 0.15 - 0.32 * u - 0.64 * settle) @ rot(
        "X", -0.67 + 0.38 * catch + 0.31 * settle
    )
    spine = p["spine03"] + R["spine03"] @ (p["spine01"] - p["spine03"])
    for side, s in (("L", 1), ("R", -1)):
        k = "." + side
        R["eye" + k] = R["head"] @ rot("X", -0.16 + 0.21 * catch)
        R["orbicularis03" + k] = R["head"] @ rot("X", 0.06 + 0.12 * catch)
        R["upperleg01" + k] = rot("X", -bend + (0.14 * s - 0.2) * arc - 0.34 * settle * (s > 0))
        R["lowerleg01" + k] = rot("X", bend + (0.43 - 0.24 * s) * arc + 0.25 * settle * (s > 0))
        R["foot" + k] = rot("X", 0.28 * arc)
        shoulder = spine + R["spine01"] @ (p["upperarm01" + k] - p["spine01"])
        if side == "R":
            lift = ramp((t - 0.48) / 1.32)
            direction = Vector((-0.131, -0.123 + 0.044 * arc, -0.184 + 0.475 * lift))
            wrist = shoulder + direction
            wrist = wrist.lerp(Vector((-0.275, (-0.527 - y) / SCALE, 0.752)), catch)
            pole = Vector((-0.96, 0.31, -0.14))
            aim = Vector((-0.1, -0.9 + 0.38 * lift, -0.72 + 1.59 * lift))
            spread = Vector((-0.72, 0.29, 0))
        else:
            wrist = shoulder + Vector((0.12, 0.11 * bend - 0.078 + 0.133 * arc, -0.408))
            pole = Vector((0.77, 1, -0.1))
            aim = Vector((0, -0.28, -1))
            spread = Vector((0.12, 1, 0))
        R["upperarm01" + k], R["lowerarm01" + k] = arm(p, side, shoulder, wrist, pole)
        rest = axes(p["finger3-1" + k] - p["wrist" + k], p["finger5-1" + k] - p["finger2-1" + k])
        hand = axes(aim, spread) @ rest.transposed()
        R["wrist" + k] = hand
        for i in range(1, 6):
            for j in range(1, 4):
                curl = 0.08 + 0.27 * catch if side == "R" else -0.45
                R[f"finger{i}-{j}" + k] = rot("X", curl * j * (i > 1)) @ hand
    bake(mara, frame, R)


def tracking_lights(light):
    for i in range(4):
        z = 3 * i + 2.2
        light("Shaft bounce", (0.25, 0.94, z), (0, -0.3, z - 1), 32, 1.24, (0.91, 0.81, 0.73))


def tracking(t):
    """Stay inside the 1.24 x 1.50 m opening for one unbroken climb."""
    h, _ = travel(t)
    turn = ramp((t - 3.25) / 2.6)
    start = ramp((t - 0.12) / 1.17)
    lift = ramp((t - 1.85) / 2.75)
    eye = (-0.52, 1.55 - 0.93 * start - 1.22 * turn, h + 0.88 + 0.55 * lift - 0.17 * sin(pi * turn))
    target = (-0.07 * turn, -0.31 - 0.08 * turn, h + 0.88 + 0.63 * lift + 0.042 * sin(pi * turn))
    return eye, target, target, 12 - 4.85 * start + 5.2 * turn**2


def view(t):
    h, u = travel(t)
    if t < 34 / 24:
        eye = (0.72 - 0.33 * t, 1.82, 0.84 + 0.33 * t)
        target = (0, -0.18, 0.83 + 0.66 * h)
        return eye, target, target, 17
    if t < 101 / 24:
        eye = (0.03, -0.50, 11.38)
        target = (0, -0.26, h + 1.25)
        return eye, target, target, 22
    eye = (-0.535, -0.617, 10.48)
    catch = ramp((t - 4.25) / 0.52) * (1 - ramp((t - 5.22) / 0.60))
    target = (-0.13 * catch, -0.35 - 0.07 * catch, h + 1.50 + 0.202 * catch)
    return eye, target, target, 14
