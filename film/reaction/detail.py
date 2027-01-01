"""Close-range look development in rest space."""

from math import sin, cos, pi, exp, tau
from random import Random
from stage import solid, paint, light, tube, Y, wire, key


def complexion(actor, yan, body):
    mat = actor.skin
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = nodes["Principled BSDF"]
    dye = bs.inputs["Base Color"].links[0].from_socket
    # Store the undeformed coordinates so freckles don't slide across a smile.
    rest = body.data.attributes.new("Face rest", "FLOAT_VECTOR", "POINT")
    mask = body.data.attributes.new("Pigment", "FLOAT", "POINT")
    for v in body.data.vertices:
        x, y, z = v.co
        rest.data[v.index].vector = v.co
        if y > -0.067:
            continue
        w = (
            exp(-(((z - 0.652) / 0.018) ** 2) - ((abs(x) - 0.034) / 0.039) ** 4)
            if yan
            else max(0, min(1, (0.632 + 0.007 * sin(x * 60) ** 2 - z) / 0.02))
        )
        if not yan and abs(x) < 0.022 and z > 0.611:
            w *= 0.2
        mask.data[v.index].value = w
    pos = nodes.new("ShaderNodeAttribute")
    pos.attribute_name = "Face rest"
    pos.location = (-1400, -300)
    region = nodes.new("ShaderNodeAttribute")
    region.attribute_name = "Pigment"
    region.location = (-960, -700)
    for i, (scale, threshold, strength) in enumerate(
        [(63, 0.28, 0.16), (525 if yan else 1250, 0.61 if yan else 0.47, 0.91 if yan else 0.46)]
    ):
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 2.7
        noise.location = (-1100, -300 * i)
        link(pos.outputs["Vector"], noise.inputs[0])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.location = (-870, -300 * i)
        lo, hi = ramp.color_ramp.elements
        lo.position, hi.position = threshold, threshold + (0.23 if i == 0 else 0.109)
        hi.color = (strength, strength, strength, 1)
        link(noise.outputs[0], ramp.inputs[0])
        factor = ramp.outputs[0]
        if i:
            mul = nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.location = (-572, -380)
            link(region.outputs["Fac"], mul.inputs[0])
            link(factor, mul.inputs[1])
            factor = mul.outputs[0]
        blend = nodes.new("ShaderNodeMixRGB")
        blend.location = (-435 + 190 * i, 300)
        blend.blend_type = "MULTIPLY"
        link(factor, blend.inputs[0])
        link(dye, blend.inputs[1])
        blend.inputs[2].default_value = (
            (0.51, 0.21, 0.122, 1) if yan or not i else (0.165, 0.22, 0.28, 1)
        )
        dye = blend.outputs[0]
    link(dye, bs.inputs["Base Color"])


def cornea(actor, yan):
    m = paint("Wet cornea", (0.36, 0.31, 0.29), 0, 0.193)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    bs = nodes["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.56
    bs.inputs["Coat Roughness"].default_value = 0.12
    uv = nodes.new("ShaderNodeTexCoord")
    uv.location = (-1310, 0)
    xy = nodes.new("ShaderNodeVectorMath")
    xy.operation = "MULTIPLY"
    xy.inputs[1].default_value = (1, 0, 1)
    xy.location = (-1120, 0)
    link(uv.outputs["Object"], xy.inputs[0])
    fn = nodes.new("ShaderNodeVectorMath")
    fn.operation = "LENGTH"
    fn.location = (-880, 0)
    link(xy.outputs[0], fn.inputs[0])
    radius = nodes.new("ShaderNodeMath")
    radius.operation = "MULTIPLY"
    radius.inputs[1].default_value = 100
    radius.location = (-660, 0)
    link(fn.outputs["Value"], radius.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-465, 0)
    pupil = (0.001, 0.002, 0.003, 1)
    iris = (0.072, 0.166, 0.127, 1) if yan else (0.162, 0.066, 0.021, 1)
    a, b = ramp.color_ramp.elements
    a.color, b.color = pupil, (0.38, 0.29, 0.26, 1)
    for t, col in [
        (0.246, pupil),
        (0.265, (0.169, 0.087, 0.023, 1)),
        (0.38, iris),
        (0.523, iris),
        (0.573, (0.012, 0.013, 0.01, 1)),
        (0.612, (0.017, 0.02, 0.02, 1)),
        (0.648, (0.46, 0.43, 0.392, 1)),
    ]:
        ramp.color_ramp.elements.new(t).color = col
    link(radius.outputs[0], ramp.inputs[0])
    direction = nodes.new("ShaderNodeVectorMath")
    direction.operation = "NORMALIZE"
    direction.location = (-845, -300)
    link(xy.outputs[0], direction.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-627, -310)
    noise.inputs["Scale"].default_value = 28
    link(direction.outputs[0], noise.inputs[0])
    mix = nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.68
    mix.location = (-177, 190)
    link(noise.outputs[0], mix.inputs[2])
    link(ramp.outputs[0], mix.inputs[1])
    link(mix.outputs[0], bs.inputs["Base Color"])
    for o in actor.col.objects:
        if o.name.startswith("Cornea"):
            for slot in o.material_slots:
                slot.material = m


def groom(actor, yan):
    rng = Random(81 + yan)
    # Thin tapered flyaways over grouped locks. Root and tip bends vary separately.
    strands = []
    for j in range(84):
        side = rng.choice((-1, 1))
        a = side * rng.uniform(0.09, 2.44)
        theta = (
            rng.uniform(0.88, 1.29)
            if abs(a) < 0.89
            else (rng.uniform(2.62, 3.05) if yan else rng.uniform(1.48, 2.3))
        )
        curl = rng.uniform(-0.24, 0.39)
        for k in range(7):
            phase = rng.random() * tau
            end = theta + rng.uniform(-0.04, 0.04)
            strand = []
            for i in range(17):
                t = i / 16
                phi = 0.11 + end * t
                az = a + side * curl * t + 0.014 * sin(phase + 6 * t) + 0.18 * (1 - t)
                vol = 0.006 * sin(3 * phi + phase) + 0.006 * sin(pi * t)
                r = sin(min(phi, 1.94 if yan else 2.31))
                x = (0.095 + vol) * sin(az) * r
                y = -0.043 - (0.12 + vol) * cos(az) * r
                z = 0.7 + (0.112 + vol) * cos(phi) - (0.024 * t**4 if yan and abs(a) > 0.89 else 0)
                strand.append((x, y, z, 0.14 + (0.96 - 0.045 * k) * (1 - t**3)))
            strands.append(strand)
    actor.line("Loose ends", strands, actor.hair, 0.00032)
    for o in actor.col.objects:
        if o.name.startswith("Loose ends"):
            # Offset the tips a few frames after head acceleration.
            o.shape_key_add(name="Roots")
            k = o.shape_key_add(name="Settle")
            for j, p in enumerate(k.data):
                p.co.x += 0.005 * (j % 17 / 16) ** 3
            offset = 0 if yan else 56
            k.slider_min = -1
            for f, w in [(1, 0), (26, 0.93), (42, -0.49), (52, 0.13), (60, 0)]:
                key(k, f + offset, value=w)
    # Eyelash fans follow each upper lid bone through the blink.
    for sign, side in [(1, "L"), (-1, "R")]:
        hairs = []
        for i in range(66):
            t = (i + rng.random()) / 66
            x = 0.015 + 0.028 * t
            z = 0.678 + 0.006 * sin(pi * t) + 0.001 * t
            y = -0.111 - (max(0, 0.0169**2 - (x - 0.029) ** 2 - (z - 0.679) ** 2)) ** 0.5
            l = rng.uniform(0.0028, 0.0061) * sin(pi * t) ** 0.44
            hairs.append(
                [
                    (x * sign, y, z, 0.85),
                    ((x + l * 0.19) * sign, y - l * 0.48, z + 0.00015, 0.59),
                    ((x + l * 0.51) * sign, y - l * 0.83, z + 0.37 * l, 0.055),
                ]
            )
        actor.line("Lashes", hairs, actor.hair, 0.000136, "orbicularis03." + side)


def background():
    basalt = paint("D1 bulkhead", (0.035, 0.053, 0.08), 0.43, 0.44, 86)
    slot = paint("Air return", (0.004, 0.006, 0.013))
    lightbar = paint("Low lamps", (1, 0.40, 0.112), glow=3.1)
    blue = paint("Call light", (0.063, 0.385, 0.59), glow=3)
    solid(None, slot, (0, -1.69, 1.16), (5, 0.29, 3))
    for j in range(-4, 5):
        x = j * 0.53
        solid(None, basalt, (x, -1.54, 1.18), (0.517, 0.11, 1.86), 0.035)
        solid(None, slot, (x, -1.46, 1.15), (0.39, 0.115, 0.526), 0.023)
        for i in range(11):
            solid(None, basalt, (x, -1.382, 0.974 + i * 0.037), (0.36, 0.043, 0.018), 0.005)
        solid(None, lightbar, (x + 0.208, -1.464, 1.39), (0.021, 0.071, 0.32), 0.009)
        for k in range(3):
            tube(None, [blue, blue, lightbar][k], (x - 0.14 + k * 0.039, -1.382, 1.392), 0.009, 0.021, Y)
    light("Blue spill", (0.52, -0.96, 1.81), (1, -1.51, 1.14), 9, (0.2, 0.57, 1), 0.68)


def fringe(actor, yan):
    for o in actor.col.objects:
        if o.name.startswith("Pulled back"):
            o.hide_render = True
    rng = Random(81 + yan)
    locks = []
    for i in range(52):
        a0 = rng.uniform(-1.09, 1.09)
        reach = rng.uniform(1.0, 1.19) + 0.21 * abs(a0)
        twist = rng.uniform(0.22, 0.39) if yan else rng.uniform(-0.31, 0.25)
        for j in range(14):
            path = []
            phase = rng.random() * tau
            for k in range(15):
                t = k / 14
                b = t * (reach + 0.024 * sin(phase))
                a = a0 + twist * t**2 + 0.023 * sin(phase + 2 * t)
                radius = 0.125 + 0.005 * sin(4 * t + phase) - 0.012 * t**4
                path.append(
                    (
                        0.106 * sin(a) * sin(b),
                        -0.042 - radius * cos(a) * sin(b),
                        0.701 + 0.113 * cos(b) + 0.002 * cos(phase),
                        1.1 - t**4,
                    )
                )
            locks.append(path)
    actor.line("Fringe", locks, actor.hair, 0.00044)
    if not yan:
        return
    lens = paint("AR coating", (0.36, 0.56, 0.67), 0.87, 0.11)
    tree = lens.node_tree
    trans = tree.nodes.new("ShaderNodeBsdfTransparent")
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.018
    tree.links.new(trans.outputs[0], mix.inputs[1])
    tree.links.new(tree.nodes["Principled BSDF"].outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes["Material Output"].inputs[0])
    for s in (-1, 1):
        actor.ellipsoid(
            "Lens", (0.032 * s, -0.146, 0.675), (0.0268, 0.003, 0.0258), lens
        ).rotation_euler.z = (0.146 * s)
