"""Earth-centred shells in the spacecraft's local frame, one Blender unit per metre."""

from math import radians
from pathlib import Path
import bpy
from mathutils import Vector

ASSETS = Path(__file__).resolve().parents[2] / "renders" / "flyby"
RADIUS = 6_371_000
ALTITUDE = 420_000


def shell(name, height, root):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=384, ring_count=192)
    ob = bpy.context.object
    ob.name = name
    ob.parent = root
    ob.scale = (RADIUS + height,) * 3
    for polygon in ob.data.polygons:
        polygon.use_smooth = True
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.cycles.emission_sampling = "NONE"
    ob.data.materials.append(mat)
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, *inputs):
        n = tree.nodes.new("ShaderNode" + kind)
        for key, value in inputs:
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, n.inputs[key])
            else:
                n.inputs[key].default_value = value
        return n

    return ob, node


def image(node, filename):
    tex = node("TexImage")
    tex.image = bpy.data.images.load(str(ASSETS / filename))
    return tex.outputs[0]


def ramp(node, value, stops):
    n = node("ValToRGB", ("Fac", value))
    r = n.color_ramp
    r.elements.remove(r.elements[-1])
    for i, (pos, c) in enumerate(stops):
        el = r.elements.new(pos) if i else r.elements[0]
        el.position = pos
        el.color = (*c, 1)
    return n.outputs[0]


def build(scene, revised=False):
    scene.world.node_tree.nodes.get("Background").inputs[
        "Strength"
    ].default_value = 0.005
    root = bpy.data.objects.new("Earth / orbital ground track", None)
    scene.collection.objects.link(root)
    root.location = Vector((0.035, 0.31, -1)).normalized() * (RADIUS + ALTITUDE)
    root.rotation_euler = (radians(79), 0, radians(-27 if revised else -37))
    if revised:
        root.location = Vector((0.12, 0.28, -1)).normalized() * (RADIUS + ALTITUDE)
    # Apparent ground motion in the local orbital frame, about 7.2 km/s.
    for f in (0, scene.frame_end + 1):
        root.rotation_euler.y = (f - 1) * 7200 / (24 * RADIUS)
        root.keyframe_insert("rotation_euler", frame=f)
    for layer in root.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = "LINEAR"

    _, n = shell("Earth / ocean and land", 0, root)
    base = image(n, "8k_earth_daymap.jpg")
    base = n(
        "HueSaturation",
        ("Saturation", 0.64),
        ("Value", 0.42 if revised else 0.67),
        ("Color", base),
    ).outputs[0]
    ocean = n(
        "BsdfPrincipled",
        ("Base Color", base),
        ("Roughness", 0.46),
        ("Specular IOR Level", 0.13),
    )
    n("OutputMaterial", ("Surface", ocean.outputs[0]))

    _, n = shell("Weather / 7 km", 7000, root)
    clouds = image(n, "8k_earth_clouds.jpg")
    uv = n("TexCoord").outputs["Generated"]
    weather = n(
        "TexNoise",
        ("Vector", uv),
        ("Scale", 780),
        ("Detail", 8),
        ("Roughness", 0.68),
        ("Distortion", 0.35),
    )
    var = n("Math", (0, weather.outputs[0]), (1, 0.48))
    var.operation = "SUBTRACT"
    mask = n("Math", (0, clouds), (1, var.outputs[0]))
    alpha = n(
        "MapRange", ("Value", mask.outputs[0]), ("From Min", 0.055), ("From Max", 0.6)
    )
    bump = n(
        "Bump", ("Height", weather.outputs[0]), ("Distance", 1600), ("Strength", 0.55)
    )
    opaque = n(
        "BsdfDiffuse", ("Color", (0.82, 0.86, 0.91, 1)), ("Normal", bump.outputs[0])
    )
    mix = n(
        "MixShader",
        (0, alpha.outputs[0]),
        (1, n("BsdfTransparent").outputs[0]),
        (2, opaque.outputs[0]),
    )
    n("OutputMaterial", ("Surface", mix.outputs[0]))

    # Approximate optical path through a thin atmosphere using the ray incidence
    # at the outer shell. Non-camera rays pass through without extra shadowing.
    ob, n = shell("Limb / 80 km", 80000, root)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    mu = n("LayerWeight", ("Blend", 0.5)).outputs["Facing"]
    blue = ramp(
        n,
        mu,
        [
            (0, (0.025, 0.11, 0.29)),
            (0.73, (0.044, 0.18, 0.44)),
            (0.84, (0.19, 0.49, 0.94)),
            (0.862, (0.04, 0.27, 0.87)),
            (0.91, (0.004, 0.044, 0.21)),
            (1, (0, 0, 0)),
        ],
    )
    haze = ramp(
        n,
        mu,
        [
            (0, (0.04,) * 3),
            (0.72, (0.15,) * 3),
            (0.84, (0.94,) * 3),
            (0.86, (1,) * 3),
            (1, (0,) * 3),
        ],
    )
    mix = n(
        "MixShader",
        (0, haze),
        (1, n("BsdfTransparent").outputs[0]),
        (2, n("Emission", ("Color", blue)).outputs[0]),
    )
    n("OutputMaterial", ("Surface", mix.outputs[0]))

    if revised:
        for layer in root.children:
            layer.rotation_euler.z = radians(-112)
