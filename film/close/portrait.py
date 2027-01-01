"""Resculpt the saved two-shot animation without changing the lens cuts."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from stage9 import scene, stage
import bpy
from math import sin, cos, pi, exp
from random import Random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from stage import key, light, paint, render, solid
from dermis import skin, sculpt


def strands(rig, name, paths, m, r, bone="head"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 0
    for line in paths:
        sp = cu.splines.new("POLY")
        sp.points.add(len(line) - 1)
        for v, (x, y, z, w) in zip(sp.points, line):
            v.co = (x, y, z, 1)
            v.radius = w
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    rig.users_collection[0].objects.link(o)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = bone
    o.location = -rig.data.bones[bone].tail_local
    return o


def brows(rig, body, yan, rng, bvh):
    brown = paint("Brow hair", (0.061, 0.026, 0.014) if yan else (0.024, 0.014, 0.009), rough=0.56)
    lightbrown = paint(
        "Brow hair | fine", (0.127, 0.058, 0.032) if yan else (0.071, 0.043, 0.028), rough=0.57
    )
    for s in [1, -1]:
        groups = [[], []]
        for j in range(468 if yan else 610):
            t = rng.random()
            base = 0.699 + (0.004 if yan else 0.002) * sin(pi * t) - 0.005 * t * t + s * 0.00088
            z = base + (0.0027 if yan else 0.00347) * rng.gauss(0, 0.63) * (1 - 0.64 * t * t)
            x = 0.011 + 0.041 * t + rng.gauss(0, 0.00063)
            length = rng.uniform(0.0028, 0.0076)
            a = rng.uniform(0.89, 1.66) * exp(-t * 6) - 0.63 * t * t + 0.36 + rng.gauss(0, 0.24)
            path = []
            for i in range(6):
                u = i / 5
                q = x + u * length * cos(a - 0.25 * u)
                h = z + u * length * sin(a - 0.51 * u)
                hit = bvh.ray_cast((s * q, -0.3, h), (0, 1, 0))[0]
                if hit is None:
                    break
                path.append((s * q, hit.y - 0.00048 - 0.00078 * sin(pi * u), h, 1.05 - 0.97 * u * u))
            if len(path) == 6:
                groups[j % 5 == 1].append(path)
        for g, m in zip(groups, [brown, lightbrown]):
            o = strands(rig, "Supercilium", g, m, 0.000072 if yan else 0.000083)
            x, y, z = o.location
            for f in [1, 6, 16, 24, 46, 120]:
                u = f + (0 if yan else 56)
                if u > 120:
                    continue
                key(o, u, location=(x, y, z + (0.00214 if f in (16, 24) else 0)))
    # Explicitly follow both sides of the actual eyelid contour.
    for sign, side in [(1, ".L"), (-1, ".R")]:
        for upper in [True, False]:
            paths = []
            row = [7153, 7152, 7151, *range(7133, 7139)] if upper else list(range(7150, 7141, -1))
            for j in range(124 if upper else 65):
                q = rng.uniform(0, len(row) - 1.001)
                k = int(q)
                x, y, z = body.data.vertices[row[k]].co.lerp(body.data.vertices[row[k + 1]].co, q - k)
                length = rng.uniform(0.0035, 0.0078) * (0.98 if yan else 0.84) * (1 if upper else 0.52)
                angle = rng.uniform(0.16, 0.48)
                bend = rng.uniform(-0.24, 0.19) + 0.65 * q / len(row)
                paths.append(
                    [
                        (
                            sign * (x + bend * length * u),
                            y + 0.00018 - length * (u - 0.21 * u * u),
                            z
                            + (1 if upper else -1)
                            * (0.00034 + length * (angle * u**2 + 0.23 * u**3 - 0.12 * u)),
                            1 - 0.94 * u * u,
                        )
                        for u in [i / 6 for i in range(7)]
                    ]
                )
            strands(
                rig,
                "Cilia",
                paths,
                brown,
                0.000096,
                ("orbicularis03" if upper else "orbicularis04") + side,
            )


def eye(o):
    o.scale = (0.948,) * 3
    tree = o.material_slots[0].material.node_tree
    if tree.nodes.get("Iris only"):
        return
    nodes = tree.nodes
    mask = nodes.new("ShaderNodeMapRange")
    mask.name = "Iris only"
    mask.location = (-388, -525)
    for i, x in enumerate([0.52, 0.605, 0.83, 0], 1):
        mask.inputs[i].default_value = x
    link = tree.links.new
    link(next(n for n in nodes if n.type == "MATH").outputs[0], mask.inputs[0])
    link(mask.outputs[0], next(n for n in nodes if n.type == "MIX_RGB").inputs[0])
    ramp = next(n for n in nodes if n.type == "VALTORGB").color_ramp
    ramp.elements[-1].color = (0.238, 0.142, 0.124, 1)
    ramp.elements[-2].color = (0.39, 0.337, 0.308, 1)
    for i, v in [(2, 0.32), (1, 0.305)]:
        ramp.elements[i].position = v
    bs = nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.103
    bs.inputs["Coat Roughness"].default_value = 0.072


def groom(rig, yan, rng, bvh):
    # Strands sweep out from the part in loose clumps, with a much sparser hairline.
    palette = (
        [(0.041, 0.011, 0.006), (0.086, 0.024, 0.009), (0.14, 0.047, 0.021)]
        if yan
        else [(0.011, 0.006, 0.004), (0.026, 0.013, 0.008), (0.057, 0.029, 0.016)]
    )
    mats = [paint("Chestnut", c, rough=0.44) for c in palette]
    paths = [[], [], []]
    origin = Vector((0, -0.046, 0.70))

    def surface(a, u):
        # Comb back from the temples on the actual skull.
        bound = (
            0.49
            - 0.69 * (1 - cos(a))
            - 0.237 * exp(-(((cos(a) - 0.45) / 0.24) ** 2))
            + 0.052 * sin(5 * a + 0.75)
        )
        lat = bound + (pi / 2 - bound) * u
        d = Vector((sin(a) * cos(lat), -cos(a) * cos(lat), sin(lat)))
        hit = bvh.ray_cast(origin + d * 0.225, -d)[0]
        if hit is None:
            hit = origin + d * 0.085
        return hit, d

    # Fine graded roots and a dark underlayer set well behind the roots.
    sys.path.insert(0, str(stage.ROOT / "film/performance"))
    from mara import rings

    n = 192
    cap = []
    for j in range(24):
        u = 0.068 + 0.932 * j / 23
        for i in range(n):
            a = 2 * pi * i / n
            hit, d = surface(a, u)
            cap.append(hit + d * (0.00036 + 0.008 * sin(pi * u)))
    mesh = bpy.data.meshes.new("Undercoat")
    mesh.from_pydata(cap, [], rings(24, n))
    mesh.materials.append(mats[0])
    o = bpy.data.objects.new("Undercoat", mesh)
    rig.users_collection[0].objects.link(o)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = "head"
    o.location = -rig.data.bones["head"].tail_local
    for j in range(345):
        az = rng.uniform(-2.3, 2.3)
        phase = rng.random() * 6.28
        for k in range(13):
            a = az + rng.gauss(0, 0.023)
            fly = rng.random() < 0.033
            depth = rng.gauss(0, 0.016) - 0.046 * fly
            amp = rng.uniform(0.003, 0.012) + fly * 0.009
            path = []
            for i in range(19):
                t = i / 18
                u = depth * (1 - t) + t
                sweep = 0.46 * sin(pi * t) + 0.21 * t
                angle = a + sweep + 0.031 * sin(phase + 9 * t) * sin(pi * t)
                hit, d = surface(angle, u)
                p = hit + d * (-0.00063 + (0.009 + amp) * sin(pi * t) ** 0.65 + 0.005 * t)
                path.append((*p, 0.83 + 0.17 * sin(pi * t) - 0.78 * t**4))
            paths[rng.choices([0, 1, 2], weights=(4, 5, 1))[0]].append(path)
    # Layered side locks fall from a side part, with a different arc and
    # silhouette for each character.
    for j in range(152):
        s = rng.choice([-1, 1])
        a = rng.uniform(0.92, 2.85)
        phase = rng.random() * 6.28
        wave = rng.uniform(0.003, 0.013)
        part = -0.019 if yan else 0.018
        for k in range(14):
            angle = a + rng.gauss(0, 0.024) + (0 if yan else 0.19)
            h = rng.gauss(0, 0.0036)
            growth = rng.gauss(0, 0.006)
            path = []
            for i in range(26):
                t = i / 25
                theta = t * (2.77 if yan else 1.87)
                w = sin(min(theta, 1.81 if yan else 2.17))
                az = (
                    angle
                    + 0.13 * sin(phase + theta * 1.52)
                    + (0.05 if yan else 0.11) * sin(11 * t + phase)
                )
                x = part * (1 - w) + s * (
                    ((0.093 if yan else 0.080) + h) * w * sin(az) + wave * w * 0.38
                )
                y = -0.052 - (0.118 + h) * cos(az) * w
                z = 0.704 + (0.121 + h) * cos(theta) + growth * t**4 - (0.015 * t**4 if yan else 0)
                path.append((x, y, z, 1.17 - 0.99 * t**5))
            paths[rng.choices([0, 1, 2], weights=(5, 4, 1))[0]].append(path)
    # Broken fringe with a directional wave. Fine baby hairs soften the hairline.
    for j in range(63):
        origin_x = rng.uniform(-0.061, 0.042)
        phase = rng.random() * 6.28
        sweep = rng.uniform(0.022, 0.048)
        length = rng.uniform(0.058, 0.093) if yan else rng.uniform(0.066, 0.099)
        if yan and origin_x < -0.014:
            sweep *= -0.73
        for k in range(13):
            v = origin_x + rng.gauss(0, 0.0021)
            y0 = -0.165 + 0.048 * (v / 0.077) ** 2
            end = length + rng.gauss(0, 0.0029)
            path = []
            for i in range(20):
                u = i / 19
                x = v + sweep * (u * u - 0.23 * u) + 0.003 * cos(phase + u * 5)
                z = 0.812 - end * u**1.67 + 0.003 * sin(phase + u * 4)
                y = -0.086 + (y0 + 0.086) * sin(u * 1.65) + 0.004 * sin(phase + u * 5)
                path.append((x, y, z, 1.08 - u**4))
            paths[rng.choice([0, 1, 1, 2])].append(path)
    # Fine perimeter hairs catch the grazing light from the aisle.
    for j in range(220):
        s = rng.choice((-1, 1))
        z = rng.uniform(0.736, 0.779)
        az = rng.uniform(0.82, 1.76)
        q = rng.uniform(0.114, 0.205) if yan else rng.uniform(0.048, 0.107)
        phase = rng.random() * 6.28
        path = []
        for i in range(19):
            u = i / 18
            a = az + 0.051 * sin(u * 6 + phase)
            r = 0.083 + 0.022 * sin(pi * u) + 0.003 * cos(phase + u * 5)
            path.append((s * r * sin(a), -0.051 - r * cos(a), z - q * u, 0.94 - 0.88 * u**3))
        paths[1 + j % 2].append(path)
    for i, (g, m) in enumerate(zip(paths, mats)):
        o = strands(rig, "Loose ends", g, m, 0.00019 if i < 2 else 0.000108)
        o.shape_key_add(name="Roots")
        k = o.shape_key_add(name="Settle")
        k.slider_min = -1
        for p in k.data:
            p.co.x += 0.004 * min(1, max(0, (0.72 - p.co.z) / 0.132)) ** 2
        for f, v in [(1, 0), (26, 0.93), (42, -0.49), (52, 0.13), (60, 0)]:
            key(k, f + (0 if yan else 56), value=v)


def portrait(name):
    yan = name == "Li Yan"
    rig = scene.objects[name]
    objects = rig.users_collection[0].objects
    rng = Random(519 if yan else 87)
    body = next(o for o in objects if o.name.startswith("body"))
    skin(body, name)
    sculpt(body, yan)
    bvh = BVHTree.FromPolygons(
        [v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons]
    )
    for o in list(objects):
        if (
            o.name.startswith(("Brow", "Fringe", "Lashes", "Bob", "Crop", "Strands", "Loose ends"))
            or "eyelash" in o.name
        ):
            o.hide_render = True
        if o.name.startswith("Cornea"):
            eye(o)
        if o.name.startswith("Rim"):
            o.data.bevel_depth = 0.00089
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
                0.24,
                0.103,
                0.038,
                1,
            )

        if o.name.startswith("Lens"):
            tree = o.data.materials[0].node_tree
            next(n for n in tree.nodes if n.type == "MIX_SHADER").inputs[0].default_value = 0.004
    # Fit the closed lids to the smaller corneal radius.
    for suffix in [".L", ".R"]:
        for f in range(1, 121):
            t = f if yan else f - 56
            blink = t - (20 if yan else 41)
            if -2 <= blink <= 5:
                scene.frame_set(f)
                b = rig.pose.bones["orbicularis03" + suffix]
                angle = b.rotation_euler.x
                key(b, f, rotation_euler=(angle - 0.079 * max(0, (angle - 0.09) / 0.596), 0, 0))
    scene.frame_set(1)
    brows(rig, body, yan, rng, bvh)
    groom(rig, yan, rng, bvh)
    if not yan:
        paths = []
        for i in range(17700):
            x = rng.uniform(-0.069, 0.069)
            z = rng.uniform(0.579, 0.637)
            if z > 0.61 + 0.023 * abs(x / 0.069) + rng.gauss(0, 0.005) and (abs(x) > 0.021 or z < 0.627):
                continue
            if abs(x) < 0.022 and z > 0.631:
                continue
            if abs(x) < 0.022 and 0.601 < z < 0.627:
                continue
            hit = bvh.ray_cast((x, -0.25, z), (0, 1, 0))[0]
            if not hit or hit.y > -0.068:
                continue
            l = rng.uniform(0.00044, 0.00138)
            paths.append(
                [
                    (x, hit.y + 0.0004, z, 0.94),
                    (x + x * l * 4, hit.y - 0.00045, z - l * 0.55, 0.78),
                    (x + x * l * 5, hit.y - 0.00058, z - l, 0.12),
                ]
            )
        strands(rig, "Whiskers", paths, paint("Beard", (0.042, 0.023, 0.016), rough=0.69), 0.000059)


for name in ["Li Yan", "Ilya"]:
    portrait(name)
for o in scene.objects:
    if o.type == "LIGHT":
        o.data.energy *= 0.12 if not o.name.startswith(("Aisle", "Blue spill")) else 0.54
light("Cabin softbox", (-0.68, 0.54, 1.64), (0, 0.14, 1.18), 9.1, (1, 0.82, 0.674), 0.39, 0.55)
light("Reflected display", (0.75, 0.68, 1.43), (0, 0.22, 1.18), 3.9, (0.71, 0.81, 1), 0.47, 0.45)
light("Ceiling strip", (0.06, -0.21, 1.71), (0, 0.1, 1.21), 7, (0.94, 0.93, 1), 0.87, 0.115)
for x in [0.22, -0.28, 0.61, -0.58]:
    card = solid(
        None, paint("Cool reflection", (0.81, 0.89, 1), glow=19), (x, 0.55, 1.235), (0.124, 0.001, 0.037)
    )
    card.visible_camera = card.visible_shadow = card.visible_diffuse = False
light("Hair bounce", (0.91, -0.054, 1.52), (0.36, 0.1, 1.20), 3.7, (1, 0.74, 0.51), 0.21, 0.34)
scene.view_settings.exposure = -0.39
scene.view_settings.look = "AgX - Medium High Contrast"
render("portrait", 120)
