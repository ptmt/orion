"""3A. The shield stands finished in the assembly hall. Mara waves at Ilya's camera.

The hall runs along X. The camera looks toward +X at the flight face of the shield.
"""

import random
from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Matrix, Vector

from closeup import Build, paint
from common import Shot, ease
from detail import graph
from people import Person, Worker
from yard import Yard

RADIUS = 9.75
CENTRE = 11.35  # Shield axis above the floor
FACE = 6.0


class Hall(Shot):
    """Borrows the mesh helpers of the orbital yard, without its Earth and ship."""

    metal, group, mesh, bars, block, truss, spot = (
        getattr(Yard, n) for n in ("metal", "group", "mesh", "bars", "block", "truss", "spot")
    )
    bake = Yard.bake

    def __init__(self):
        super().__init__(ambient=0.012)
        self.cam.data.clip_start, self.cam.data.clip_end = 0.05, 500
        self.steel = paint(self, (0.20, 0.21, 0.22), 0.7, 0.42)
        self.dark = paint(self, (0.045, 0.05, 0.055), 0.3, 0.5)
        self.yellow = paint(self, (0.58, 0.30, 0.02), 0.0, 0.45, 0.7)
        self.orange = paint(self, (0.52, 0.12, 0.015), 0.0, 0.45, 0.7)
        self.pale = paint(self, (0.36, 0.36, 0.34), 0.1, 0.5)
        self.copper = paint(self, (0.55, 0.24, 0.11), 1.0, 0.3, 0.4)
        self.wood = paint(self, (0.26, 0.16, 0.085), 0.0, 0.7, 0.8)
        self.lamp = self.mat((1, 0.83, 0.6), glow=22)
        self.beacon = self.mat((1, 0.25, 0.03), glow=18)
        self.screen_glow = self.mat((0.35, 0.75, 1), glow=3)

    def area(self, loc, target, size, power, rgb, spread=180):
        data = bpy.data.lights.new("Window", "AREA")
        data.shape, data.size, data.size_y = "RECTANGLE", size[0], size[1]
        data.energy, data.color, data.spread = power, rgb, radians(spread)
        ob = self.add(bpy.data.objects.new("Window", data))
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ob.visible_camera = ob.visible_glossy = False
        return ob

    # Set

    def floor(self):
        m = self.mat((0.12, 0.12, 0.115))
        t, math, noise = graph(m)
        p = t.nodes["Principled BSDF"]
        at = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"], at.inputs[0])
        x, y = at.outputs[0], at.outputs[1]
        joint = math("MINIMUM", math("PINGPONG", x, 3), math("PINGPONG", y, 3))
        seam = math("LESS_THAN", joint, 0.012)
        wear = noise(0.35, 11, None, 0.6)
        fine = noise(3.1, 9)
        level = math("ADD", 0.055, math("MULTIPLY", wear, 0.12))
        level = math("ADD", level, math("MULTIPLY", fine, 0.04))
        level = math("MULTIPLY", level, math("SUBTRACT", 1, math("MULTIPLY", seam, 0.7)))
        # Yellow aisle lines, rubbed away in patches.
        aisle = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", math("ABSOLUTE", y), 11.2)), 0.07)
        cross = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", x, FACE - 3.6)), 0.07)
        inside = math("LESS_THAN", math("ABSOLUTE", y), 11.2)
        line = math("MAXIMUM", aisle, math("MULTIPLY", cross, inside))
        line = math("MULTIPLY", line, math("LESS_THAN", fine, 0.56))
        mix = t.nodes.new("ShaderNodeMixRGB")
        mix.inputs[2].default_value = (0.42, 0.24, 0.02, 1)
        grey = t.nodes.new("ShaderNodeCombineColor")
        for i, f in enumerate((1.0, 0.98, 0.93)):
            t.links.new(math("MULTIPLY", level, f), grey.inputs[i])
        t.links.new(line, mix.inputs[0])
        t.links.new(grey.outputs[0], mix.inputs[1])
        t.links.new(mix.outputs[0], p.inputs["Base Color"])
        # Polished concrete with duller traffic lanes.
        t.links.new(math("ADD", 0.10, math("MULTIPLY", wear, 0.46)), p.inputs["Roughness"])
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 0.004, 0.5
        t.links.new(math("SUBTRACT", fine, seam), bump.inputs["Height"])
        t.links.new(bump.outputs[0], p.inputs["Normal"])
        self.mesh("Floor", [(-70, -26, 0), (70, -26, 0), (70, 26, 0), (-70, 26, 0)], [(0, 1, 2, 3)], m)

    def hall(self):
        """Columns, crane rails, roof trusses and glazed side walls."""
        frame, rail, glass = Build(), Build(), Build()
        bars = []
        for x in range(-63, 64, 9):
            for s in (-1, 1):
                for dy in (-0.42, 0.42):
                    frame.box((x, s * 24 + dy, 14), (0.55, 0.08, 28))
                frame.box((x, s * 24, 14), (0.06, 0.84, 28))
                frame.box((x, s * 23.4, 20.3), (0.5, 1.5, 0.5))
            bars += self.truss((x, -24, 27), (x, 24, 27), 1.9, 2.4)
        for s in (-1, 1):
            rail.box((0, s * 22.9, 20.9), (140, 0.35, 0.8))
            for z in (4.5, 9, 25.6):
                frame.box((0, s * 24.6, z), (140, 0.2, 0.3))
            for x in range(-68, 69, 3):
                glass.box((x, s * 24.8, 17.2), (0.12, 0.12, 15.6))
            for z in (9.4, 12.5, 15.6, 18.7, 21.8, 25):
                glass.box((0, s * 24.8, z), (140, 0.12, 0.12))
        frame.make(self, "Columns", self.steel)
        rail.make(self, "Crane rails", self.yellow)
        glass.make(self, "Mullions", self.dark)
        self.bars("Roof trusses", bars, self.steel, sides=6)
        wall = Build()
        for s in (-1, 1):
            wall.box((0, s * 25, 4.7), (140, 0.2, 9.4))
        wall.box((0, 0, 28.7), (140, 52, 0.3))
        wall.box((52, 0, 14), (0.3, 52, 28))
        wall.make(self, "Cladding", paint(self, (0.14, 0.145, 0.15), 0.2, 0.6))
        # Ribs keep the lower wall from reading as one flat sheet.
        ribs = Build()
        for x in range(-139, 140, 2):
            for s in (-1, 1):
                ribs.box((x / 2, s * 24.86, 4.7), (0.12, 0.1, 9.2))
        for y in range(-50, 51, 2):
            ribs.box((51.8, y / 2, 14), (0.1, 0.12, 28))
        ribs.make(self, "Wall ribs", self.dark)
        # Sky panels behind the glazing. Low sun comes through the south side.
        for s, rgb, power in ((-1, (1, 0.74, 0.48), 1.6), (1, (0.40, 0.62, 1), 0.55)):
            m = self.mat(rgb, glow=power)
            self.mesh("Sky", [(-70, s * 25.3, 9.2), (70, s * 25.3, 9.2), (70, s * 25.3, 25.4), (-70, s * 25.3, 25.4)], [(0, 1, 2, 3)], m).visible_shadow = False
        tubes = [((x, y, 25.3), (x + 2.6, y, 25.3), 0.09) for x in range(-60, 50, 9) for y in (-15, -5, 5, 15)]
        self.bars("Roof lamps", tubes, self.lamp, sides=10)

    def shield(self):
        """24 sectors in four rings on a dark carrier, with a ring clamp and a saddle."""
        tile = self.mat((0.12, 0.115, 0.11))
        t, math, noise = graph(tile)
        p = t.nodes["Principled BSDF"]
        geo = t.nodes.new("ShaderNodeNewGeometry")
        shade = math("ADD", 0.72, math("MULTIPLY", geo.outputs["Random Per Island"], 0.5))
        shade = math("MULTIPLY", shade, math("ADD", 0.7, math("MULTIPLY", noise(0.8, 10, None, 0.5), 0.6)))
        mix = t.nodes.new("ShaderNodeVectorMath")
        mix.operation, mix.inputs[0].default_value = "SCALE", (0.27, 0.225, 0.18)
        t.links.new(shade, mix.inputs["Scale"])
        t.links.new(mix.outputs[0], p.inputs["Base Color"])
        p.inputs["Metallic"].default_value = 0.85
        # Turned finish: grooves follow the circles, so highlights form a bow tie.
        at = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], at.inputs[0])
        r = math("POWER", math("ADD", math("POWER", at.outputs[1], 2), math("POWER", at.outputs[2], 2)), 0.5)
        ring = t.nodes.new("ShaderNodeTexNoise")
        ring.noise_dimensions = "1D"
        ring.inputs["Scale"].default_value, ring.inputs["Detail"].default_value = 34, 6
        t.links.new(r, ring.inputs["W"])
        t.links.new(math("ADD", 0.24, math("MULTIPLY", ring.outputs["Fac"], 0.2)), p.inputs["Roughness"])
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value, bump.inputs["Strength"].default_value = 0.0022, 1
        t.links.new(math("ADD", ring.outputs["Fac"], math("MULTIPLY", noise(6, 6), 0.4)), bump.inputs["Height"])
        t.links.new(bump.outputs[0], p.inputs["Normal"])

        verts, faces = [], []
        edges = [0.9, 3.3, 5.7, 7.9, RADIUS - 0.08]
        for i, (r0, r1) in enumerate(zip(edges, edges[1:])):
            count = (8, 16, 24, 32)[i]
            for j in range(count):
                a0, a1 = tau * j / count, tau * (j + 1) / count
                n = 96 // count
                base, gap = len(verts), 0.014
                outline = []
                for k in range(n + 1):
                    outline.append((r1 - gap, a0 + gap / r1 + (a1 - a0 - 2 * gap / r1) * k / n))
                for k in range(n, -1, -1):
                    outline.append((r0 + gap, a0 + gap / r0 + (a1 - a0 - 2 * gap / r0) * k / n))
                m = len(outline)
                for x, inset in ((0.0, 0.0), (-0.085, 0.0), (-0.1, 0.018)):
                    for rr, aa in outline:
                        mid = (r0 + r1) / 2
                        rr = rr + (inset if rr < mid else -inset)
                        verts.append((x, rr * cos(aa), rr * sin(aa)))
                for layer in range(2):
                    for k in range(m):
                        q = base + layer * m
                        faces.append((q + k, q + (k + 1) % m, q + m + (k + 1) % m, q + m + k))
                top = base + 2 * m
                for k in range(n):
                    faces.append((top + k, top + k + 1, top + m - 2 - k, top + m - 1 - k))
        root = self.group("Shield", (FACE, 0, CENTRE))
        self.mesh("Shield sectors", verts, faces, tile, root)
        carrier, bolts, clamp = Build(), Build(), Build()
        carrier.lathe((0.0, 0, 0), (0.26, 0, 0), ((0, RADIUS - 0.12), (0, RADIUS), (1, RADIUS), (1, RADIUS - 0.5)), 128)
        carrier.lathe((-0.16, 0, 0), (0.1, 0, 0), ((0, 0.62), (0.2, 0.74), (0.45, 0.8), (1, 0.84)), 64)
        for i, (r0, r1) in enumerate(zip(edges, edges[1:])):
            count = (8, 16, 24, 32)[i]
            for j in range(count):
                for rr in (r0 + 0.17, r1 - 0.17):
                    for off in (0.16, -0.16):
                        a = tau * j / count + off / rr
                        q = Vector((-0.1, rr * cos(a), rr * sin(a)))
                        bolts.rod(q, q + Vector((-0.012, 0, 0)), 0.032, 10)
        for j in range(12):
            a = tau * (j + 0.5) / 12
            turn = Matrix.Rotation(a, 3, "X")
            clamp.box(Vector((0.05, (RADIUS + 0.12) * cos(a), (RADIUS + 0.12) * sin(a))), (0.6, 0.3, 0.7), turn)
        carrier.make(self, "Carrier", self.dark, root)
        bolts.make(self, "Sector bolts", self.steel, root)
        clamp.make(self, "Rim clamps", self.yellow, root, 0.03)
        # Saddle on the floor.
        saddle = Build()
        for x in (FACE - 0.45, FACE + 0.75):
            for i in range(-6, 7):
                a = -pi / 2 + i * 0.085
                y, z = (RADIUS + 0.28) * cos(a), CENTRE + (RADIUS + 0.28) * sin(a)
                saddle.box((x, y, z), (0.22, 0.88, 0.3), Matrix.Rotation(a + pi / 2, 3, "X"))
                saddle.box((x, y, z / 2), (0.18, 0.16, max(0.1, z)))
            saddle.box((x, 0, 0.14), (0.5, 12.5, 0.28))
        for y in (-5.4, -2.7, 0, 2.7, 5.4):
            saddle.box((FACE + 0.15, y, 0.3), (1.6, 0.25, 0.25))
        saddle.make(self, "Saddle", self.yellow, bevel=0.015)

    def access(self):
        """Work platforms on both sides of the shield, with stairs and rails."""
        steel, deck, rail = [], Build(), []
        for s in (-1, 1):
            y0, y1 = s * 9.4, s * 13.6
            for x in (3.4, 5.4, 8.4):
                for y in (y0 + s * 1.2, y1):
                    steel.append(((x, y, 0), (x, y, 17.4), 0.06))
            for level in (4.2, 8.4, 12.6, 16.8):
                inner = s * (max(0.0, RADIUS**2 - (level + 1 - CENTRE) ** 2) ** 0.5 + 0.55)
                deck.box((4.4, (inner + y1) / 2, level), (2.4, abs(y1 - inner), 0.07))
                for h in (0.55, 1.1):
                    rail.append(((3.25, inner, level + h), (3.25, y1, level + h), 0.022))
                n = max(2, int(abs(y1 - inner) / 1.3))
                for i in range(n + 1):
                    y = inner + (y1 - inner) * i / n
                    rail.append(((3.25, y, level), (3.25, y, level + 1.1), 0.02))
                steel += [((3.4, y1, level - 4.2), (5.4, y1, level), 0.035), ((8.4, y1, level - 4.2), (5.4, y1, level), 0.035)]
                steel += [((3.4, y0 + s * 1.2, level - 4.2), (3.4, y1, level), 0.03)]
                for x in (3.4, 5.4, 8.4):
                    steel.append(((x, inner, level - 0.08), (x, y1, level - 0.08), 0.05))
                self.bars("Platform lamp", [((3.6, y1 - s * 1.6, level - 0.16), (4.8, y1 - s * 1.6, level - 0.16), 0.03)], self.lamp)
                # Stair flight behind the rail.
                for i in range(18):
                    f = i / 17
                    deck.box((5.7 + 2.4 * f, y1 - s * 0.45, level - 4.2 + 4.2 * f), (0.24, 0.75, 0.03))
        self.bars("Tower", steel, self.steel, sides=8)
        self.bars("Tower rails", rail, self.yellow, sides=8)
        deck.make(self, "Decks", self.dark)

    def crane(self):
        """Bridge crane above the shield, slings still attached."""
        yellow, dark = Build(), Build()
        for dx in (-1.1, 1.1):
            yellow.box((FACE + 0.1 + dx, 0, 22.4), (0.7, 45.5, 1.5))
        for s in (-1, 1):
            yellow.box((FACE + 0.1, s * 22.9, 21.7), (5, 0.7, 0.7))
        dark.box((FACE + 0.1, 0, 23.5), (2.9, 2.6, 1.1))
        for y in (-0.6, 0.6):
            dark.rod((FACE - 1, y, 24.1), (FACE + 1.2, y, 24.1), 0.4, 28)
        yellow.box((FACE + 0.1, 0, 21.55 + 0.25), (0.7, 1.0, 0.5))
        yellow.make(self, "Bridge", self.yellow, bevel=0.03)
        dark.make(self, "Trolley", self.dark, bevel=0.02)
        slings = [((FACE + 0.1, 0, 21.6), (FACE + 0.1, y, CENTRE + (RADIUS**2 - y * y) ** 0.5 + 0.1), 0.028) for y in (-3.2, 3.2)]
        self.bars("Slings", slings, self.steel, sides=8)

    def clutter(self):
        """Things the camera passes, and the storage ring waiting in the next bay."""
        rng = random.Random(6)
        box, metal, dark, bright, wood = (Build() for _ in range(5))
        spots = [(-27, -11.6), (-23, 13), (-16, -13.4), (-12.5, 14), (-7, -14), (-3, 13), (-34, 12.7), (-37, -13), (0, -15.5), (-19, 16.5)]
        for x, y in spots:
            kind = rng.randrange(3)
            turn = Matrix.Rotation(rng.uniform(-0.25, 0.25), 3, "Z")
            at = Vector((x, y, 0))
            if kind == 0:  # Crate on a pallet
                for dy in (-0.5, 0, 0.5):
                    wood.box(at + turn @ Vector((0, dy, 0.07)), (1.6, 0.12, 0.14), turn)
                wood.box(at + Vector((0, 0, 0.16)), (1.7, 1.3, 0.04), turn)
                box.box(at + Vector((0, 0, 0.74)), (1.5, 1.1, 1.1), turn)
                for dx in (-0.55, 0.55):
                    metal.box(at + turn @ Vector((dx, 0, 0.74)), (0.05, 1.12, 1.12), turn)
                box.box(at + turn @ Vector((0.1, 0.05, 1.5)), (0.9, 0.7, 0.42), turn)
            elif kind == 1:  # Cable drum
                w = turn @ Vector((0.42, 0, 0))
                c = at + Vector((0, 0, 0.9))
                wood.lathe(c - w, c + w, ((0, 0.88), (0.08, 0.88), (0.08, 0.45), (0.92, 0.45), (0.92, 0.88), (1, 0.88)), 36)
                for i in range(8):
                    q = -0.33 + 0.094 * i
                    dark.lathe(c + turn @ Vector((q - 0.042, 0, 0)), c + turn @ Vector((q + 0.042, 0, 0)), ((0, 0.68), (0.3, 0.72), (0.7, 0.72), (1, 0.68)), 36)
            else:  # Tool cabinet and gas bottles
                bright.box(at + Vector((0, 0, 0.55)), (1.1, 0.6, 0.9), turn)
                for i in range(4):
                    metal.box(at + turn @ Vector((-0.02, -0.31, 0.25 + 0.2 * i)), (0.8, 0.03, 0.03), turn)
                    for s in (-1, 1):
                        metal.box(at + turn @ Vector((-0.02, 0.31 * s, 0.25 + 0.2 * i)), (0.8, 0.03, 0.03), turn)
                for i in range(3):
                    p = at + turn @ Vector((1.0 + 0.27 * i, 0.1, 0))
                    metal.lathe(p, p + Vector((0, 0, 1.6)), ((0, 0.12), (0.86, 0.12), (0.93, 0.07), (0.94, 0.04), (1, 0.04)), 18)
        # Cones along the aisle.
        for x, y in ((-20, 10.4), (-14, 10.6), (-8, -10.5), (-25, -10.4), (1.2, -8.0), (1.2, 7.8)):
            p = Vector((x, y, 0))
            bright.lathe(p + Vector((0, 0, 0.03)), p + Vector((0, 0, 0.7)), ((0, 0.17), (1, 0.03)), 20)
            dark.box(p + Vector((0, 0, 0.015)), (0.42, 0.42, 0.03))
        # Loose cable runs across the floor.
        for y0 in (-6.4, 6.9):
            dark.cable([(2.0, y0, 0.03), (-1, y0 * 1.12, 0.03), (-4, y0 * 1.06, 0.03), (-9, y0 * 1.5, 0.03), (-13, y0 * 1.9, 0.03)], 0.03)
        # Welding screens and a surface scanner on a tripod.
        for s, x in ((-1, -0.5), (1, -2.0)):
            c = Vector((x, 6.2 * s, 0))
            for a in (0, tau / 3, 2 * tau / 3):
                metal.rod(c + Vector((0.45 * cos(a), 0.45 * sin(a), 0)), c + Vector((0, 0, 1.15)), 0.018, 10)
            box.box(c + Vector((0, 0, 1.35)), (0.34, 0.26, 0.34))
            dark.rod(c + Vector((0.17, 0, 1.38)), c + Vector((0.27, 0, 1.38)), 0.075, 20)
        for part, name, m, bevel in ((box, "Crates", self.pale, 0.012), (metal, "Fittings", self.steel, 0), (dark, "Rubber", self.dark, 0), (bright, "Cabinets", self.orange, 0.01), (wood, "Pallets", self.wood, 0)):
            part.make(self, name, m, bevel=bevel)
        # Storage ring winding in its cradle.
        coil, stand = Build(), Build()
        c = Vector((-13, 19.2, 2.9))
        for i in range(17):
            x = -2.9 + 0.36 * i
            ring = [c + Vector((x, 2.2 * cos(a), 2.2 * sin(a))) for a in (tau * j / 40 for j in range(41))]
            for a, b in zip(ring, ring[1:]):
                coil.rod(a, b, 0.14, 8)
        for x in (-2.6, 0, 2.6):
            stand.box(c + Vector((x, 0, -2.6)), (0.35, 3.8, 0.6))
            for s in (-1, 1):
                stand.box(c + Vector((x, 1.75 * s, -1.9)), (0.35, 0.35, 1.8))
        coil.smooth = [True] * len(coil.smooth)
        coil.make(self, "Storage winding", self.copper)
        stand.make(self, "Winding cradle", self.yellow, bevel=0.02)

    def light(self):
        # Low sun through the south glazing. The mullions cut it into shafts.
        self.sun((-0.50, -0.75, 0.40), 24, 0.006).data.color = (1, 0.70, 0.42)
        self.area((-26, 23.5, 16), (0, 0, 6), (34, 11), 1000, (0.42, 0.66, 1))
        self.area((-14, 0, 24.5), (-10, 0, 0), (22, 12), 420, (1, 0.9, 0.76))
        # Behind the shield, so the rim and the people on the towers separate.
        for s in (-1, 1):
            self.area((22, 9 * s, 9), (5, 11 * s, 8), (6, 12), 3000, (1, 0.62, 0.32) if s < 0 else (0.45, 0.7, 1))

    def haze(self, density=0.0062):
        m = bpy.data.materials.new("Haze")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        v = t.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = density, 0.35
        v.inputs["Color"].default_value = (0.95, 0.95, 1, 1)
        t.links.new(v.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs["Volume"])
        # Larger than the hall. Faces that coincide with the floor confuse the volume tracer.
        self.block(m, (0, 0, 14), (180, 70, 44), None, 0).name = "Haze"


def shield():
    seconds = 9
    k = Hall()
    k.floor()
    k.hall()
    k.shield()
    k.access()
    k.crane()
    k.clutter()
    k.light()
    k.haze()

    mara = Person((-6.2, 0.1, 0), -pi / 2)
    navy, grey, sand = (0.045, 0.07, 0.11), (0.12, 0.13, 0.135), (0.24, 0.19, 0.12)
    white, yellow, blue = (0.6, 0.6, 0.56), (0.62, 0.36, 0.03), (0.05, 0.16, 0.38)
    # start, heading, speed, phase, carrying, size, suit, hat
    walkers = [
        ((-22, 7.2, 0), pi / 2, 1.25, 0.1, True, 1.05, navy, white),
        ((-1.0, -9.2, 0), -pi / 2, 1.15, 0.5, False, 1.02, sand, yellow),
        ((-13, -7.6, 0), pi / 2 + 0.12, 1.3, 0.8, False, 1.06, grey, white),
        ((-14.1, -8.3, 0), pi / 2 + 0.12, 1.3, 0.3, False, 0.98, navy, blue),
    ]
    standing = [
        # Pair at the scanner, one at the shield, a pair watching the rim.
        ((-1.2, -6.9, 0), 2.3, "point", 1.05, navy, white),
        ((-0.4, -5.2, 0), 0.6, "hold", 0.99, grey, yellow),
        ((-2.6, 7.4, 0), 1.9, "look", 1.04, sand, white),
        ((-1.5, 8.2, 0), 1.2, "hold", 1.0, navy, blue),
        ((1.3, 3.1, 0), pi / 2, "reach", 1.03, navy, white),
        ((3.7, -11.6, 4.24), -1.2, "look", 1.03, grey, white),
        ((3.8, 11.9, 4.24), -1.9, "hold", 1.0, navy, yellow),
        ((3.8, -10.7, 8.44), pi / 2, "reach", 1.0, sand, white),
        ((3.7, -9.2, 12.64), -1.4, "look", 1.0, navy, yellow),
    ]
    crew = [(Worker(p, h, size, suit=suit, hat=hat), p, v, ph, carry) for p, h, v, ph, carry, size, suit, hat in walkers]
    for w, *_, carry in crew:
        if carry:
            case = Build()
            case.box((0, -0.36, 0.20), (0.46, 0.27, 0.24))
            w.part(case, "Case", k.pale, "spine01", 0.012)
    posts = [(Worker(p, h, size, suit=suit, hat=hat), what, i) for i, (p, h, what, size, suit, hat) in enumerate(standing)]

    k.lens(23)
    k.cam.data.dof.use_dof = True
    k.cam.data.dof.aperture_fstop = 1.6

    def wave(t, frame):
        start = 0.25
        lift = ease((t - start) / 0.8)
        beat = sin(tau * 0.95 * (t - start))
        wrists, aims, poles = [], [], []
        for s in (1, -1):
            a = (0.34 + 0.30 * beat) * lift + (1 - lift) * 2.9
            wrists.append(Vector((s * sin(a), -0.10 - 0.25 * sin(pi * lift), cos(a))) * 0.405)
            hand = 0.34 + 0.52 * sin(tau * 0.95 * (t - start) - 0.7)
            aims.append(((s * sin(hand) * lift, -0.12, 1 if lift > 0.5 else -1), (-s, 0.0, 0.2) if lift > 0.5 else (0, 1, 0)))
            poles.append((s, 0.55, -0.25))
        # A small step from foot to foot keeps the hips alive.
        sway = sin(tau * 0.475 * (t - start))
        up = 0.30 * (1 - ease(t / 6)) + 0.02
        mara.act(frame, -0.05 * lift, 0.06 * sway, (0.05 * sway, up), ((0.03 + 0.05 * sway, 0.05 + 0.07 * max(0, sway)), (0.03 - 0.05 * sway, 0.05 + 0.07 * max(0, -sway))), wrists, poles, aims, 0.06)

    def post(w, what, i, t, frame):
        slow = sin(tau * t / (3.1 + 0.37 * i) + i)
        look, up = 0.25 * slow, 0.05
        legs = ((0.03 + 0.02 * slow, 0.05), (-0.03, 0.06))
        if what == "point":
            w.act(frame, 0.03, 0.05 * slow, (look, 0.35), legs, [(0.07, -0.05, -0.40), (-0.10, -0.33 + 0.02 * slow, 0.20 + 0.04 * slow)], aims=[((0, -0.1, -1), (0, 1, 0)), ((-0.2, -0.9, 0.5), (0, 0, 1))], curl=0.2)
        elif what == "reach":
            w.act(frame, 0.06, 0.04 * slow, (0.4 * look, 0.3), legs, [(0.02, -0.36, 0.04 + 0.05 * slow), (-0.03, -0.33, 0.12 - 0.04 * slow)], aims=[((0, -1, 0.4), (1, 0, 0)), ((0, -1, 0.4), (-1, 0, 0))], curl=0.2)
        elif what == "hold":
            w.act(frame, 0.08, 0.04 * slow, (look, -0.25 + 0.25 * max(0, slow)), legs, [(-0.02, -0.25, -0.22), (0.02, -0.25, -0.20)], aims=[((-0.4, -1, 0.1), (0, 0.2, 1)), ((0.4, -1, 0.1), (0, 0.2, 1))])
        else:
            w.act(frame, -0.03, 0.05 * slow, (look, 0.45), legs, [(0.10, 0.03, -0.38), (-0.10, 0.03, -0.38)])

    def update(t, f):
        wave(t, f)
        for w, start, speed, phase, carry in crew:
            w.walk(f, t, start, speed, phase, carry)
        for w, what, i in posts:
            post(w, what, i, t, f)
        # A crane arm comes down in one arc, then settles in front of Mara.
        u = ease(t / (seconds - 0.7)) * 0.75 + 0.25 * min(1, t / seconds)
        p0, p1, p2 = Vector((-37, -9.5, 14.5)), Vector((-20, -7.0, 10.0)), Vector((-10.1, -1.15, 1.28))
        eye = p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u
        drift = Vector((0, 0.020 * sin(1.7 * t) + 0.011 * sin(4.1 * t + 1), 0.016 * sin(2.3 * t + 2)))
        target = Vector((FACE, 0, 9.4)).lerp((-6.2, 0.42, 1.72), ease(u) ** 0.7)
        k.look(eye + drift, target)
        focus = (Vector((-6.2, 0, 1.5)) - eye).length
        k.cam.data.dof.focus_distance = focus
        k.cam.data.dof.keyframe_insert("focus_distance", frame=f)

    return k, update, seconds
