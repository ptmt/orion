"""The D3 meal performed in the original H2 interior."""

import bpy
from cutlist import GALLEY as CUTS
from mathutils import Matrix
from dress import dress
from acting import SEAT, SCALE, pose
from mara import Mara, ramp


def setup(sc, deck, light):
    room = bpy.data.collections["D3   Galley & mess"]
    for c in bpy.data.collections:
        if c.name.startswith("D") and c.name[1:2].isdigit() and not c.name.startswith("D3 "):
            c.hide_render = True
            c.hide_viewport = True

    # Retain the empty place settings. Only Mara's bowl contains a meal.
    dress(room, deck)
    for ob in room.all_objects:
        if ob.type == "LIGHT":
            ob.data.energy *= 0.12
            ob.data.color = (1, 0.65, 0.38)

    light("Port spill", (-1.85, 1.25, 2.23), (0.7, 3.2, 1.1), 75, 1.7, (0.38, 0.67, 1))
    light("Key", (1.62, 2.22, 2.08), (0.75, 3.13, 1.24), 64, 0.76, (1, 0.70, 0.46))
    light("Service edge", (0.08, 3.76, 1.96), (0.75, 3.31, 1.3), 77, 0.58, (0.39, 0.8, 1))
    light("Cabinet bounce", (-1.62, 3.72, 1.78), (-2.2, 4.35, 0.96), 16, 0.85, (1, 0.58, 0.32))
    bpy.data.materials["Diffuser"].node_tree.nodes["Principled BSDF"].inputs[
        "Emission Strength"
    ].default_value = 1.5
    mara = Mara(deck @ Matrix.Translation(SEAT) @ Matrix.Scale(SCALE, 4))
    light("Eye glint", (0.02, 2.32, 1.74), (0.76, 3.13, 1.27), 6, 0.12, (0.76, 0.91, 1))

    return mara


def view(t):
    if t < 2.75:
        eye = (-2.95 + 0.38 * t, 1.14 + 0.09 * t, 1.62 - 0.095 * t)
        target = (-0.08 + 0.22 * t, 3.18, 1.17)
        focus = (0.75, 3.12, 1.24)
        lens = 24
    elif t < 4.25:
        eye = (1.38 + 0.055 * (t - 3), 2.65, 1.00)
        target = (0.96, 2.853, 0.916)
        focus = (0.97, 2.833, 0.914)
        lens = 41
    elif 5.58 <= t < 7.0:
        eye = (0.36, 3.66, 1.45)
        target = (0.79, 1.72, 1.02)
        focus = (0.75, 1.66, 1.15)
        lens = 38
    else:
        u = ramp((t - 4.25) / 4.75)
        eye = (-0.32 + 0.34 * u, 2.035 + 0.05 * u, 1.23 + 0.065 * u)
        target = (0.68, 3.15, 1.306)
        focus = (0.71, 3.09, 1.3)
        lens = 53 + 3 * u
    return eye, target, focus, lens
