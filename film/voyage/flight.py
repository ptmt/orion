"""Lunar ground track and a bow camera at cutoff. Ship stays at the origin."""

from math import sqrt
import bpy
import numpy as np


def surface(k):
    # Local grid in km. Keep the Moon at 1:100 scale relative to the ship to
    # preserve Cycles precision. Only the ship and two tracking cameras are near.
    rng = np.random.default_rng(907)
    n = 1001
    x = np.linspace(-970, 970, n)
    y = np.linspace(-240, 960, n)
    height = np.zeros((n, n))
    for count, lo, hi in ((80, 22, 79), (920, 6, 24), (6000, 1.8, 7)):
        for _ in range(count):
            a, b, r = rng.uniform((-910, -210, lo), (910, 840, hi))
            xs, ys = [slice(*v.searchsorted([p - 1.6 * r, p + 1.6 * r])) for p, v in ((a, x), (b, y))]
            d = np.hypot((x[xs] - a) / r, (y[ys, None] - b) / r)
            bowl = -0.125 * np.maximum(0, 1 - d * d)
            rim = 0.039 * np.exp(-(((d - 1) / 0.143) ** 2))
            peak = 0.055 * np.exp(-((d / 0.21) ** 2)) if r > 26 else 0
            height[ys, xs] += r * (bowl + rim + peak)
    # Multi-scale highlands with fine regolith in the material.
    for step, amp in [(50, 0.85), (16, 0.41), (5, 0.21), (1, 0.076)]:
        nodes = np.arange(0, n + step, step)
        ramp = np.arange(n)
        levels = rng.normal(0, amp, (len(nodes), len(nodes)))
        rows = [np.interp(ramp, nodes, v) for v in levels]
        height += np.array([np.interp(ramp, nodes, v) for v in np.array(rows).T]).T
    X, Y = np.meshgrid(x, y)
    Z = np.sqrt((1737.4 + height) ** 2 - X * X - Y * Y) - 1837.4
    xyz = np.stack((X, Y, Z), axis=-1).astype("f") * 10
    ix = np.arange(n * n, dtype=np.int32).reshape(n, n)[:-1, :-1].ravel()
    mesh = bpy.data.meshes.new("Polar uplands")
    mesh.vertices.add(n * n)
    mesh.vertices.foreach_set("co", xyz.ravel())
    mesh.loops.add(4 * len(ix))
    mesh.loops.foreach_set("vertex_index", np.stack((ix, ix + 1, ix + n + 1, ix + n), axis=1).ravel())
    mesh.polygons.add(len(ix))
    mesh.polygons.foreach_set("loop_start", 4 * np.arange(len(ix), dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(ix), bool))
    mesh.update()
    moon = k.add(bpy.data.objects.new("Moon • 100 km", mesh))
    mat = k.mat((0.205, 0.204, 0.2))
    t = mat.node_tree
    p = t.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 1
    noise = t.nodes.new("ShaderNodeTexNoise")
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs[0])
    noise.inputs["Scale"].default_value = 0.009
    noise.inputs["Detail"].default_value = 8
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.26
    ramp.color_ramp.elements[0].color = (0.057, 0.056, 0.06, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.42, 0.415, 0.405, 1)
    t.links.new(noise.outputs[0], ramp.inputs[0])
    t.links.new(ramp.outputs[0], p.inputs["Base Color"])
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 7
    bump.inputs["Strength"].default_value = 0.48
    t.links.new(noise.outputs[0], bump.inputs["Height"])
    t.links.new(bump.outputs[0], p.inputs["Normal"])
    mesh.materials.append(mat)
    for f in (1, 144):
        moon.location.x = 50 + 10 * 27.32 * (f - 72.5) / 24
        moon.keyframe_insert("location", frame=f)
    anim = moon.animation_data
    keys = anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    for curve in keys.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"


def cameras(k, camera, stage):
    if stage == "moon":
        for ob in k.s.objects:
            if ob.name.startswith("Stars") or ob.type == "LIGHT":
                ob.hide_render = True
        surface(k)
        k.sun((-0.87, -0.12, 0.305), 5.2, 0.0093).data.color = (1, 0.965, 0.91)
        k.sun((0.45, 0.1, -1), 0.23, 0.85).data.color = (0.64, 0.77, 1)
        return [
            camera(
                k, "limb", 1, 144, 31, (-16, -112, 34), (15, -103, 34), (48, 0, -2), (52, 0, -4), -0.105
            ),
            camera(k, "nadir", 1, 144, 24, (105, -55, 90), (71, -61, 81), (50, 0, 0), (54, 0, 0), -0.08),
        ]
    # The source star directions are already aberrated at Mara's wake-up.
    # Compose with the relative velocity to get the 0.50 c directions.
    from cut import WAKE_SPEED

    beta = (0.5 - WAKE_SPEED) / (1 - 0.5 * WAKE_SPEED)
    for ob in k.s.objects:
        if ob.name.startswith("Stars"):
            for v in ob.data.vertices:
                x, y, z = v.co
                r = v.co.length
                scale = 1 / (1 - beta * x / r)
                v.co = (
                    (x - beta * r) * scale,
                    y * sqrt(1 - beta * beta) * scale,
                    z * sqrt(1 - beta * beta) * scale,
                )
    return [
        camera(k, "bow", 1, 120, 28, (-34, -30, 13), (-46, -47, 16), (12, 0, 0), (25, 0, 0), 0.16),
        camera(k, "flank", 1, 120, 42, (15, -25, -6), (33, -24, -4), (37, -4, 0), (59, -4, 0), -0.14),
    ]
