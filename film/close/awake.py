"""Iris detail, pigment, scleral vessels and wet tear margin for the macro insert."""

import sys
from pathlib import Path
import numpy as np
import bpy
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from stage9 import scene
from stage import paint, render
from dermis import skin

# Fan and taper the lash tips while leaving each root on its original eyelid.
brush = Random(187)
for lash in [o for o in scene.objects if o.name.startswith("Lashes")]:
    for spline in lash.data.splines:
        lean = brush.gauss(0, 0.00063)
        curl = brush.uniform(0.78, 1.19)
        root = spline.points[0].co.copy()
        for j, p in enumerate(spline.points):
            u = j / (len(spline.points) - 1)
            p.co.x += lean * u * u
            p.co.z = root.z + (p.co.z - root.z) * curl
            p.radius *= 1 - 0.28 * u
rig = scene.objects["Mara"]
body = scene.objects["body"]
skin(body, "Mara")
tree = body.data.materials[0].node_tree
nodes = tree.nodes
link = tree.links.new
# Film of surface oil over fine pores. Chain the pore layer with the crease normal.
pores = nodes.new("ShaderNodeTexNoise")
pores.location = (-740, -770)
pores.inputs["Scale"].default_value = 752
pores.inputs["Detail"].default_value = 3.1
link(next(n for n in nodes if n.type == "ATTRIBUTE").outputs["Vector"], pores.inputs[0])
bump = nodes.new("ShaderNodeBump")
bump.location = (-443, -740)
bump.inputs["Distance"].default_value = 0.000094
bump.inputs["Strength"].default_value = 0.31
link(pores.outputs["Fac"], bump.inputs["Height"])
link(bump.outputs["Normal"], next(n for n in nodes if n.type == "BUMP" and n != bump).inputs["Normal"])
# The iris pattern is painted on the moving cornea underneath the specular lobe.
eye = scene.objects["Cornea"]
tree = eye.material_slots[0].material.node_tree
nodes = tree.nodes
link = tree.links.new
n = 896
x, z = np.meshgrid(*[np.linspace(-18, 18, n, dtype="f")] * 2)
r = np.hypot(x, z)
theta = np.arctan2(z, x)
rng = np.random.default_rng(1086)


def angular(angle, count):
    k = (angle / (2 * np.pi) * count) % count
    return np.interp(k, np.arange(count + 1), rng.standard_normal(count + 1))


angle = theta + 0.026 * np.sin(r * 2 + theta * 10) + 0.014 * np.cos(theta * 31 + r * 3)
flecks = angular(angle, 231) * 0.19 + angular(theta, 379) * 0.11 + angular(angle, 96) * 0.16
inner = 3.68 + 0.21 * angular(theta, 92) + 0.09 * angular(theta, 276)
ruff = np.exp(-(((r - inner) / 0.21) ** 2))
border = np.clip((r - 5.06) * 1.58, 0, 0.83)
ring = 1 + 0.087 * np.cos(39 * r) + 0.073 * np.cos(15 * r + np.sin(theta * 15))
v = np.clip((0.7 + flecks + 0.43 * ruff) * ring * (1 - border), 0, 1.8)
rgb = v[:, :, None] * [0.206, 0.095, 0.037] + [0.014, 0.009, 0.006]
sclera = np.clip((r - 6.02 - 0.02 * angular(theta, 63)) / 0.37, 0, 1)
white = np.ones_like(rgb) * [0.399, 0.345, 0.317]
white *= np.clip(1 - 0.062 * (r - 6), 0.33, 1)[:, :, None]
for j in range(84):
    t = rng.uniform(-np.pi, np.pi)
    line = theta - t + 0.021 * np.sin(r * 4 + j) + 0.024 * np.cos(r * 1.6) + 0.041 * (r - 10)
    vein = np.exp(-((line * r / 0.047) ** 2)) * np.clip((r - rng.uniform(6.7, 11)) / 2.2, 0, 1)
    white -= vein[:, :, None] * [0.029, 0.081, 0.069]
rgb += sclera[:, :, None] * (white - rgb)
img = bpy.data.images.new("Iris fibres and capillaries", n, n, alpha=False)
img.colorspace_settings.name = "Non-Color"
rgba = np.ones((n, n, 4), "f")
rgba[:, :, :3] = rgb
img.pixels.foreach_set(rgba.ravel())
img.pack()
tex = nodes.new("ShaderNodeTexImage")
tex.location = (-516, 640)
tex.image = img
xyz = nodes.new("ShaderNodeSeparateXYZ")
xyz.location = (-1370, 630)
link(next(n for n in nodes if n.type == "TEX_COORD").outputs["Object"], xyz.inputs[0])
vec = nodes.new("ShaderNodeCombineXYZ")
vec.location = (-1150, 623)
link(xyz.outputs[0], vec.inputs[0])
link(xyz.outputs[2], vec.inputs[1])
uv = nodes.new("ShaderNodeVectorMath")
uv.location = (-907, 633)
uv.operation = "MULTIPLY_ADD"
uv.inputs[1].default_value = (1 / 0.036, 1 / 0.036, 0)
uv.inputs[2].default_value = (0.5, 0.5, 0)
link(vec.outputs[0], uv.inputs[0])
link(uv.outputs[0], tex.inputs[0])
# Reuse the keyed pupil stops. The outer iris never changes size with the pupil.
ramp = next(n for n in nodes if n.type == "VALTORGB")
for i, s in enumerate(ramp.color_ramp.elements):
    s.color = (0, 0, 0, 1) if i < 2 else (1, 1, 1, 1)
mix = nodes.new("ShaderNodeMixRGB")
mix.location = (-148, 442)
mix.inputs[1].default_value = (0.001, 0.001, 0.001, 1)
link(ramp.outputs[0], mix.inputs[0])
link(tex.outputs[0], mix.inputs[2])
link(mix.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
# Wet edge follows the lower lid. A glancing specular catches the room card.
water = paint("Tear meniscus", (0.29, 0.094, 0.084), rough=0.117)
water.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.69
lid = bpy.data.curves.new("Tear line", "CURVE")
lid.dimensions = "3D"
lid.bevel_depth = 0.00019
lid.bevel_resolution = 3
curve = lid.splines.new("NURBS")
row = list(range(7150, 7140, -1))
curve.points.add(len(row) - 1)
for j, (i, p) in enumerate(zip(row, curve.points)):
    a, b, c = body.data.vertices[i].co
    p.co = (a, b - 0.00018, c + 0.00044, 1)
    p.radius = 0.15 + 0.78 * np.sin(np.pi * j / (len(row) - 1))
curve.order_u = 3
curve.use_endpoint_u = True
lid.materials.append(water)
o = bpy.data.objects.new("Waterline", lid)
scene.collection.objects.link(o)
o.parent = rig
o.parent_type = "BONE"
o.parent_bone = "orbicularis04.L"
o.location = -rig.data.bones[o.parent_bone].tail_local
scene.view_settings.exposure = -0.56
render("awake", 47)
