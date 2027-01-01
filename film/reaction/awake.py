"""Mara's first attempt to focus, between the two wider shots in the infirmary."""

from pathlib import Path
import sys
from math import exp, sin, pi
from random import Random
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from set8 import stage, OUT
import watch, detail

stage.OUT = OUT
from stage import scene, key, camera, light, render


def ease(a, b, t):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


mara = watch.Mara(Matrix.Identity(4))
body = mara.col.objects["body"]
body.modifiers["Smooth"].render_levels = 3
detail.complexion(mara, True, body)
detail.cornea(mara, False)
nodes = mara.skin.node_tree.nodes
bs = nodes["Principled BSDF"]
bs.inputs["Subsurface Weight"].default_value = 0.21
bs.inputs["Subsurface Scale"].default_value = 0.0026
bs.inputs["Roughness"].default_value = 0.46
for v in body.data.vertices:
    x, y, z = v.co
    shadow = exp(-(((abs(x) - 0.03) / 0.016) ** 2) - ((z - 0.668) / 0.005) ** 2)
    p = body.data.color_attributes["Tint"].data[v.index]
    r, g, b, _ = p.color
    p.color = (r * (0.78 - shadow * 0.25), g * (1.07 - shadow * 0.62), b * (1.26 - shadow * 0.5), 1)
# Slightly raised skin and brow on inhalation.
body.shape_key_add(name="Rest")
raise_brow = body.shape_key_add(name="Inhale")
for v in body.data.vertices:
    x, y, z = v.co
    if y < -0.093:
        raise_brow.data[v.index].co.z += 0.0023 * exp(-(((z - 0.699) / 0.012) ** 2))
rng = Random(62)
for o in mara.col.objects:
    if o.name.startswith("Brow"):
        o.data.bevel_depth = 0.00019
        for line in o.data.splines:
            for i, p in enumerate(line.points):
                p.co.z += rng.uniform(-0.00016, 0.00016)
                p.radius *= 1 - i / 24
    if "eyelashes" in o.name:
        o.hide_render = True
# Two banks of curved tapered lashes rooted on the eyelid bones.
for upper in [True, False]:
    paths = []
    for i in range(119 if upper else 65):
        t = (i + rng.random()) / (119 if upper else 65)
        row = [7153, 7152, 7151, *range(7133, 7139)] if upper else list(range(7150, 7141, -1))
        q = t * (len(row) - 1)
        idx = int(q)
        x, y, z = body.data.vertices[row[idx]].co.lerp(body.data.vertices[row[idx + 1]].co, q - idx)
        if upper:
            z += 0.00057
        length = rng.uniform(0.0036, 0.0077) * sin(pi * t) ** 0.32 * (1 if upper else 0.52)
        tilt = rng.uniform(0.08, 0.47)
        skew = rng.uniform(-0.15, 0.18) + t * 0.65 - 0.11
        path = []
        for j in range(9):
            u = j / 8
            path.append(
                (
                    x + skew * length * u,
                    y + 0.00021 - length * (u - 0.2 * u**2),
                    z + (1 if upper else -1) * length * (tilt * u**2 + 0.32 * u**3 - 0.1 * u),
                    1.02 - u**2,
                )
            )
        paths.append(path)
    mara.line(
        "Lashes",
        paths,
        mara.hair,
        0.000081 if upper else 0.000056,
        "orbicularis03.L" if upper else "orbicularis04.L",
    )
cornea = mara.col.objects["Cornea"].material_slots[0].material
eye = mara.col.objects["Cornea"]
eye.scale = (0.922,) * 3
tree = cornea.node_tree
lens = tree.nodes["Principled BSDF"]
lens.inputs["Roughness"].default_value = 0.103
lens.inputs["Coat Roughness"].default_value = 0.061
# Confine the radial fibres to the iris.
mask = tree.nodes.new("ShaderNodeMapRange")
mask.inputs[1].default_value = 0.52
mask.inputs[2].default_value = 0.604
mask.inputs[3].default_value = 0.8
mask.inputs[4].default_value = 0
radial = next(n for n in tree.nodes if n.type == "MATH")
tree.links.new(radial.outputs[0], mask.inputs[0])
tree.links.new(mask.outputs[0], next(n for n in tree.nodes if n.type == "MIX_RGB").inputs[0])
ramp = next(n for n in cornea.node_tree.nodes if n.type == "VALTORGB").color_ramp


def pose(bone, v):
    b = mara.rig.pose.bones[bone]
    b.rotation_mode = "XYZ"
    key(b, f, rotation_euler=v)


for f in range(1, 48):
    t = f + 54
    opened = ease(55, 84, t)
    lid = 1 - 0.96 * opened + 0.73 * (ease(93, 97, t) - ease(98, 104, t))
    breath = ease(42, 72, t) - ease(78, 111, t)
    up = ease(48, 75, t) - ease(85, 110, t)
    key(raise_brow, f, value=up)
    pose("head", (0.021 * breath, 0.015 * ease(82, 99, t), -0.021 * ease(80, 115, t)))
    pose(
        "eye.L",
        (
            0.15 - 0.124 * ease(63, 73, t) - 0.044 * ease(79, 83, t),
            0,
            -0.084 + 0.25 * ease(74, 79, t) - 0.085 * ease(85, 89, t) - 0.245 * ease(100, 105, t),
        ),
    )
    pose("orbicularis03.L", (0.052 + 0.54 * lid, 0, 0))
    pose("orbicularis04.L", (-0.143 * lid - 0.03 * ease(91, 117, t), 0, 0))
    for o in mara.col.objects:
        if o.name.startswith("Brow"):
            if f == 1:
                o["low"] = tuple(o.location)
            x, y, z = o["low"]
            key(o, f, location=(x, y, z + 0.0023 * up))
    # Contract only the pupil. The outer iris and sclera stay put.
    radius = 0.348 - 0.117 * ease(73, 98, t)
    for i in [2, 1]:
        key(ramp.elements[i], f, position=radius + 0.016 * (i - 1))

cam = camera(1, "First light", (0.061, -0.345, 0.692), (0.028, -0.128, 0.678), 106, 16)
light(
    "Patient monitor", (-0.112, -0.405, 0.842), (0.028, -0.12, 0.68), 0.85, (0.87, 0.93, 1), 0.093, 0.037
)
light("Bedside", (0.204, -0.196, 0.797), (0.028, -0.12, 0.68), 0.56, (1, 0.72, 0.56), 0.17, 0.23)
light("Bounce", (-0.12, -0.32, 0.62), (0.028, -0.12, 0.68), 0.18, (1, 0.74, 0.62), 0.21)
card = stage.solid(
    None,
    stage.paint("Monitor reflection", (0.84, 0.9, 1), glow=8),
    (-0.004, -0.248, 0.692),
    (0.051, 0.001, 0.012),
)
card.visible_camera = card.visible_shadow = card.visible_diffuse = False
scene.view_settings.exposure = -0.54
scene.cycles.use_animated_seed = False
render("awake", 47)
