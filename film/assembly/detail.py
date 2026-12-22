"""Surface detail for close shots: plumbing, clamps, equipment boxes and worn finishes."""

import random
from math import cos, pi, sin, tau

import bpy
from mathutils import Matrix, Vector

from yard import TANK, bearing, seat


def graph(m):
    t = m.node_tree

    def math(op, a, b=0.0):
        n = t.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                t.links.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(scale, detail, stretch=None, distortion=0):
        n = t.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        n.inputs["Distortion"].default_value = distortion
        where = t.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        if stretch:
            s = t.nodes.new("ShaderNodeVectorMath")
            s.operation, s.inputs[1].default_value = "MULTIPLY", stretch
            t.links.new(where, s.inputs[0])
            where = s.outputs[0]
        t.links.new(where, n.inputs["Vector"])
        return n.outputs["Fac"]

    return t, math, noise


def hull(m):
    """Mute an engineering colour and break it into panels with grime."""
    if not m.use_nodes:
        m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    if not p or p.inputs["Emission Strength"].default_value > 0.5:
        return
    t, math, noise = graph(m)
    if p.inputs["Base Color"].is_linked:
        # Keep the engineering pattern, but dark, muted and unevenly dirty.
        old = t.nodes.new("ShaderNodeHueSaturation")
        old.inputs["Saturation"].default_value = 0.4
        t.links.new(p.inputs["Base Color"].links[0].from_socket, old.inputs["Color"])
        t.links.new(math("ADD", 0.12, math("MULTIPLY", noise(1.6, 9, (0.35, 1, 1)), 0.5)), old.inputs["Value"])
        t.links.new(old.outputs[0], p.inputs["Base Color"])
        return
    rgb = Vector(p.inputs["Base Color"].default_value[:3])
    grey = sum(rgb) / 3
    rgb = (rgb * 0.38 + Vector((grey,) * 3) * 0.62) * 0.62
    cells = []
    for feature in ("F1", "DISTANCE_TO_EDGE"):
        v = t.nodes.new("ShaderNodeTexVoronoi")
        v.feature = feature
        v.inputs["Scale"].default_value, v.inputs["Randomness"].default_value = 1.25, 0.62
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], v.inputs["Vector"])
        cells.append(v)
    tone = t.nodes.new("ShaderNodeSeparateColor")
    t.links.new(cells[0].outputs["Color"], tone.inputs[0])
    level = math("ADD", math("MULTIPLY", tone.outputs[0], 0.7), 0.5)
    level = math("MULTIPLY", level, math("ADD", 0.55, math("MULTIPLY", noise(1.6, 9, (0.35, 1, 1)), 0.9)))
    mix = t.nodes.new("ShaderNodeVectorMath")
    mix.operation, mix.inputs[0].default_value = "SCALE", rgb
    t.links.new(level, mix.inputs["Scale"])
    t.links.new(mix.outputs[0], p.inputs["Base Color"])
    groove = math("LESS_THAN", cells[1].outputs["Distance"], 0.018)
    height = math("SUBTRACT", math("MULTIPLY", tone.outputs[1], 0.02), math("MULTIPLY", groove, 0.02))
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 1
    t.links.new(math("ADD", height, math("MULTIPLY", noise(9, 5), 0.006)), bump.inputs["Height"])
    t.links.new(bump.outputs[0], p.inputs["Normal"])
    t.links.new(math("ADD", 0.28, math("MULTIPLY", noise(3, 7), 0.45)), p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = max(0.45, p.inputs["Metallic"].default_value)


def blanket(m):
    """Taut, creased insulation. The stitching is relief only, with no drawn lines."""
    t, math, noise = graph(m)
    p = t.nodes["Principled BSDF"]
    uv = t.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "Quilt"
    xy = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(uv.outputs[0], xy.inputs[0])
    u, v = xy.outputs[0], xy.outputs[1]
    # Rectangular blankets about 1.1 by 0.8 m, laced along their edges.
    row = math("PINGPONG", math("ADD", v, 20 * TANK), pi * TANK / 12)
    col = math("PINGPONG", math("ADD", u, 0.08), 0.555)
    edge = math("MINIMUM", row, col)
    puff = math("POWER", math("MINIMUM", math("DIVIDE", edge, 0.3), 1), 0.45)
    crease = math("ABSOLUTE", math("SUBTRACT", noise(1.9, 9, (1, 1.7, 1.7), 0.35), 0.5))
    fine = math("ABSOLUTE", math("SUBTRACT", noise(7, 7, None, 0.2), 0.5))
    height = math("ADD", math("MULTIPLY", puff, 0.05), math("ADD", math("MULTIPLY", crease, -0.065), math("MULTIPLY", fine, -0.018)))
    bump = t.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1, 1
    t.links.new(height, bump.inputs["Height"])
    t.links.new(bump.outputs[0], p.inputs["Normal"])
    # Each blanket has its own shade. Grime collects in the lacing and along the tank.
    cell = t.nodes.new("ShaderNodeTexWhiteNoise")
    cell.noise_dimensions = "2D"
    at = t.nodes.new("ShaderNodeCombineXYZ")
    t.links.new(math("FLOOR", math("DIVIDE", math("ADD", u, 0.08), 1.11)), at.inputs[0])
    t.links.new(math("FLOOR", math("DIVIDE", math("ADD", v, 20 * TANK), pi * TANK / 6)), at.inputs[1])
    t.links.new(at.outputs[0], cell.inputs["Vector"])
    level = math("ADD", 0.72, math("MULTIPLY", cell.outputs["Value"], 0.28))
    level = math("MULTIPLY", level, math("ADD", 0.55, math("MULTIPLY", noise(0.8, 9, (0.3, 1.6, 1.6)), 0.8)))
    level = math("MULTIPLY", level, math("ADD", 0.45, math("MULTIPLY", math("MINIMUM", math("DIVIDE", edge, 0.05), 1), 0.55)))
    paint = t.nodes.new("ShaderNodeVectorMath")
    paint.operation, paint.inputs[0].default_value = "SCALE", (0.52, 0.495, 0.45)
    t.links.new(level, paint.inputs["Scale"])
    t.links.new(paint.outputs[0], p.inputs["Base Color"])
    t.links.new(math("ADD", 0.3, math("MULTIPLY", noise(2, 6), 0.4)), p.inputs["Roughness"])


def plumbing(k, skip=()):
    """Conduits, clamps, valves and rungs on every aft and fore tank."""
    rng = random.Random(12)
    pale = k.mat((0.3, 0.29, 0.27))
    rust = k.mat((0.3, 0.085, 0.02))
    for m in (pale, rust):
        hull(m)

    def kit(x0, name):
        pipes, small, boxes = [], [], []

        def at(x, a, h):
            r = TANK + h
            return Vector((x, r * cos(a), r * sin(a)))

        # Local bearing 0 points away from the ship.
        for a, r, h in ((-0.62, 0.05, 0.13), (-0.70, 0.032, 0.1), (-0.76, 0.032, 0.1), (0.95, 0.075, 0.16), (1.06, 0.03, 0.1), (-1.5, 0.05, 0.12)):
            pipes.append((at(x0 + 1.4, a, h), at(x0 + 18.4, a, h), r))
            for i in range(28):
                x = x0 + 1.6 + i * 0.61
                small.append((at(x, a - 0.06, 0.02), at(x, a + 0.06, h + r + 0.015), 0.014))
                small.append((at(x, a + 0.06, 0.02), at(x, a - 0.06, h + r + 0.015), 0.014))
        # Grab rail.
        for i in range(12):
            x = x0 + 2.2 + i * 1.35
            small += [(at(x, 0.42, 0), at(x, 0.42, 0.13), 0.014), (at(x + 0.75, 0.42, 0), at(x + 0.75, 0.42, 0.13), 0.014), (at(x, 0.42, 0.13), at(x + 0.75, 0.42, 0.13), 0.018)]
        # Hoops, end flange and a feed line over the dome.
        for x in (x0 + 1.58, x0 + 9.9, x0 + 18.22):
            hoop = [at(x, tau * i / 48, 0.025) for i in range(49)]
            pipes += [(p, q, 0.035) for p, q in zip(hoop, hoop[1:])]
        for end, s in ((x0 + 1.57, -1), (x0 + 18.23, 1)):
            for a0 in (0.1, 2.3, 4.2):
                arc = [Vector((end + s * (TANK + 0.05) * sin(b), (TANK + 0.05) * cos(b) * cos(a0), (TANK + 0.05) * cos(b) * sin(a0))) for b in (j * pi / 22 for j in range(11))]
                pipes += [(p, q, 0.028) for p, q in zip(arc, arc[1:])]
            tip = end + s * TANK
            pipes += [((tip - s * 0.12, 0, 0), (tip + s * 0.1, 0, 0), 0.42), ((tip, 0, 0), (tip + s * 0.24, 0, 0), 0.2)]
            for j in range(16):
                b = tau * j / 16
                small.append(((tip + s * 0.09, 0.35 * cos(b), 0.35 * sin(b)), (tip + s * 0.14, 0.35 * cos(b), 0.35 * sin(b)), 0.025))
        for _ in range(26):
            a = rng.choice((-0.66, 1.0, -1.5)) + rng.uniform(-0.1, 0.1)
            boxes.append((rng.uniform(x0 + 2, x0 + 17.6), a, rng.uniform(0.12, 0.5), rng.uniform(0.1, 0.26), rng.uniform(0.08, 0.2)))
        verts, faces = [], []
        for x, a, lx, lz, h in boxes:
            m = Matrix.Rotation(a, 3, "X")
            i = len(verts)
            for sx in (-1, 1):
                for y in (0, h + 0.1):
                    for sz in (-1, 1):
                        verts.append(Vector((x + sx * lx / 2, 0, 0)) + m @ Vector((0, TANK - 0.03 + y, sz * lz / 2)))
            faces += [tuple(i + j for j in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        return [
            k.bars("Conduits " + name, pipes, k.steel, sides=12),
            k.bars("Clamps " + name, small, k.steel, sides=6),
            k.mesh("Valve boxes " + name, verts, faces, pale),
        ]

    for x0, row in ((41.1, "A"), (61.3, "B")):
        source = kit(x0, row)
        for n in range(1, 13):
            carrier = next((o for o in k.parts["04"].objects if o.name.startswith("Working") and o.name.endswith(f"{n:02d}{row}")), None)
            for o in source:
                copy = k.add(bpy.data.objects.new(o.name, o.data))
                copy.parent = carrier.parent if carrier else None
                copy.matrix_basis = Matrix.Translation(seat(n)) @ Matrix.Rotation(bearing(n), 4, "X")
        for o in source:
            bpy.data.objects.remove(o)


def equipment(k):
    """Boxes and pipe runs dropped onto whatever hull shows between the tanks."""
    rng = random.Random(31)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    verts, faces, pipes = [], [], []
    for _ in range(1500):
        x, a = rng.uniform(58, 110), rng.uniform(0.55 * pi, 1.45 * pi)
        away = Vector((0, cos(a), sin(a)))
        ok, hit, normal, *_ = k.s.ray_cast(deps, Vector((x, 0, 0)) + away * 4.75, -away)
        if not ok or normal.dot(away) < 0.5 or (hit - Vector((x, 0, 0))).length < 1:
            continue
        side = away.cross(Vector((1, 0, 0)))
        if rng.random() < 0.3:
            length = rng.uniform(0.8, 4)
            p = hit + away * rng.uniform(0.05, 0.14)
            pipes.append((p, p + Vector((length, 0, 0)), rng.uniform(0.02, 0.07)))
            continue
        lx, lz, h = rng.uniform(0.1, 0.9) ** 1.3, rng.uniform(0.1, 0.55), rng.uniform(0.04, 0.24)
        i = len(verts)
        for sx in (-1, 1):
            for y in (-0.1, h):
                for sz in (-1, 1):
                    verts.append(hit + Vector((sx * lx / 2, 0, 0)) + away * y + side * sz * lz / 2)
        faces += [tuple(i + j for j in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    grey = k.mat((0.24, 0.24, 0.235))
    hull(grey)
    k.mesh("Equipment", verts, faces, grey)
    k.bars("Loose runs", pipes, k.steel, sides=8)


def weather(k):
    seen = set()
    for c in k.parts.values():
        for o in c.objects:
            seen |= {m for m in o.data.materials if m} if o.type == "MESH" else set()
    for m in seen:
        if m.name.startswith("Cell "):
            blanket(m)
        elif m != k.dark:
            hull(m)
    for m in (k.white, k.orange):
        hull(m)
    # Smaller, thinner marking than the wide shots need.
    for o in bpy.data.objects:
        if o.name.startswith("Stencil"):
            centre = sum((v.co for v in o.data.vertices), Vector()) / max(1, len(o.data.vertices))
            for v in o.data.vertices:
                v.co = centre + (v.co - centre) * 0.42
    plumbing(k)
    equipment(k)
