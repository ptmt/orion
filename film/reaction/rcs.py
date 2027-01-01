"""Final approach and mechanical capture on a shared clock."""

from pathlib import Path
import sys
from math import sin, cos, tau
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from set8 import stage, OUT

stage.OUT = OUT
from stage import scene, key, render, light, camera, obj, solid, tube, bpy
from capture import scout, cradle, smooth, brass, steel, dark, black
from motion import motion


def exhaust():
    # Transparent overlapping shells of an expanding backlit jet. Scatter is
    # exaggerated for visibility. The central stream fades into the outer cone.
    m = bpy.data.materials.new("Sunlit vapour")
    m.use_nodes = True
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    nodes.clear()
    tex = nodes.new("ShaderNodeTexCoord")
    tex.location = (-900, 0)
    split = nodes.new("ShaderNodeSeparateXYZ")
    split.location = (-660, 0)
    link(tex.outputs["Generated"], split.inputs[0])
    shade = nodes.new("ShaderNodeValToRGB")
    shade.location = (-442, 0)
    a, b = shade.color_ramp.elements
    a.color = (0.65, 0.78, 1, 1)
    b.color = (0, 0, 0, 1)
    for t, val in [(0.09, 0.54), (0.29, 0.215), (0.67, 0.037)]:
        shade.color_ramp.elements.new(t).color = (0.68 * val, 0.83 * val, val, 1)
    link(split.outputs["Z"], shade.inputs[0])
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs[1].default_value = 0.108
    link(shade.outputs[0], emit.inputs[0])
    transparent = nodes.new("ShaderNodeBsdfTransparent")
    transparent.location = (0, -218)
    add = nodes.new("ShaderNodeAddShader")
    add.location = (236, 0)
    link(emit.outputs[0], add.inputs[0])
    link(transparent.outputs[0], add.inputs[1])
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (444, 0)
    link(add.outputs[0], output.inputs["Surface"])
    v, faces = [], []
    for k in range(5):
        for i in range(14):
            z = i / 13
            for j in range(24):
                a = tau * j / 24
                radius = (0.012 + 0.003 * k) + (0.052 + 0.049 * k) * z * (
                    1 + 0.126 * sin(4 * a + z * 13)
                )
                v.append((radius * cos(a), radius * sin(a), z * (1 - 0.116 * k)))
                if i:
                    u = len(v) - 1
                    w = u + 1 if j < 23 else u - 23
                    faces.append((u - 24, w - 24, w, u))
    mesh = bpy.data.meshes.new("RCS cone")
    mesh.from_pydata(v, [], faces)
    mesh.materials.append(m)
    return mesh


mist = exhaust()


def nozzle(parent, p, axis, sign):
    v = [0.0, 0.0, 0.0]
    v[axis] = sign
    port = obj("Cold gas", None, p, parent, Vector(v).to_track_quat("Z", "Y").to_euler())
    for z, r, h, mat in [
        (0, 0.059, 0.046, dark),
        (0.028, 0.046, 0.017, brass),
        (0.049, 0.036, 0.046, steel),
        (0.072, 0.043, 0.012, dark),
        (0.079, 0.034, 0.003, black),
    ]:
        tube(port, mat, (0, 0, z), r, h, n=24, bevel=0.002)
    jet = obj("Exhaust", mist, (0, 0, 0.081), port)
    jet.visible_shadow = jet.visible_glossy = jet.visible_diffuse = False
    return jet


def install(body):
    outlets = []
    for s in (-1, 1):
        for k in (-1, 1):
            # Centre the opposed pairs about the spacecraft mass centre.
            for h in (-1, 1):
                solid(body, dark, (s * 0.765, k * 0.473, 0.37 * h), (0.153, 0.14, 0.137), 0.026)
                outlets.append((nozzle(body, (s * 0.765, k * 0.54, h * 0.37), 1, k), 1, k, 0))
                outlets.append((nozzle(body, (s * 0.838, k * 0.473, h * 0.37), 0, s), 0, s, 0))
                outlets.append((nozzle(body, (s * 0.765, k * 0.473, h * 0.436), 2, h), 2, h, k))
    return outlets


for side in (1, -1):
    base = obj("Port" if side == 1 else "Starboard", None, (3.55, -8.36 * side, side * 1.85))
    base.scale.y = side
    body = scout(base, side)
    jaws = cradle(base, side, 213 if side > 0 else 229)
    ports = install(body)
    for f in range(1, 253):
        t = (f - 1) / 24
        pos, _, jets = motion(t, side)
        closure = smooth((t - 8.05 - (0.66 if side < 0 else 0)) / 0.77)
        for jaw in jaws:
            key(jaw, f, location=(0.49, 0, 0.877 - 0.35 * closure))
        key(body, f, location=pos[:3], rotation_euler=(pos[3], 0, 0))
        for jet, axis, sign, lever in ports:
            strength = jets.get((axis, sign), 0)
            if lever:
                strength = max(strength, jets.get((3, sign * lever), 0))
            # The pair on the hidden face brakes the inward approach.
            length = min(0.91, -pos[1] + 0.037) if axis == 1 and sign == 1 else 0.91
            size = 0.0002 + strength * (0.94 + 0.08 * cos(f * 1.7))
            key(jet, f, scale=(size, size, length * size))
    light("Limb", (-1.6, -2.36, 3.8), (0, 0, 0), 98, (0.42, 0.63, 1), 2, 0.35, base)
    light("Service strip", (1.87, -0.38, 1.66), (0.45, 0, 0.65), 38, (1, 0.61, 0.29), 1.25, 0.09, base)
    light("Inspection lamp", (-2.3, -3.5, 0.96), (-0.32, -1, 0), 153, (0.75, 0.87, 1), 1.6, 0.33, base)
    if side == 1:
        camera(1, "Drift", (3.43, -7.26, 3.45), (-0.24, -0.91, 0), 42, 3.1, base)
        camera(45, "Trim", (3.61, -2.61, 0.91), (0.486, -0.845, -0.087), 44, 4, base)
        camera(145, "Seat", (2.47, -1.09, 1.28), (0.483, 0.011, 0.769), 46, 4.7, base)
        camera(193, "Port bushing", (1.12, -1.95, 0.87), (0.485, -0.055, 0.735), 56, 1.65, base)
    else:
        camera(217, "Starboard bushing", (3.34, 10.85, -0.50), (3.953, 8.42, -1.18), 64, 1.85)
        camera(89, "Counterpulse", (6.63, 13.47, -0.15), (3.38, 8.64, -1.77), 47, 4)
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.angle, sun.color = 5, 0.009, (1, 0.835, 0.61)
obj("Sun", sun, (0, 0, 0), rot=(-0.69, 1.04, 0))
scene.view_settings.exposure = -0.35
scene.cycles.transparent_max_bounces = 18
scene.cycles.max_bounces = 2
scene.cycles.use_animated_seed = False
scene.render.resolution_x, scene.render.resolution_y = 1200, 500
render("rcs", 252)
