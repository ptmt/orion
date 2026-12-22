"""Small-scale dressing for the original D3 fixtures."""

from math import cos, sin, tau
from random import Random
import bpy
from mathutils import Matrix, Vector
from mara import finish


def dress(room, deck):
    stage = bpy.data.collections.new("D3 • day 1899")
    bpy.context.scene.collection.children.link(stage)
    rng = Random(76)
    porcelain = finish("Stoneware", (0.47, 0.54, 0.51), 0.31, 640)
    rim = finish("Glaze", (0.05, 0.13, 0.15), 0.19)
    metal = finish("Retainer", (0.26, 0.32, 0.34), 0.22)
    metal.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.82
    charcoal = finish("Cup grip", (0.018, 0.035, 0.038), 0.69, 380)
    bone = finish("Stencil", (0.91, 0.79, 0.53), 0.61)
    slate = finish("Empty cup", (0.024, 0.08, 0.105), 0.38)
    rust = finish("Mara • thermos", (0.52, 0.095, 0.006), 0.44, 560)
    sauce = finish("Porridge", (0.57, 0.306, 0.11), 0.50)
    fruit = [
        finish("Fruit", v, 0.29, 820)
        for v in ((0.8, 0.24, 0.022), (0.6, 0.11, 0.015), (0.84, 0.34, 0.044))
    ]
    dark = bpy.data.materials["Carbon"]

    def add(name, data, pos, mat):
        ob = bpy.data.objects.new(name, data)
        stage.objects.link(ob)
        ob.matrix_world = deck @ Matrix.Translation(pos)
        data.materials.append(mat)
        return ob

    def turn(name, p, profile, m, n=72):
        vs = [(r * cos(tau * i / n), r * sin(tau * i / n), h) for r, h in profile for i in range(n)]
        faces = [
            (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            for j in range(len(profile) - 1)
            for i in range(n)
        ]
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vs, [], faces)
        mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
        return add(name, mesh, p, m)

    def label(text, p, size, m, angle=0):
        c = bpy.data.curves.new(text, "FONT")
        c.size = size
        c.body = text
        c.align_x = c.align_y = "CENTER"
        c.extrude = 0.00016
        o = add(text, c, p, m)
        o.matrix_world = (
            o.matrix_world @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Rotation(tau / 4, 4, "X")
        )

    for o in list(room.all_objects):
        prefix = o.name.split(".")[0]
        if prefix in ("Cup", "Meal", "Bowl", "Portion", "Spout", "Drink", "Lid"):
            o.hide_render = True
            o.hide_set(True)
        elif prefix in (
            "Seat pan",
            "Head pad",
            "Seat back",
            "Return",
            "Locker shell",
            "Pouch",
            "Spoon",
            "Grip clip",
            "Canister",
            "Canister lid",
            "Tray",
            "Service tab",
        ):
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
            if prefix not in ("Canister", "Canister lid"):
                o.modifiers.new("Panel normals", "WEIGHTED_NORMAL")
    for x, y, name in (
        (-0.75, 2.77, "JO"),
        (-0.75, 2.23, "LEV"),
        (0.75, 2.23, "ILYA"),
        (0.75, 2.77, "MARA"),
    ):
        live = name == "MARA"
        p = (x + 0.22, y, 0.831)
        turn(
            "Insulated cup",
            p,
            [
                (0, 0),
                (0.04, 0),
                (0.045, 0.003),
                (0.046, 0.008),
                (0.046, 0.124),
                (0.044, 0.131),
                (0, 0.131),
            ],
            rust if live else slate,
        )
        turn(
            "Press lid",
            p,
            [
                (0, 0.13),
                (0.044, 0.13),
                (0.049, 0.133),
                (0.049, 0.143),
                (0.047, 0.145),
                (0.04, 0.145),
                (0.039, 0.142),
                (0.037, 0.142),
                (0.036, 0.145),
                (0, 0.145),
            ],
            charcoal,
        )
        turn(
            "Drinking valve",
            (p[0] + 0.018, y, p[2]),
            [(0.018, 0.145), (0.014, 0.15), (0.011, 0.18), (0.008, 0.18), (0.007, 0.16)],
            charcoal,
        )
        for h in (0.009, 0.014, 0.124, 0.129):
            turn(
                "Steel ring",
                p,
                [(0.045, h), (0.0466, h + 0.001), (0.0466, h + 0.002), (0.045, h + 0.003)],
                metal,
            )
        for i in range(10):
            h = 0.027 + i * 0.004
            turn(
                "Grip",
                p,
                [(0.045, h), (0.0463, h + 0.001), (0.0463, h + 0.002), (0.045, h + 0.004)],
                rust if live else charcoal,
            )
        for i, a in enumerate((-0.56, 0.6)):
            label(name, (p[0] + 0.0466 * sin(a), p[1] - 0.0466 * cos(a), 0.925), 0.011, bone, a)
        p = (x, y, 0.831)
        turn(
            "Dish",
            p,
            [
                (0, 0),
                (0.073, 0),
                (0.079, 0.003),
                (0.104, 0.025),
                (0.111, 0.061),
                (0.112, 0.068),
                (0.111, 0.071),
                (0.107, 0.071),
                (0.105, 0.068),
                (0.098, 0.033),
                (0.075, 0.011),
                (0, 0.011),
            ],
            porcelain,
        )
        turn("Rim", p, [(0.111, 0.062), (0.1126, 0.065), (0.1126, 0.067), (0.111, 0.068)], rim)
        if live:
            turn(
                "Porridge",
                p,
                [(0, 0.055), (0.101, 0.055), (0.103, 0.058), (0.085, 0.061), (0, 0.059)],
                sauce,
            )
            for i in range(26):
                a = tau * rng.random()
                r = 0.084 * rng.random() ** 0.5
                piece = turn(
                    "Apricot",
                    (x + r * cos(a), y + r * sin(a), 0.892 + rng.random() * 0.006),
                    [(0.01, -0.006), (0.014, 0.001), (0.009, 0.009), (0.006, 0.01), (0, 0.008)],
                    fruit[i % 3],
                    18,
                )
                piece.scale = (rng.uniform(0.65, 1.3), rng.uniform(0.5, 0.8), 1)
                for v in piece.data.vertices:
                    v.co.z += rng.uniform(-0.001, 0.001)
    # Ilya's name reads from Mara's side of the table.
    label("I L Y A", (0.75, 1.465, 1.234), 0.035, bone, tau / 2)
    for x in (-0.75, 0.75):
        for y in (1.66, 3.34):
            for j in range(4):
                z = 0.76 + j * 0.112
                turn(
                    "Lashing",
                    (x - 0.197, y + (0.213 if y > 2 else -0.213), z),
                    [(0.018, 0), (0.018, 0.012)],
                    metal,
                    18,
                )
    for j in range(4):
        for s in (-1, 1):
            label(str(10 + 4 * (s > 0) + j), (s * (1.12 + 0.32 * j), 4.467, 1.55), 0.059, dark)
    for x in (-1.61, 1.61):
        for s in (-1, 1):
            label(
                "D3  /  " + ("DRY" if x * s > 0 else "COLD"),
                (x + 0.41 * s, 3.922, 2.11),
                0.035,
                dark,
            )

    # Object-space grain follows the original worktops and table.
    m = bpy.data.materials["Bamboo laminate"]
    n, l = m.node_tree.nodes, m.node_tree.links
    bs = n["Principled BSDF"]
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3
    tex.inputs["Detail"].default_value = 4
    vec = n.new("ShaderNodeVectorMath")
    vec.operation = "MULTIPLY"
    vec.inputs[1].default_value = (1, 42, 18)
    l.new(n.new("ShaderNodeTexCoord").outputs["Object"], vec.inputs[0])
    l.new(vec.outputs[0], tex.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.16, 0.058, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.6, 0.33, 0.13, 1)
    l.new(tex.outputs["Fac"], ramp.inputs[0])
    l.new(ramp.outputs[0], bs.inputs["Base Color"])
