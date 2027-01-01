"""Rest-space pigmentation, vermilion and small-scale relief, distances in mm."""

import numpy as np
import bpy
from math import exp, sin
from stage import paint


def noise(rng, n, pitch):
    # Interpolate unevenly distributed pigmentation at several spatial frequencies.
    a = int(200 / pitch) + 1
    grid = rng.standard_normal((a, a)).astype("f")
    u = np.linspace(0, a - 1.0001, n, dtype="f")
    i = u.astype("i")
    f = u - i
    f = f * f * (3 - 2 * f)
    tmp = grid[:, i] * (1 - f) + grid[:, i + 1] * f
    return (tmp[i] * (1 - f[:, None]) + tmp[i + 1] * f[:, None]).astype("f")


def maps(name, n):
    rng = np.random.default_rng({"Li Yan": 44, "Ilya": 83, "Mara": 32}[name])

    def layer(p):
        return noise(rng, n, p)

    x, z = np.meshgrid(np.linspace(-100, 100, n, dtype="f"), np.linspace(571, 771, n, dtype="f"))
    ax = abs(x)

    def stain(a, b, w, h):
        return np.exp(-(((ax - a) / w) ** 2) - ((z - b) / h) ** 2)

    male = name == "Ilya"
    vein = layer(6)
    blush = layer(1.7)
    high = layer(0.43)
    spots = layer(0.26)
    grain = rng.standard_normal(x.shape).astype("f")
    cheek = stain(42, 655, 24, 16)
    nose = stain(0, 649, 14, 10)
    socket = stain(30, 681, 19, 14)
    fold = stain(30, 669, 14, 4)
    grey = stain(43, 612, 34, 25) + stain(0, 601, 29, 18) + 0.78 * stain(0, 628, 22, 6)
    # Feathered cupid's bow and irregular lip line.
    summit = 626.9 + 1.29 * np.exp(-(((ax - 5) / 3.7) ** 2)) - 0.0183 * ax**2
    valley = 612.8 + 0.0101 * ax**2
    edge = np.minimum(np.minimum(summit - z, z - valley), 20.3 - ax)
    lip = np.clip(0.53 + (edge + 0.23 * high + 0.18 * blush) / 2.95, 0, 1)
    warm = 0.036 * vein + 0.03 * blush + 0.031 * high + 0.135 * cheek + 0.18 * nose + 0.04 * socket
    freckles = np.clip((layer(0.75) + 0.48 * spots - 1.48) * 0.96, 0, 1) * (
        0.78 * cheek + 0.56 * nose + 0.06
    )
    pigment = (
        1
        + 0.069 * layer(18)
        + 0.037 * blush
        + 0.039 * high
        + 0.049 * grain
        - 0.54 * freckles
        - 0.23 * socket
        - 0.11 * fold
    )
    if male:
        pigment *= 1 - 0.35 * grey
    midline = 619.3 + 0.95 * np.exp(-(((ax - 9) / 6) ** 2))
    red = 0.39 if male else 0.454
    upper = np.clip((z - midline) / 3, 0, 1)
    diffuse = np.stack(
        [
            red * pigment * (1 + 0.18 * warm),
            0.209 * pigment * (1 - warm),
            0.133 * pigment * (1 - 0.64 * warm),
        ],
        axis=-1,
    )
    lipcolor = np.stack([0.359 - 0.039 * upper, 0.147 - 0.035 * upper, 0.121 - 0.014 * upper], axis=-1)
    lipcolor *= (0.95 + 0.078 * blush + 0.08 * high + 0.047 * layer(3))[:, :, None]
    diffuse += lip[:, :, None] * (lipcolor - diffuse)
    # Fine oblique striations in the lips. Pores and creases share a height channel.
    furrow = np.maximum(0, np.cos(6.6 * x + 0.22 * (z - 620) * x / 6 + 1.4 * vein + 0.36 * blush)) ** 7
    furrow *= np.maximum(0, 0.63 + layer(1.1) * 0.52)
    pores = np.clip((-spots + 0.23 * grain - 1.06) * 0.83, 0, 1)
    pits = pores * (0.53 + 0.31 * cheek + 0.32 * nose)
    height = 0.62 + 0.066 * high + 0.049 * grain + 0.047 * blush - 0.39 * pits - 0.59 * furrow * lip
    rough = (
        0.475
        + 0.044 * blush
        + 0.038 * high
        + 0.055 * spots
        - 0.145 * nose
        - 0.11 * lip
        - 0.046 * stain(0, 712, 21, 17)
    )

    # Shallow orbital folds, smile creases and lateral canthus lines.
    def crease(line, weight, w):
        nonlocal height, diffuse
        d = (z - line + 0.13 * high) / w
        shade = np.exp(-d * d) * weight
        height -= 0.22 * shade
        diffuse *= 1 - 0.165 * shade[:, :, None]

    crease(666.8 + 0.018 * (ax - 29) ** 2 - 0.25 * vein, stain(32, 669, 15, 7), 0.55)
    crease(664 + 0.013 * (ax - 27) ** 2, stain(33, 664, 10, 5), 0.39)
    crease(688.3 - 0.022 * (ax - 32) ** 2, stain(31, 686, 15, 9), 0.51)
    for k in range(3):
        crease(678 + (ax - 43) * (0.33 - 0.37 * k) - 1.4 * k, stain(49, 677, 7, 9), 0.31)
    for k in range(3):
        crease(
            711 + k * 5 + 0.36 * vein + 1.4 * np.sin(0.132 * x + k * 0.45),
            0.5 * stain(13, 716, 23, 14),
            0.45,
        )
    foldline = np.exp(-(((ax - 17 + 0.38 * (z - 637) + 0.19 * vein) / 1.1) ** 2)) * stain(
        22, 632, 13, 12
    )
    height -= 0.15 * foldline
    diffuse *= 1 - (0.13 * foldline + 0.31 * furrow * lip + 0.22 * pits)[:, :, None]
    return diffuse, height, rough


def skin(body, name):
    n = 1792 if name == "Mara" else 1280
    color, height, rough = maps(name, n)
    mat = paint(name + " | Complexion", (0.44, 0.21, 0.152))
    body.data.materials[0] = mat
    tree = mat.node_tree

    def node(kind, x, y):
        a = tree.nodes.new("ShaderNode" + kind)
        a.location = (x, y)
        return a

    link = tree.links.new
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Subsurface Weight"].default_value = 0.31
    bs.inputs["Subsurface Scale"].default_value = 0.002
    bs.inputs["Subsurface Radius"].default_value = (1, 0.43, 0.235)
    bs.inputs["Specular IOR Level"].default_value = 0.37
    rest = body.data.attributes.new("Epidermis", "FLOAT_VECTOR", "POINT")
    for p, r in zip(body.data.vertices, rest.data):
        x, y, z = p.co
        r.vector = (0.5 + 5 * x, (z - 0.571) * 5, 0)
    uv = node("Attribute", -1190, 0)
    uv.attribute_name = rest.name

    def atlas(label, data, y):
        img = bpy.data.images.new(name + " | " + label, n, n, alpha=False)
        img.colorspace_settings.name = "Non-Color"
        pixels = np.ones((n, n, 4), "f")
        pixels[:, :, :3] = np.clip(data, 0, 1)
        img.pixels.foreach_set(pixels.ravel())
        img.pack()
        tx = node("TexImage", -902, y)
        tx.image = img
        tx.extension = "EXTEND"
        link(uv.outputs["Vector"], tx.inputs["Vector"])
        return tx.outputs[0]

    link(atlas("Pigment", color, 302), bs.inputs["Base Color"])
    split = node("SeparateXYZ", -544, -186)
    link(atlas("Skin relief", np.stack([height, rough, rough], axis=-1), -96), split.inputs[0])
    link(split.outputs[1], bs.inputs["Roughness"])
    bump = node("Bump", -300, -380)
    bump.inputs["Strength"].default_value = 0.66
    bump.inputs["Distance"].default_value = 0.00041
    link(split.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])


def sculpt(body, yan):
    blocks = body.data.shape_keys.key_blocks
    for v in body.data.vertices:
        x, y, z = [a * 1000 for a in v.co]
        if z < 550:
            continue

        def region(a, b, w, h):
            return exp(-(((abs(x) - a) / w) ** 2) - ((z - b) / h) ** 2)

        dx = -x * (0.033 if yan else 0.067) * region(0, 666, 118, 123)
        dy = dz = 0
        if y < -75:
            # Lift the central vermilion and relax the unnaturally upturned corners.
            dy += 0.66 * sin(x * 0.13) * region(16, 627, 21, 24)
            dx += x * 0.171 * region(0, 622, 33, 19)
            dy += 2.1 * region(0, 626, 13, 5) - 3.4 * region(0, 615, 13, 5)
            dy -= 1.45 * region(4, 633, 2.4, 6)
            dy -= 3.9 * region(0, 646, 10, 15)
            dy += 1.9 * region(21, 620, 4, 4) + 2.5 * region(17, 641, 2.4, 5)
            dy -= 2.8 * region(43, 656, 16, 11) + 2.6 * region(25, 696, 21, 7)
            dy += 1.3 * region(48, 628, 15, 17)
            dz += 1.0 * region(0, 617, 13, 4) - 0.2 * region(0, 625, 17, 5)
            dz += 0.88 * region(21, 620, 8, 7)
            # Do not move the lid rims off their eyeballs.
            dx *= 1 - min(1, 1.58 * region(29, 678, 25, 14))
            dy *= 1 - min(1, 1.57 * region(29, 678, 22, 10))
            if not yan:
                dy -= 2.3 * region(0, 666, 10, 26) + 2.1 * region(0, 595, 22, 11)
        dz -= (4 if yan else 7) * region(0, 589, 81, 39)
        for block in blocks:
            p = block.data[v.index].co
            p.x += dx * 0.001
            p.y += dy * 0.001
            p.z += dz * 0.001
        v.co = blocks[0].data[v.index].co
    for key, amount in [("Half smile", 0.54), ("Question", 0.56)]:
        for i, p in enumerate(blocks[key].data):
            p.co = blocks[0].data[i].co.lerp(p.co, amount)
