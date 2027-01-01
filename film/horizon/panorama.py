"""A stabilized Earth horizon on the D1 and D6 OLED panels."""

from math import pi, tau, sin, cos, asin, atan2
import bpy
from stage import ROOT, obj, paint

EARTH, ORBIT = 6371, 6791


def display(end):
    m = paint("OLED | Earth • cylindrical remap", (0.003, 0.006, 0.01), 0.16, 0.29)
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes["Principled BSDF"]
    bs.inputs["Emission Strength"].default_value = 2.1
    bs.inputs["Specular IOR Level"].default_value = 0.12
    uv = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    link(uv.outputs["UV"], mapping.inputs[0])
    # Equatorial ground track. The same longitude advances behind every seam.
    for f in (1, end):
        offset = mapping.inputs["Location"]
        offset.default_value[0] = 7.66 * (f - 1) / (24 * tau * ORBIT)
        offset.keyframe_insert("default_value", frame=f)
    act = m.node_tree.animation_data
    for curve in act.action.layers[0].strips[0].channelbag(act.action_slot).fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation = "LINEAR"

    def layer(key):
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(ROOT / f"renders/flyby/8k_earth_{key}.jpg"))
        tex.image.pack()
        link(mapping.outputs[0], tex.inputs[0])
        return tex.outputs[0]

    clouds = nodes.new("ShaderNodeMixRGB")
    link(layer("clouds"), clouds.inputs[0])
    link(layer("daymap"), clouds.inputs[1])
    clouds.inputs[2].default_value = (2.1, 2.43, 2.6, 1)
    for name, mode in [("Sunlight", "MULTIPLY"), ("Air", "ADD")]:
        tint = nodes.new("ShaderNodeVertexColor")
        tint.layer_name = name
        blend = nodes.new("ShaderNodeMixRGB")
        blend.blend_type = mode
        blend.inputs[0].default_value = 1
        link(clouds.outputs[0], blend.inputs[1])
        link(tint.outputs[0], blend.inputs[2])
        clouds = blend
    link(clouds.outputs[0], bs.inputs["Emission Color"])
    return m


def window(name, mat, center, width, height, span):
    # Sample tightly around tangency. At the limb the surface intercept
    # changes rapidly with depression. Sky rays receive only the air glow.
    all_sky = span == tau
    nx = 512 if all_sky else 256
    cx, cy, cz = center
    points, faces, uv, sun, air = [], [], [], [], []
    for i in range(nx + 1):
        angle = span * (i / nx - 0.5)
        x, y = sin(angle), -cos(angle)
        horizon = 0.635 - 0.146 * (2 * i / nx - 1) ** 2 + 0.039 * sin(angle)
        if all_sky:
            horizon = asin(EARTH / ORBIT) / pi
        rows = [horizon - horizon * (1 - j / 64) ** 2 for j in range(64)]
        rows += [horizon + (1 - horizon) * (j / 32) ** 2 for j in range(33)]
        for j, z in enumerate(rows):
            p = len(points)
            points.append((cx + width * (i / nx - 0.5), cy, cz + height * (z - 0.5)))
            if i and j:
                q = p - len(rows)
                faces.append((q - 1, p - 1, p, q))
            d = (horizon - z) * (pi if all_sky else 0.81)
            nadir = asin(EARTH / ORBIT) - max(d, 0)
            arc = asin(min(1, ORBIT * sin(nadir) / EARTH)) - nadir
            lon = atan2(-x * sin(arc), cos(arc))
            lat = asin(-y * sin(arc))
            uv.append((0.5 + 48 / 360 + lon / tau, 0.5 + lat / pi))
            illumination = 0.84 + 0.52 * cos(angle - 1.07)
            if d >= 0:
                haze = (1 + 15 * d) ** -2
                value = illumination * (1 - 0.92 * haze)
                glow = (0.105 * haze, 0.35 * haze + 0.035, 0.76 * haze + 0.073)
            else:
                value = 0
                haze = (1 - 52 * d) ** -3
                glow = (0.14 * haze, 0.62 * haze, 1.65 * haze)
            sun.append((value * 0.84, value, value * 1.14, 1))
            air.append((*glow, 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(mat)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    layer = mesh.uv_layers.new()
    for loop in mesh.loops:
        layer.data[loop.index].uv = uv[loop.vertex_index]
    for name, colors in [("Air", air), ("Sunlight", sun)]:
        attr = mesh.color_attributes.new(name, "FLOAT_COLOR", "POINT")
        attr.data.foreach_set("color", [v for color in colors for v in color])
    panel = obj(mesh.name, mesh, (0, 0, 0))
    panel["span"] = span
    return panel
