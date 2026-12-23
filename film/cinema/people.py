"""Factory crew and suited riggers on Mara's skeleton.

Rig frame: metres, facing -Y, hips at the origin. World scale is SCALE.
"""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
for folder in ("film/performance", "film/assembly", "film/draft"):
    sys.path.insert(0, str(ROOT / folder))
from acting import arm, axes, bake  # noqa: E402
from closeup import Build  # noqa: E402
from detail import graph  # noqa: E402
from mara import Mara, finish, ramp, rot  # noqa: E402

SCALE = 1.05
SOLE = 0.862  # Hips to the bottom of the boots with straight legs, rig units
SIDES = (("L", 1), ("R", -1))


class Person(Mara):
    """Adds boots and a ground position to the skinned character."""

    size = 1.0

    def __init__(self, loc=(0, 0, 0), heading=0.0, size=1.0):
        """Heading 0 faces -Y, positive turns left."""
        self.size = size
        super().__init__(Matrix.Identity(4))
        for ob in self.col.objects:
            ob.name = "Crew " + ob.name  # The base class looks parts up by their plain names.
        self.rig.rotation_mode = "XYZ"
        self.rig.scale = (SCALE * size,) * 3
        self.place(loc, heading)

    def place(self, loc, heading, lift=0.0):
        self.ground, self.heading = Vector(loc), heading
        self.rig.location = self.ground + Vector((0, 0, (SOLE - lift) * SCALE * self.size))
        self.rig.rotation_euler = (0, 0, heading)

    def part(self, build, name, m, bone, bevel=0.0):
        """Bind a Build collected in rest coordinates."""
        ob = self.mesh(name, build.verts, build.faces, m)
        ob.data.polygons.foreach_set("use_smooth", build.smooth)
        if bevel:
            mod = ob.modifiers.new("Bevel", "BEVEL")
            mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
        return self.bind(ob, bone)

    def boots(self, m):
        for side, s in SIDES:
            j = self.joints["foot." + side]
            sole = -SOLE
            self.ellipsoid("Boot", (j.x, j.y - 0.045, sole + 0.052), (0.05, 0.135, 0.058), m, "foot." + side, 14)
            b = Build()
            b.box((j.x, j.y - 0.045, sole + 0.016), (0.094, 0.262, 0.032))
            b.lathe((j.x, j.y + 0.012, sole + 0.05), (j.x * 0.985, j.y + 0.012, sole + 0.24), ((0, 0.052), (0.5, 0.056), (0.95, 0.062), (1, 0.055)), 20)
            self.part(b, "Boot shaft", m, "foot." + side, 0.01)

    def surface(self, key, part):
        """Work trousers: straight legs with folds at the knee and over the boot."""
        if key == "helper-tights":
            part = dict(part)
            pts = []
            for x, y, z in part["vertices"]:
                v = Vector((x, y, z))
                if z < 0.02:
                    k = ".L" if x > 0 else ".R"
                    hip, knee, foot = (self.joints[n + k] for n in ("upperleg01", "lowerleg01", "foot"))
                    a, b = (hip, knee) if z > knee.z else (knee, foot)
                    axis = a.lerp(b, (z - a.z) / (b.z - a.z))
                    low = ramp((0.02 - z) / 0.12)
                    grow = 1 + low * (0.10 + 0.34 * ramp((-0.12 - z) / 0.45))
                    if z < -0.66:
                        grow = 1.0  # Tucked into the boot
                    v.xy = axis.xy + (v.xy - axis.xy) * grow
                    v.y += 0.006 * low * sin(z * 95 + 9 * x)
                    v.x += 0.004 * low * sin(z * 71 + 23 * y)
                pts.append(v)
            part["vertices"] = pts
        super().surface(key, part)

    def trim(self):
        super().trim()
        self.boots(self.dark)

    def act(self, frame, spine=0.0, twist=0.0, head=(0.0, 0.0), legs=((0, 0), (0, 0)), wrists=None, poles=None, aims=None, curl=0.35):
        """Pose from a few numbers.

        legs: (thigh forward, knee) for left and right. wrists: offset from each shoulder.
        head: (turn left, tilt up). Hips drop until the lower foot stands on the floor.
        """
        p, R = self.joints, {}
        R["spine03"] = rot("Z", twist * 0.4) @ rot("X", spine * 0.5)
        R["spine01"] = rot("Z", twist) @ rot("X", spine)
        R["neck01"] = rot("Z", twist + head[0] * 0.4) @ rot("X", spine * 0.6 - head[1] * 0.4)
        R["head"] = rot("Z", twist + head[0]) @ rot("X", 0.05 - head[1])
        for side, _ in SIDES:
            R["eye." + side] = R["head"].copy()
        chest = p["spine03"] + R["spine03"] @ (p["spine01"] - p["spine03"])
        lows = []
        for (side, s), (thigh, knee) in zip(SIDES, legs):
            k = "." + side
            # The bind pose has a wide stance. Bring the feet under the hips.
            R["upperleg01" + k] = rot("X", -thigh) @ rot("Y", 0.13 * s)
            R["lowerleg01" + k] = rot("X", knee - thigh) @ rot("Y", 0.05 * s)
            toe = max(0, knee - thigh - 0.35) * 0.8
            R["foot" + k] = rot("X", toe)
            hip, joint, foot = p["upperleg01" + k], p["lowerleg01" + k], p["foot" + k]
            ankle = hip + R["upperleg01" + k] @ (joint - hip) + R["lowerleg01" + k] @ (foot - joint)
            lows.append(ankle.z - 0.112 - 0.13 * sin(toe))
        for i, (side, s) in enumerate(SIDES):
            k = "." + side
            shoulder = chest + R["spine01"] @ (p["upperarm01" + k] - p["spine01"])
            want = Vector(wrists[i]) if wrists else Vector((0.07 * s, -0.04, -0.405))
            if want.length > 0.43:
                want *= 0.43 / want.length
            pole = Vector(poles[i]) if poles else Vector((0.5 * s, 1, 0))
            R["upperarm01" + k], R["lowerarm01" + k] = arm(p, side, shoulder, shoulder + want, pole)
            rest = axes(p["finger3-1" + k] - p["wrist" + k], p["finger5-1" + k] - p["finger2-1" + k])
            aim, spread = aims[i] if aims else ((0.05 * s, -0.12, -1), (0, 1, 0))
            hand = axes(aim, spread) @ rest.transposed()
            R["wrist" + k] = hand
            across = (p["finger2-1" + k] - p["finger5-1" + k]).normalized()
            for f in range(2, 6):
                for j in (1, 2, 3):
                    R[f"finger{f}-{j}" + k] = hand @ Matrix.Rotation(-s * curl * j * 0.6, 3, across)
        self.place(self.ground, self.heading, SOLE + min(lows))
        for path in ("location", "rotation_euler"):
            self.rig.keyframe_insert(path, frame=frame)
        bake(self, frame, R)

    def walk(self, frame, t, start, speed=1.2, phase=0.0, carry=False):
        """Walk along the heading. Step length matches the speed."""
        forward = Vector((sin(self.heading), -cos(self.heading), 0))
        swing = 0.40
        period = 4 * 0.80 * SCALE * self.size * sin(swing) / speed
        a = tau * (t / period + phase)
        legs = []
        for shift in (0, pi):
            thigh = swing * sin(a + shift)
            knee = 0.10 + 0.95 * max(0, cos(a + shift)) ** 1.5
            legs.append((thigh + 0.05, knee))
        self.ground = Vector(start) + forward * speed * t
        wrists = []
        for i, (_, s) in enumerate(SIDES):
            back = sin(a + pi * i)
            wrists.append((0.13 * s, -0.29, -0.2) if carry else (0.07 * s, 0.17 * back - 0.05, -0.385))
        aims = [((-0.1 * s, -1, 0.05), (0, 0.1, 1)) for _, s in SIDES] if carry else None
        self.act(frame, 0.05, 0.09 * sin(a), (-0.09 * sin(a), -0.05), legs, wrists, aims=aims)


class Worker(Person):
    """Coverall, vest and helmet over the same body."""

    def __init__(self, *args, suit=(0.05, 0.08, 0.12), vest=(0.62, 0.15, 0.012), hat=(0.62, 0.61, 0.57), **kw):
        self.paint = suit, vest, hat
        super().__init__(*args, **kw)

    def profile(self, part):
        super().profile(part)
        for ob in list(self.col.objects):
            if ob.name.startswith(("Comb", "Bun", "Coil")):
                bpy.data.objects.remove(ob)
        shell = finish("Helmet", self.paint[2], 0.33)
        c, r = Vector((0, -0.030, 0.712)), Vector((0.093, 0.118, 0.105))
        n, rows, verts = 40, 12, []
        for i in range(rows + 1):
            lat = pi / 2 * i / rows
            for j in range(n):
                a = tau * j / n
                verts.append(c + Vector((r.x * cos(lat) * cos(a), r.y * cos(lat) * sin(a), r.z * sin(lat))))
        for grow, dz in ((1.0, 0), (1.12, -0.004), (1.13, -0.010), (1.0, -0.008)):
            for j in range(n):
                a = tau * j / n
                peak = 1 + 0.16 * max(0, -sin(a)) ** 3 * (grow > 1)
                verts.append(c + Vector((r.x * grow * cos(a), r.y * grow * peak * sin(a), dz)))
        faces = []
        for i in range(rows):
            faces += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        base = (rows + 1) * n
        for i in range(3):
            faces += [(base + i * n + j, base + i * n + (j + 1) % n, base + (i + 1) * n + (j + 1) % n, base + (i + 1) * n + j) for j in range(n)]
        self.bind(self.mesh("Hard hat", verts, faces, shell), "head")
        ridge = Build()
        ridge.cable([c + Vector((0, r.y * 0.9 * cos(b), r.z * 1.03 * sin(b))) for b in (pi * (0.12 + 0.76 * i / 10) for i in range(11))], 0.008)
        self.part(ridge, "Ridge", shell, "head")

    def trim(self):
        suit, vest, _ = self.paint
        jacket = self.col.objects["helper-tights"]
        cloth = finish("Coverall", suit, 0.8, 450)
        jacket.data.materials[0] = jacket.data.materials[1] = cloth
        self.boots(self.dark)
        bright = finish("Vest", vest, 0.7, 380)
        jacket.data.materials.append(bright)
        # Bands follow rest coordinates, so they stay straight on any mesh and pose.
        uv = jacket.data.uv_layers.new(name="Rest").data
        for loop, spot in zip(jacket.data.loops, uv):
            x, y, z = jacket.data.vertices[loop.vertex_index].co
            spot.uv = (x, z)
        for f in jacket.data.polygons:
            x, y, z = f.center
            if abs(x) < 0.19 and 0.10 < z < 0.54 and f.material_index != 2:
                f.material_index = len(jacket.data.materials) - 1
        t, math, _ = graph(bright)
        rest = t.nodes.new("ShaderNodeUVMap")
        rest.uv_map = "Rest"
        xy = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(rest.outputs[0], xy.inputs[0])
        side, up = math("ABSOLUTE", xy.outputs[0]), xy.outputs[1]

        def near(value, centre, half):
            return math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", value, centre)), half)

        tape = math("MAXIMUM", near(up, 0.185, 0.016), near(up, 0.285, 0.016))
        tape = math("MAXIMUM", tape, math("MULTIPLY", near(side, 0.085, 0.014), math("GREATER_THAN", up, 0.285)))
        sleeve = math("GREATER_THAN", side, 0.158)
        p = t.nodes["Principled BSDF"]
        colour = tuple(vest)
        for mask, rgb in ((tape, (0.60, 0.62, 0.58)), (sleeve, suit)):
            mix = t.nodes.new("ShaderNodeMixRGB")
            t.links.new(mask, mix.inputs[0])
            if isinstance(colour, tuple):
                mix.inputs[1].default_value = (*colour, 1)
            else:
                t.links.new(colour, mix.inputs[1])
            mix.inputs[2].default_value = (*rgb, 1)
            colour = mix.outputs[0]
        t.links.new(colour, p.inputs["Base Color"])


class Rigger(Person):
    """Pressure suit built from turned segments, one per bone."""

    accent = (0.42, 0.075, 0.012)

    def surface(self, key, part):
        pass

    def profile(self, part):
        pass

    def trim(self):
        cloth = finish("Suit fabric", (0.50, 0.49, 0.46), 0.82)
        t = cloth.node_tree
        p, at = t.nodes["Principled BSDF"], t.nodes.new("ShaderNodeTexCoord")
        folds = t.nodes.new("ShaderNodeTexNoise")
        folds.inputs["Scale"].default_value, folds.inputs["Detail"].default_value = 17, 9
        folds.inputs["Distortion"].default_value = 0.7
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.8, 0.02
        t.links.new(at.outputs["Object"], folds.inputs["Vector"])
        t.links.new(folds.outputs["Fac"], bump.inputs["Height"])
        t.links.new(bump.outputs[0], p.inputs["Normal"])
        stain = t.nodes.new("ShaderNodeMapRange")
        stain.inputs["From Min"].default_value, stain.inputs["From Max"].default_value = 0.35, 0.65
        stain.inputs["To Min"].default_value, stain.inputs["To Max"].default_value = 0.55, 1.0
        dirt = t.nodes.new("ShaderNodeVectorMath")
        dirt.operation, dirt.inputs[0].default_value = "SCALE", (0.50, 0.49, 0.46)
        t.links.new(folds.outputs["Fac"], stain.inputs["Value"])
        t.links.new(stain.outputs[0], dirt.inputs["Scale"])
        t.links.new(dirt.outputs[0], p.inputs["Base Color"])
        shell = finish("Suit shell", (0.46, 0.455, 0.43), 0.42)
        dark = finish("Suit bearings", (0.05, 0.053, 0.056), 0.4)
        alloy = finish("Suit alloy", (0.4, 0.4, 0.41), 0.3)
        alloy.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
        mark = finish("Suit stripe", self.accent, 0.6)
        visor = finish("Gold visor", (0.75, 0.42, 0.13), 0.06)
        visor.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
        lamp = finish("Helmet lamp", (1, 0.9, 0.75), 0.4)
        bs = lamp.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value, bs.inputs["Emission Strength"].default_value = (1, 0.88, 0.7, 1), 25
        J = self.joints

        def sleeve(bone, a, b, r0, r1, rolls=5, stripe=None):
            """Soft segment that bulges between restraint rings."""
            a, b = Vector(a), Vector(b)
            soft = Build()
            steps = rolls * 8
            shape = []
            for i in range(steps + 1):
                f = i / steps
                r = r0 + (r1 - r0) * f
                shape.append((f, r * (0.93 + 0.09 * abs(sin(pi * rolls * f)) ** 0.6)))
            soft.lathe(a, b, shape, 32)
            soft.smooth = [True] * len(soft.smooth)
            self.part(soft, "Sleeve", cloth, bone)
            joint = Build()
            joint.lathe(a - (b - a) * 0.03, a + (b - a) * 0.05, ((0, r0 * 0.9), (0.2, r0 * 1.05), (0.8, r0 * 1.05), (1, r0 * 0.9)), 32)
            self.part(joint, "Bearing", dark, bone)
            self.ellipsoid("Joint", a, (r0 * 0.98,) * 3, cloth, bone, 14)
            if stripe:
                ring = Build()
                r = r0 + (r1 - r0) * stripe
                ring.lathe(a.lerp(b, stripe - 0.05), a.lerp(b, stripe + 0.05), ((0, r * 0.98), (0.1, r * 1.05), (0.9, r * 1.05), (1, r * 0.98)), 32)
                self.part(ring, "Stripe", mark, bone)

        for side, s in SIDES:
            k = "." + side
            sleeve("upperarm01" + k, J["upperarm01" + k], J["lowerarm01" + k], 0.083, 0.068, 4, 0.5)
            sleeve("lowerarm01" + k, J["lowerarm01" + k], J["wrist" + k], 0.068, 0.054, 4)
            sleeve("upperleg01" + k, J["upperleg01" + k], J["lowerleg01" + k], 0.112, 0.085, 5, 0.6)
            sleeve("lowerleg01" + k, J["lowerleg01" + k], J["foot" + k], 0.086, 0.074, 5)
            # Gloves: palm, wrist ring and padded fingers on their own bones.
            wrist, mid = J["wrist" + k], J["finger3-1" + k]
            ring = Build()
            d = (mid - wrist).normalized()
            ring.lathe(wrist - d * 0.02, wrist + d * 0.015, ((0, 0.056), (0.2, 0.062), (0.8, 0.062), (1, 0.052)), 28)
            self.part(ring, "Wrist ring", alloy, "wrist" + k)
            palm = Build()
            palm.lathe(wrist, mid + d * 0.008, ((0, 0.040), (0.4, 0.05), (0.85, 0.047), (1, 0.030)), 20)
            self.part(palm, "Palm", cloth, "wrist" + k)
            for f in range(1, 6):
                chain = [J[f"finger{f}-{j}" + k] for j in (1, 2, 3)] + [J[f"tip{f}" + k]]
                for j in range(3):
                    finger = Build()
                    finger.lathe(chain[j], chain[j + 1], ((-0.2, 0.008), (0, 0.0155), (0.8, 0.0145), (1.15, 0.008)), 12)
                    self.part(finger, "Glove", dark if j == 2 else cloth, f"finger{f}-{j + 1}" + k)
            foot = J["foot" + k]
            self.ellipsoid("Boot", (foot.x, foot.y - 0.05, foot.z - 0.045), (0.066, 0.155, 0.072), cloth, "foot" + k, 16)
            sole = Build()
            sole.box((foot.x, foot.y - 0.05, foot.z - 0.1), (0.12, 0.3, 0.035))
            sole.lathe(foot + Vector((0, 0.01, 0.05)), foot + Vector((0, 0.01, -0.02)), ((0, 0.078), (0.5, 0.082), (1, 0.078)), 24)
            self.part(sole, "Sole", dark, "foot" + k, 0.012)

        # Hips and waist turn with the lower spine, the hard torso with the chest.
        self.ellipsoid("Hips", (0, -0.005, 0.03), (0.178, 0.142, 0.13), cloth, "root", 20)
        waist = Build()
        waist.lathe((0, 0, 0.09), (0, 0, 0.25), ((0, 0.15), (0.2, 0.165), (0.4, 0.15), (0.6, 0.165), (0.8, 0.152), (1, 0.16)), 40)
        waist.smooth = [True] * len(waist.smooth)
        self.part(waist, "Waist", cloth, "spine03")
        belt = Build()
        belt.lathe((0, 0, 0.225), (0, 0, 0.262), ((0, 0.166), (0.2, 0.176), (0.8, 0.176), (1, 0.166)), 48)
        self.part(belt, "Waist ring", alloy, "spine03")
        self.ellipsoid("Hard torso", (0, -0.005, 0.375), (0.196, 0.155, 0.17), shell, "spine01", 28)
        front = Build()
        front.box((0, -0.168, 0.33), (0.21, 0.09, 0.12))
        self.part(front, "Chest pack", shell, "spine01", 0.012)
        knobs = Build()
        for i in range(4):
            knobs.rod((-0.07 + 0.045 * i, -0.21, 0.35), (-0.07 + 0.045 * i, -0.226, 0.35), 0.012, 12)
        knobs.box((0.0, -0.214, 0.3), (0.13, 0.01, 0.025))
        self.part(knobs, "Controls", dark, "spine01")
        # Life support pack with a lid, side rails and a thruster unit under it.
        pack = Build()
        pack.box((0, 0.225, 0.37), (0.36, 0.19, 0.50))
        pack.box((0, 0.33, 0.42), (0.28, 0.03, 0.34))
        pack.box((0, 0.21, 0.07), (0.32, 0.15, 0.10))
        self.part(pack, "Life support", shell, "spine01", 0.022)
        fit = Build()
        for s in (-1, 1):
            fit.rod((0.195 * s, 0.25, 0.16), (0.195 * s, 0.25, 0.58), 0.012)
            fit.box((0.1 * s, 0.35, 0.3), (0.05, 0.012, 0.05))
            for z in (0.18, 0.56):
                fit.rod((0.17 * s, 0.25, z), (0.2 * s, 0.25, z), 0.012)
        self.part(fit, "Pack rails", alloy, "spine01")
        stripe = Build()
        stripe.box((0, 0.347, 0.545), (0.28, 0.006, 0.03))
        self.part(stripe, "Pack stripe", mark, "spine01")
        hose = Build()
        for s in (-1, 1):
            hose.cable(((0.13 * s, 0.17, 0.23), (0.23 * s, 0.05, 0.24), (0.17 * s, -0.13, 0.27), (0.07 * s, -0.19, 0.30)), 0.013)
        self.part(hose, "Hoses", dark, "spine01")
        # Helmet stays fixed to the torso, as on current suits.
        collar = Build()
        collar.lathe((0, -0.035, 0.515), (0, -0.045, 0.56), ((0, 0.13), (0.2, 0.142), (0.8, 0.142), (1, 0.128)), 48)
        self.part(collar, "Neck ring", alloy, "spine01")
        c = Vector((0, -0.05, 0.665))
        self.ellipsoid("Helmet", c + Vector((0, 0.016, 0.004)), (0.148, 0.152, 0.158), shell, "spine01", 32)
        self.ellipsoid("Visor", c + Vector((0, -0.030, -0.004)), (0.131, 0.138, 0.122), visor, "spine01", 36)
        rim = Build()
        rim.cable([c + Vector((0.142 * cos(a), -0.047 - 0.02 * sin(a) ** 2, 0.004 + 0.132 * sin(a))) for a in (tau * i / 24 for i in range(25))], 0.009)
        self.part(rim, "Visor rim", dark, "spine01")
        lights, glass = Build(), Build()
        for s in (-1, 1):
            q = c + Vector((0.143 * s, -0.02, 0.085))
            lights.box(q, (0.04, 0.085, 0.05))
            glass.rod(q + Vector((0, -0.043, 0)), q + Vector((0, -0.047, 0)), 0.015, 16)
        self.part(lights, "Helmet lights", dark, "spine01", 0.008)
        self.part(glass, "Lenses", lamp, "spine01")

    def float(self, frame, location, turn, **pose):
        """Weightless pose. Turn is a rotation matrix from the rig frame to the world."""
        self.act(frame, **pose)
        self.rig.location = location
        q = turn.to_euler("XYZ", self.last) if hasattr(self, "last") else turn.to_euler()
        self.last = q
        self.rig.rotation_euler = q
        for path in ("location", "rotation_euler"):
            self.rig.keyframe_insert(path, frame=frame)
