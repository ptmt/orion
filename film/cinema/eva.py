"""Close-up outer garments built on the posed rigger in rig-local metres."""

from math import cos, exp, pi, sin, sqrt, tau

import bpy
from mathutils import Vector, noise
import numpy as np

from closeup import Build
from mara import finish


def textile(name, color, roughness=0.82):
    m = finish(name, color, roughness)
    t = m.node_tree
    p = t.nodes["Principled BSDF"]
    p.inputs["Sheen Weight"].default_value = 0.17
    p.inputs["Sheen Roughness"].default_value = 0.66
    xyz = t.nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def grain(scale, detail):
        n = t.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        t.links.new(xyz, n.inputs["Vector"])
        return n.outputs["Fac"]

    tone = t.nodes.new("ShaderNodeValToRGB")
    for e, value, level in zip(tone.color_ramp.elements, (0.25, 0.72), (0.65, 1.12)):
        e.position = value
        e.color = (*(c * level for c in color), 1)
    t.links.new(grain(28, 6), tone.inputs[0])
    t.links.new(tone.outputs[0], p.inputs["Base Color"])
    base = None
    for scale, depth, strength in ((66, 0.003, 0.58), (650, 0.00055, 0.56)):
        b = t.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = depth
        t.links.new(grain(scale, 3), b.inputs["Height"])
        if base:
            t.links.new(base, b.inputs["Normal"])
        base = b.outputs["Normal"]
    # Yarn runs in two directions on the unfolded cover. Bands are close
    # to the pixel pitch in this shot, so keep the relief shallow.
    uv = t.nodes.new("ShaderNodeTexCoord").outputs["UV"]
    yarn = t.nodes.new("ShaderNodeMath")
    yarn.operation = "MULTIPLY"
    for i, axis in enumerate(("X", "Y")):
        warp = t.nodes.new("ShaderNodeTexWave")
        warp.bands_direction = axis
        warp.inputs["Scale"].default_value = 240
        warp.inputs["Distortion"].default_value = 0.6
        t.links.new(uv, warp.inputs["Vector"])
        t.links.new(warp.outputs["Fac"], yarn.inputs[i])
    weave = t.nodes.new("ShaderNodeBump")
    weave.inputs["Distance"].default_value = 0.00035
    weave.inputs["Strength"].default_value = 0.48
    t.links.new(yarn.outputs[0], weave.inputs["Height"])
    t.links.new(base, weave.inputs["Normal"])
    t.links.new(weave.outputs["Normal"], p.inputs["Normal"])
    return m


def panel(body, name, rows, material, loop=True, bone=None):
    """Rows run along a limb. Each row runs around its circumference."""
    n = len(rows[0])
    faces = []
    for j in range(len(rows) - 1):
        for i in range(n if loop else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    ob = body.mesh(name, [point for row in rows for point in row], faces, material)
    # Arc lengths in metres keep the weave consistent on different panels.
    coords = np.asarray(rows, dtype=np.float32)
    if loop:
        coords = np.concatenate((coords, coords[:, :1]), axis=1)
    uv = np.zeros((*coords.shape[:2], 2), dtype=np.float32)
    for dim in range(2):
        steps = np.linalg.norm(np.diff(coords, axis=dim), axis=2)
        lengths = np.cumsum(steps.mean(axis=1 - dim))
        if dim == 0:
            uv[1:, :, 1] = lengths[:, None]
        else:
            uv[:, 1:, 0] = lengths
    corners = np.stack((uv[:-1, :-1], uv[:-1, 1:], uv[1:, 1:], uv[1:, :-1]), axis=2)
    ob.data.uv_layers.new(name="Metres").uv.foreach_set("vector", corners.ravel())
    if bone:
        body.bind(ob, bone)
    else:
        ob.parent = body.rig
    return ob


def seam(body, paths, radius, material, bone=None):
    data = bpy.data.curves.new("Binding", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth, data.bevel_resolution = radius, 2
    data.materials.append(material)
    for path in paths:
        s = data.splines.new("POLY")
        s.points.add(len(path) - 1)
        s.points.foreach_set("co", [v for point in path for v in (*point, 1)])
    ob = body.add("Binding", data)
    if bone:
        body.bind(ob, bone)
    else:
        ob.parent = body.rig


def bell(t):
    return exp(-t * t)


def sleeve(body, side, fabric, binding, orange, f):
    bones = body.rig.pose.bones
    a, b, c = (bones[key + "." + side].head.copy() for key in ("upperarm01", "lowerarm01", "wrist"))
    u, v = (b - a).normalized(), (c - b).normalized()
    hinge = u.cross(v).normalized()

    # Arc through the elbow with a separate inside and outside bending radius.
    def axis(t):
        if t < 0.30:
            return a.lerp(b, 2 * t), u
        if t > 0.70:
            return b.lerp(c, 2 * t - 1), v
        h = (t - 0.30) / 0.40
        l, r = a.lerp(b, 0.6).lerp(b, h), b.lerp(b.lerp(c, 0.4), h)
        return l.lerp(r, h), (r - l).normalized()

    # Each fold has a narrow valley and a raised lip. Shorter folds die out
    # across the arm. Most excess cloth sits in the crook of the elbow.
    folds = [
        (0.01, 0.022, 0.008),
        (0.084, 0.034, 0.011),
        (0.17, 0.015, 0.008),
        (0.302, 0.032, 0.008),
        (0.35, 0.046, 0.012),
        (0.426, 0.021, 0.013),
        (0.48, 0.046, 0.015),
        (0.545, 0.025, 0.012),
        (0.596, 0.041, 0.010),
        (0.688, 0.055, 0.011),
        (0.773, 0.024, 0.009),
        (0.844, 0.028, 0.008),
    ]

    def ring(t):
        origin, axis_z = axis(t)
        inside = hinge.cross(axis_z)
        radius = 0.101 - 0.031 * max(0, t) + 0.006 * bell((t - 0.12) / 0.12) - 0.01 * bell((t - 0.92) / 0.04)
        if t < 0:
            radius *= sqrt(max(0.001, 1 - (t / 0.219) ** 2))
        points = []
        for j in range(144):
            angle = tau * j / 144
            radial = inside * cos(angle) + hinge * sin(angle)
            p = origin + radial * radius
            dr = 0.005 * noise.noise(p * 19) + 0.002 * noise.noise(p * 53)
            dr += 0.003 * sin(9 * angle + 7 * t + sin(25 * t)) + 0.0015 * sin(19 * angle - 10 * t)
            for i, (center, skew, depth) in enumerate(folds):
                if abs(t - center) > 0.135:
                    continue
                phase = angle + i * 2.39
                x = t - center - skew * sin(phase) - 0.009 * sin(3 * angle + 1.6 * i) - 0.003 * sin(7 * angle + i)
                weight = 0.57 + 0.42 * cos(phase - 1.36)
                weight *= 1 + 0.3 * cos(angle) * bell((center - 0.5) / 0.18)
                width = 0.013 + 0.003 * (1 + sin(2 * phase))
                dr += depth * weight * (0.45 * bell((x + 0.022) / 0.021) - bell(x / width))
            dr += 0.0017 * sin(97 * t + 5 * sin(angle * 4) + 3 * cos(31 * t + angle * 3)) * sin(4 * angle + 12 * t)
            # The sewn recognition stripe constrains the puff of the insulation.
            dr -= 0.005 * bell((t - 0.223) / 0.063)
            if side == "L":
                dr *= 1 - 0.33 * bell((t - 0.48) / 0.18)
            points.append(p + radial * dr)
        return points

    rows = [ring(i / 240) for i in range(-52, 222)]
    ob = panel(body, "Thermal sleeve " + side, rows, fabric)
    ob.data.materials.append(orange)
    for j in range(52 + 46, 52 + 62):
        for face in ob.data.polygons[j * 144 : (j + 1) * 144]:
            face.material_index = 1
    seam(body, [rows[52 + i] + [rows[52 + i][0]] for i in (44, 46, 62, 64)], 0.00125, binding)
    # Short stitches sewn either side of the stripe.
    thread = []
    for i in (42, 66):
        for j in range(0, 144, 2):
            a, b = (rows[52 + i][n] for n in (j, j + 1))
            thread.append([a, a.lerp(b, 0.78)])
    seam(body, thread, 0.0007, fabric)
    for index in (0, 36, 72, 108):
        seam(body, [[row[index + offset] for row in rows[7:]] for offset in (-1, 1)], 0.00125, binding)
    if side == "R":
        insignia(body, rows, fabric, orange, f["frame"])
    # A machined disconnect at the end of the gathered sleeve.
    for start, stop, r, m in (
        (0.79, 0.94, 0.069, "frame"),
        (0.80, 0.82, 0.070, "alloy"),
        (0.855, 0.89, 0.070, "mark"),
        (0.925, 0.96, 0.068, "alloy"),
    ):
        cuff = Build()
        cuff.lathe(b.lerp(c, start), b.lerp(c, stop), ((0, r - 0.002), (0.15, r), (0.85, r), (1, r - 0.002)), 64)
        ob = body.mesh("Disconnect", cuff.verts, cuff.faces, f[m])
        ob.data.polygons.foreach_set("use_smooth", cuff.smooth)
        ob.parent = body.rig


def dress(body, k):
    fabric = textile("Silica outer cloth", (0.62, 0.61, 0.583))
    binding = textile("Bound seam", (0.39, 0.38, 0.34))
    orange = textile("Crew tape", (0.46, 0.055, 0.013))
    leather = textile("Suede", (0.235, 0.208, 0.172))
    grip = textile("Silicone grips", (0.075, 0.071, 0.065), 0.56)
    for ob in list(body.col.objects):
        if ob.parent_bone.startswith(("upperarm", "lowerarm", "wrist", "finger")):
            ob.hide_render = ob.hide_viewport = True
        if ob.name in ("Crew Helmet", "Crew Visor", "Crew Visor rim"):
            ob.hide_render = ob.hide_viewport = True
    helmet(body, fabric, binding, k.finish)
    cover_pack(body, fabric, binding)
    for side in ("R", "L"):
        sleeve(body, side, fabric, binding, orange, k.finish)
        glove(body, side, fabric, binding, grip, leather)


def glove(body, side, fabric, binding, grip, leather):
    """Follow the posed knuckles, filling the webs between fingers with the palm."""

    def joint(name):
        return body.rig.pose.bones[name + "." + side].head.copy()

    wrist = joint("wrist")
    knuckles = [joint(f"finger{i}-1") for i in range(1, 6)]
    up = (knuckles[2] - wrist).normalized()
    normal = up.cross(knuckles[4] - knuckles[1]).normalized()
    across = normal.cross(up)
    # Pad the little-finger side while leaving the thumb free to rotate.
    centre = sum(knuckles[1:], Vector()) * 0.25

    def point(z, w, h, a):
        x, y = cos(a), sin(a)
        return wrist.lerp(centre, z) + across * (w * x * (1 + 0.33 * y * y)) + normal * (h * y * (1 + 0.33 * x * x))

    shape = [
        (0.22, 0.044, 0.034),
        (0.42, 0.049, 0.032),
        (0.66, 0.055, 0.030),
        (0.84, 0.054, 0.026),
        (0.97, 0.047, 0.021),
        (1.07, 0.033, 0.014),
        (1.11, 0.001, 0.001),
    ]
    rows = [None] * 28
    for lower, upper in zip(shape, shape[1:]):
        for step in range(7):
            z, w, h = [a + (b - a) * step / 7 for a, b in zip(lower, upper)]
            row = []
            for j in range(72):
                a = tau * j / 72
                wrinkle = 0.00048 * sin(49 * z + 3 * sin(a * 3)) + 0.0004 * sin(87 * z + 4 * cos(4 * a))
                row.append(point(z, w + wrinkle, h + wrinkle, a))
            rows.append(row)
    # Loft a single gusset from the forearm disconnect to the palm.
    forearm = joint("lowerarm01")
    start = forearm.lerp(wrist, 0.875)
    for i in range(28):
        t = i / 28
        z = (wrist - forearm).normalized().lerp(up, t).normalized()
        x = normal.cross(z).normalized()
        y = z.cross(x)
        centreline = start.lerp(wrist, t).lerp(wrist.lerp(centre * 0.22 + 0.78 * wrist, t), t)
        row = []
        for j in range(72):
            a = tau * j / 72
            ripple = sin(pi * t) * (0.003 * sin(4 * pi * t + sin(2 * a)) + 0.0015 * sin(7 * pi * t + 2 * sin(4 * a)))
            px, py = cos(a), sin(a)
            w = (0.057 - 0.013 * t + ripple) * (1 + 0.33 * t * py * py)
            h = (0.057 - 0.023 * t + ripple) * (1 + 0.33 * t * px * px)
            row.append(centreline + w * x * px + h * y * py)
        rows[i] = row
    panel(body, "Glove shell", rows, fabric)
    seam(body, [[row[j] for row in rows] for j in (0, 36)], 0.0014, binding)
    seam(body, [rows[q] + [rows[q][0]] for q in (23, 25)], 0.0013, binding)
    # Separate suede pads on the back of the hand. Stitch around the perimeter.
    for i, j in ((31, 40), (43, 53)):
        patch = []
        for r in range(i, j + 1):
            edge = min(r - i, j - r)
            cut = max(0, 2 - edge)
            patch.append([rows[r][q] + 0.0016 * normal for q in range(6 + cut, 31 - cut)])
        # Use the same point count at the rounded corners.
        for r, row in enumerate(patch):
            while len(row) < 25:
                row.insert(1, row[0].lerp(row[1], 0.5))
                row.insert(-1, row[-1].lerp(row[-2], 0.5))
        panel(body, "Glove pad", patch, leather, False)
        seam(
            body,
            [patch[0] + [r[-1] for r in patch[1:-1]] + patch[-1][::-1] + [r[0] for r in patch[-2::-1]]],
            0.00085,
            binding,
        )
    for i in range(1, 6):
        base, mid, end, tip = [joint(f"finger{i}-{j}") for j in range(1, 4)] + [joint(f"tip{i}")]
        # Begin the thumb under the gauntlet and taper the other four fingers.
        root = wrist.lerp(base, 0.38 if i == 1 else 0.74)
        tip += (tip - end).normalized() * 0.006
        if i == 5:
            mid += across * 0.006
            end += across * 0.010
            tip += across * 0.014
        path = (root, base, mid, end, tip)
        rows = []
        for j in range(4):
            start, stop = path[j : j + 2]
            prev = path[max(0, j - 1)]
            following = path[min(4, j + 2)]
            for q in range(13):
                t = q / 13
                p = start.lerp(stop, t)
                axis = (stop - prev).normalized().lerp((following - start).normalized(), t).normalized()
                x = normal.cross(axis).normalized()
                y = axis.cross(x)
                s = j + t
                r = (0.015 - 0.00079 * s) * (0.89 if i == 5 else 1)
                if i == 1:
                    r += 0.011 * bell((s - 0.8) / 0.88) + 0.0018
                if s < 1.1 and i != 1:
                    r += 0.003 * (1.1 - s)
                r -= 0.0013 * (bell((s - 1.92) / 0.10) + bell((s - 2.95) / 0.10))
                if s > 3.44:
                    r *= sqrt(1 - ((s - 3.44) / 0.56) ** 2)
                rows.append([p + r * (cos(a) * x + sin(a) * y) for a in (k * tau / 24 for k in range(24))])
        rows.append([tip] * 24)
        finger = panel(body, "Glove digit", rows, fabric)
        finger.data.materials.append(grip)
        finger.data.materials.append(leather)
        for face in finger.data.polygons:
            row, col = divmod(face.index, 24)
            if row >= 38 or (row >= 23 and col >= 12):
                face.material_index = 1
            elif row in (22, 23, 26, 27, 34, 35):
                face.material_index = 2
        seam(body, [[row[j] for row in rows[10:-2]] for j in (0, 12)], 0.00085, binding)


def helmet(body, fabric, binding, f):
    """Continuous gold visor, recessed tracks and a sewn cover behind the brow."""
    glass = finish("Solar filter", (0.62, 0.323, 0.085), 0.082)
    t = glass.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Metallic"].default_value = 1
    bs.inputs["Coat Weight"].default_value = 0.4
    bs.inputs["Coat Roughness"].default_value = 0.06
    worn = t.nodes.new("ShaderNodeTexNoise")
    worn.inputs["Scale"].default_value = 47
    worn.inputs["Detail"].default_value = 6
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], worn.inputs["Vector"])
    gloss = t.nodes.new("ShaderNodeMapRange")
    gloss.inputs["To Min"].default_value = 0.024
    gloss.inputs["To Max"].default_value = 0.084
    t.links.new(worn.outputs["Fac"], gloss.inputs["Value"])
    t.links.new(gloss.outputs[0], bs.inputs["Roughness"])

    def ring(frac=1, offset=0, lift=0, hood=None):
        points = []
        for j in range(192):
            a = tau * j / 192
            # A wider field of view at the temples. The brow projects over the glass.
            limit = 1.155 - 0.318 * sin(a) ** 2 + 0.045 * sin(a)
            theta = frac * limit + offset
            if hood is not None:
                theta += hood * (pi - theta)
            n = Vector((cos(a) * sin(theta), -cos(theta), -sin(a) * sin(theta)))
            p = Vector((0.149 * n.x, -0.05 + 0.174 * n.y, 0.667 + 0.159 * n.z))
            height = lift
            if hood is not None:
                height += 0.0026 * noise.noise(p * 34) + 0.0014 * noise.noise(p * 91)
                height += 0.0027 * sin(17 * a + 2 * sin(hood * 14)) * bell((hood - 0.12) / 0.13)
            points.append(p + n * height)
        return points

    bone = "spine01"
    panel(body, "Gold shield", [ring(i / 96) for i in range(97)], glass, bone=bone)
    # Folded metal and composite rims, each with a bevel catching the work lights.
    for name, m, profile in (
        ("Gasket", "rubber", [(-0.012, -0.004), (-0.012, 0.003), (0, 0.005), (0.084, 0.005)]),
        ("Retainer", "alloy", [(0.012, 0.004), (0.016, 0.008), (0.032, 0.008), (0.035, 0.004)]),
        ("Sunshade", "frame", [(0.052, 0.004), (0.035, 0.012), (0.042, 0.016), (0.06, 0.016), (0.168, 0.009)]),
        (
            "Bezel",
            "shell",
            [(0.078, 0.012), (0.07, 0.017), (0.083, 0.019), (0.14, 0.015), (0.172, 0.01), (0.18, 0.001)],
        ),
    ):
        panel(body, name, [ring(offset=a, lift=h) for a, h in profile], f[m], bone=bone)
    cover = [ring(offset=0.163, lift=0.008, hood=i / 128) for i in range(129)]
    panel(body, "Helmet cover", cover, fabric, bone=bone)
    stitches = [row + [row[0]] for row in cover[3:7:2]]
    for j in (20, 76, 108, 132, 156, 180):
        stitches.extend([[row[j + d] for row in cover[4:112]] for d in (-1, 0)])
    seam(body, stitches, 0.0012, binding, bone)
    rivets = Build()
    for j, p in enumerate(ring(offset=0.115, lift=0.014)):
        if j % 8 == 0:
            n = (p - Vector((0, -0.05, 0.667))).normalized()
            rivets.rod(p, p + 0.0034 * n, 0.0019, 10)
    body.part(rivets, "Bezel fasteners", f["frame"], bone)


def insignia(body, rows, white, orange, dark):
    """Embroidered orbit on a round patch following the shoulder fabric."""
    toward = body.rig.matrix_world.to_3x3().inverted() @ Vector((-1, 0, 0.12))
    index = max(range(144), key=lambda j: rows[62][j].dot(toward)) + 11

    def point(u, v, h):
        i = 62 + 20 * v
        j = 144 + index + 9.3 * u
        a, b = int(i), int(j)

        def sample(row):
            return rows[row][b % 144].lerp(rows[row][(b + 1) % 144], j - b)

        return sample(a).lerp(sample(a + 1), i - a) + toward.normalized() * h

    disk = [
        [point(r * cos(a), r * sin(a), 0.002) for a in (j * tau / 72 for j in range(72))]
        for r in (i / 20 for i in range(21))
    ]
    panel(body, "Flight patch", disk, dark)
    seam(body, [disk[-1] + [disk[-1][0]]], 0.0016, white)
    seam(body, [disk[18] + [disk[18][0]]], 0.001, orange)
    a = [i * tau / 72 for i in range(73)]
    seam(body, [[point(0.47 * cos(t), 0.47 * sin(t), 0.003) for t in a]], 0.00155, white)
    seam(body, [[point(0.74 * cos(t), 0.45 * cos(t) + 0.15 * sin(t), 0.005) for t in a]], 0.0021, orange)
    seam(
        body,
        [
            [point(0.39 + t * 0.095, -0.43, 0.004) for t in (-1, 1)],
            [point(0.39, -0.43 + t * 0.13, 0.004) for t in (-1, 1)],
        ],
        0.0017,
        white,
    )


def cover_pack(body, fabric, binding):
    """Soft insulated lid wrapped over the upper edge of the life support pack."""
    rows = []
    for j in range(65):
        t = j / 64
        row = []
        for i in range(192):
            a = tau * i / 192
            x, y = cos(a), sin(a)
            scale = (abs(x) ** 12 + abs(y) ** 12) ** (-1 / 12)
            inset = 0.16 * t**8
            p = Vector(
                (
                    x * scale * (0.196 - inset),
                    0.227 + y * scale * (0.107 - inset * 0.6),
                    0.578 + 0.067 * (1 - (1 - t) ** 3),
                )
            )
            n = Vector((x**9, y**9, 3 * t**5)).normalized()
            p += n * (0.002 * noise.noise(p * 49) + 0.0013 * noise.noise(p * 102) + 0.0017 * sin(41 * a + 3 * t))
            row.append(p)
        rows.append(row)
    rows.append([Vector((0, 0.227, 0.645))] * 192)
    panel(body, "PLSS insulation", rows, fabric, bone="spine01")
    seam(body, [rows[j] + [rows[j][0]] for j in (1, 3, 33)], 0.0015, binding, "spine01")
    seam(body, [[r[i] for r in rows] for i in (15, 81, 111, 177)], 0.0017, binding, "spine01")
    for ob in body.col.objects:
        if ob.name.startswith("Crew Hard torso"):
            ob.data.materials[0] = fabric
