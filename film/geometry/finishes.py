"""Second pass. Surface scales use object coordinates in metres."""

import bpy
from math import sin, cos, tau, pi
from mathutils import Vector


def coat(name, color, metal, rough, scale, bump, spread, stretch=(1, 1, 1)):
    mat = bpy.data.materials[name]
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    for node in list(tree.nodes):
        if node.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            tree.nodes.remove(node)

    def connect(a, b):
        tree.links.new(a, b)

    def noise(coords, freq):
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = freq
        n.inputs["Detail"].default_value = 3
        connect(coords, n.inputs["Vector"])
        return n.outputs["Fac"]

    def tint(value, lo, hi):
        r = tree.nodes.new("ShaderNodeValToRGB")
        for el, v in zip(r.color_ramp.elements, (lo, hi)):
            el.color = (*v, 1)
        connect(value, r.inputs[0])
        return r.outputs[0]

    bs.inputs["Metallic"].default_value = metal
    coords = tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    # Deposit variation at centimetre scales. Keep the specular lobe independent.
    tone = noise(coords, 3.2)
    island = tree.nodes.new("ShaderNodeNewGeometry").outputs["Random Per Island"]
    variation = tree.nodes.new("ShaderNodeMixRGB")
    variation.inputs[0].default_value = 0.55
    connect(tone, variation.inputs[1])
    connect(island, variation.inputs[2])
    connect(
        tint(
            variation.outputs[0], [c * 0.67 for c in color], [c * 1.33 for c in color]
        ),
        bs.inputs["Base Color"],
    )
    axis = tree.nodes.new("ShaderNodeVectorMath")
    axis.operation = "MULTIPLY"
    axis.inputs[1].default_value = stretch
    connect(coords, axis.inputs[0])
    micro = noise(axis.outputs[0], scale)
    connect(
        tint(micro, [rough - spread] * 3, [rough + spread] * 3), bs.inputs["Roughness"]
    )
    relief = tree.nodes.new("ShaderNodeBump")
    relief.inputs["Distance"].default_value = bump
    relief.inputs["Strength"].default_value = 0.32
    connect(micro, relief.inputs["Height"])
    connect(relief.outputs[0], bs.inputs["Normal"])
    return mat


def apply(scene, box, ring, radial, emit, parts):
    for ob in scene.objects:
        if ob.type == "LIGHT" and not ob.hide_render:
            data = ob.data
            if data.type == "SUN":
                ob.rotation_euler = (
                    Vector((0.30, -0.27, -1)).to_track_quat("-Z", "Y").to_euler()
                )
                data.energy = 11
                data.color = (1, 0.86, 0.67)
            elif ob.location.x > 30:
                data.energy = 0
            else:
                ob.location = (27, -54, -50)
                ob.rotation_euler = (
                    (Vector((29, 0, 0)) - ob.location)
                    .to_track_quat("-Z", "Y")
                    .to_euler()
                )
                data.size = 112
                data.energy = 39200
                data.color = (0.41, 0.66, 1)
        if ob.type == "FONT" and "/" in ob.name:
            ob.location.x = -0.42518
            ob.data.extrude = 0.00002
            ob.visible_shadow = False
    coat("Graphite sectors", (0.065, 0.078, 0.09), 0.22, 0.51, 310, 0.00015, 0.11)
    coat("Pale ceramic", (0.36, 0.34, 0.31), 0.09, 0.42, 450, 0.00009, 0.12)
    coat("Warm ceramic", (0.62, 0.598, 0.545), 0.13, 0.37, 61, 0.00054, 0.13)
    coat(
        "Satin titanium",
        (0.44, 0.49, 0.51),
        0.83,
        0.24,
        310,
        0.000045,
        0.11,
        (0.06, 1, 0.08),
    )
    coat(
        "Turned aluminium",
        (0.64, 0.65, 0.66),
        0.87,
        0.21,
        520,
        0.000032,
        0.1,
        (0.06, 0.08, 1),
    )
    coat("Vermilion", (0.58, 0.064, 0.012), 0.32, 0.34, 90, 0.00025, 0.06)
    coat("Safety ochre", (0.92, 0.228, 0.018), 0.21, 0.33, 91, 0.00017, 0.08)
    coat("Black oxide", (0.024, 0.028, 0.03), 0.61, 0.39, 220, 0.00008, 0.07)
    coat(
        "Thermal blankets", (0.59, 0.487, 0.337), 0.83, 0.24, 16, 0.014, 0.09, (1, 1, 2)
    )
    coat("Foil", (0.74, 0.41, 0.136), 0.91, 0.25, 28, 0.005, 0.14)
    dress(box, ring, radial, emit, parts)


def dress(box, ring, radial, emit, parts):
    m = bpy.data.materials
    tape, ink, metal, copper, foil, linen = (
        m[name]
        for name in (
            "Safety ochre",
            "Black oxide",
            "Turned aluminium",
            "Foil",
            "Thermal blankets",
            "Warm ceramic",
        )
    )
    origin = Vector()
    # Tile inspection strips and recessed edge joints. Only the close sector is legible.
    for i in range(7, 10):
        count = 12 * (i + 1)
        for j in range(count):
            a = tau * (j + 0.5) / count
            if not 2.5 < a < 3.52:
                continue
            r = 0.865 + i * 0.69
            for sign in (-1, 1):
                box(
                    ink,
                    radial(origin, -0.4252, r + sign * 0.297, a),
                    (0.00045, 0.002, 0.212),
                    a,
                )
                box(
                    metal,
                    radial(origin, -0.4253, r + sign * 0.301, a),
                    (0.00048, 0.001, 0.212),
                    a,
                )
                for k in (-1, 1):
                    box(
                        tape,
                        radial(origin, -0.434, r + sign * 0.224, a + 0.013 * k),
                        (0.001, 0.022, 0.0045),
                        a,
                    )
            if j % 3 != 0:
                for k in range(20):
                    width = 0.0012 * ((7 * j + 5 * k) % 3 + 1)
                    box(
                        ink,
                        radial(origin, -0.42524, r + 0.055 + 0.005 * k, a + 0.008),
                        (0.00052, width, 0.022),
                        a,
                    )
                box(
                    ink,
                    radial(origin, -0.4253, r + 0.105, a + 0.011),
                    (0.00055, 0.104, 0.003),
                    a,
                )
    # The previously flat black pads either side of the main bolt are captive clips.
    for i in range(96):
        a = tau * i / 96
        for sign in (-1, 1):
            b = a + sign * 0.017
            box(metal, radial(origin, -0.466, 7.77, b), (0.011, 0.14, 0.026), b)
            for radius in (7.72, 7.82):
                box(ink, radial(origin, -0.474, radius, b), (0.009, 0.017, 0.015), b)
    emit("Shield / retaining clips and witness marks")

    # Quilted forward blanket gores. Pin the four edges and model broad billows,
    # diagonal creases and the compression around sewn corners in the mesh.
    from math import sqrt

    for i, ra, rb in [(1, 5.76, 5.36), (3, 4.76, 3.82)]:
        verts, faces = parts.setdefault(foil, ([], []))
        for j in range(24):
            start = len(verts)
            nx, ny = 18, 36
            for k in range(nx + 1):
                u = k / nx
                for l in range(ny + 1):
                    v = l / ny
                    angle = (j + 0.017 + 0.966 * v) * tau / 24
                    f = sin(pi * u) * sin(pi * v)
                    crease = 0.011 * sin(22 * u + 37 * v + j) + 0.006 * sin(
                        45 * v - 13 * u + 2 * j
                    )
                    lift = 0.017 + 0.074 * sqrt(f) + sqrt(f) * crease
                    r = ra + (rb - ra) * u
                    verts.append(radial(origin, 20.5 - 0.4 * (i + u) - lift, r, angle))
                    if k and l:
                        h = start + k * (ny + 1) + l
                        faces.append((h - ny - 2, h - 1, h, h - ny - 1))
    # Narrow seam binding on the forward shell, terminating at the truss adapter.
    for x, r in [(18.96, 3.82), (19.35, 4.76), (19.76, 5.36), (20.15, 5.76)]:
        ring(origin, copper, x, 0.06, r - 0.05, r + 0.028, 160)
    emit("Habitat / stitched thermal blankets")

    def harness(name, mat, path, gauge):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = gauge
        data.bevel_resolution = 2
        spline = data.splines.new("BEZIER")
        spline.bezier_points.add(len(path) - 1)
        for p, co in zip(spline.bezier_points, path):
            p.co = co
            p.handle_left_type = p.handle_right_type = "AUTO"
        ob = bpy.data.objects.new(name, data)
        bpy.data.collections["Habitat"].objects.link(ob)
        data.materials.append(mat)

    for a in (pi - 0.43, pi + 0.43, pi - 0.88, pi + 0.88):
        for j, mat in enumerate((ink, copper, metal, ink)):
            b = a + j * 0.017
            path = [
                radial(origin, x, r, b)
                for x, r in [
                    (16.2, 1.3),
                    (17.36, 2.38),
                    (18.3, 4.56),
                    (20, 6.21),
                    (21.72, 6.17),
                ]
            ]
            for k in range(6):
                path.extend(
                    [
                        radial(origin, 22.43 + 3 * k, 6.16, b),
                        radial(origin, 23.91 + 3 * k, 6.12, b + 0.003),
                    ]
                )
            path.extend(
                [
                    radial(origin, 39.35, 6.14, b),
                    radial(origin, 41.25, 3.2, b),
                    radial(origin, 42, 1.43, b),
                ]
            )
            harness("Jacketed feed", mat, path, 0.039)
        for k in range(12):
            x = 21 + 1.5 * k
            box(
                metal,
                radial(origin, x, 6.144, a + 0.025),
                (0.094, 0.181, 0.476),
                a + 0.025,
            )
            box(
                ink,
                radial(origin, x, 6.225, a + 0.025),
                (0.051, 0.042, 0.41),
                a + 0.025,
            )
    for j in range(8):
        a = tau * (j + 0.5) / 8
        for i in range(3):
            path = [
                radial(origin, 0.41, 4.2, a),
                radial(origin, 2.6, 2.87, a + 0.105),
                radial(origin, 4, 2.62, a + 0.08),
            ]
            path.extend(
                radial(
                    origin,
                    4.5 + k * 0.835,
                    2.62 + 0.044 * sin(2 * k),
                    a + 0.084 + 0.025 * i,
                )
                for k in range(8)
            )
            path.append(radial(origin, 11.4, 1.65, a))
            harness("Spine loom", (metal, ink, copper)[i], path, 0.026)
    emit("Habitat / line clamps")
