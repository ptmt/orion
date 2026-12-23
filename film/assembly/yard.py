"""Orbital yard for the assembly shots. Metres. Ship axis is X, nose toward -X."""

import random
import sys
from math import atan2, cos, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/draft"))
from common import Shot, ease  # noqa: E402

SHIP = ROOT / "models/current/Orion.blend"
CLOUDS = ROOT / "renders/flyby/8k_earth_clouds.jpg"
RING, TANK = 6.57, 1.57  # Tank centre from the ship axis, tank radius
SADDLES = (64.6, 77.8)  # Cradle stations along the aft tank row


def bearing(n):
    return radians(30 * n - 15)


def seat(n):
    a = bearing(n)
    return Vector((0, RING * cos(a), RING * sin(a)))


class Yard(Shot):
    def __init__(self, sun=(-0.45, -0.72, 0.53)):
        super().__init__(ambient=0.006)
        self.cam.data.clip_start, self.cam.data.clip_end = 0.1, 3e4
        self.steel = self.metal((0.33, 0.35, 0.37), 0.42)
        self.dark = self.mat((0.035, 0.04, 0.045))
        self.white = self.mat((0.66, 0.67, 0.66))
        self.orange = self.mat((0.72, 0.16, 0.015))
        self.lamp = self.mat((1, 0.86, 0.66), glow=14)
        self.cyan = self.mat((0.25, 0.8, 1), glow=9)
        self.red = self.mat((1, 0.06, 0.03), glow=9)
        self.pulses = []
        self.sun(sun, 4.6)
        # Blue light bounced from Earth keeps the undersides readable.
        shine = self.sun((0.12, 0.42, -0.9), 0.16, 2.2)
        shine.data.color = (0.42, 0.62, 1)
        earth = self.earth(sun)
        earth.location = Vector((0.12, 0.42, -0.9)).normalized() * 6791
        earth.rotation_euler = (radians(70), 0, radians(-100))
        self.clouds(earth)
        self.air(earth.location, sun)
        self.load()

    def metal(self, rgb, rough):
        m = self.mat(rgb)
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 0.85, rough
        t = m.node_tree
        grain = t.nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value = 5, 8
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], grain.inputs["Vector"])
        spread = t.nodes.new("ShaderNodeMapRange")
        spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = rough - 0.14, rough + 0.2
        t.links.new(grain.outputs["Fac"], spread.inputs["Value"])
        t.links.new(spread.outputs[0], p.inputs["Roughness"])
        return m

    def clouds(self, earth):
        """Cloud map, broken up with noise because the map is only 5 km per pixel."""
        if not CLOUDS.exists():
            return
        t = earth.data.materials[0].node_tree
        colour = t.nodes["Principled BSDF"].inputs["Emission Color"]
        tex = t.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(CLOUDS))
        noise = t.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 0.022
        noise.inputs["Detail"].default_value = 9
        noise.inputs["Roughness"].default_value = 0.68
        noise.inputs["Distortion"].default_value = 0.6
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])

        def math(op, a, b):
            n = t.nodes.new("ShaderNodeMath")
            n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    t.links.new(v, n.inputs[i])
            return n.outputs[0]

        edge = math("ADD", tex.outputs[0], math("MULTIPLY", math("SUBTRACT", noise.outputs["Fac"], 0.5), 1.5))
        cover = t.nodes.new("ShaderNodeMapRange")
        cover.interpolation_type = "SMOOTHSTEP"
        cover.inputs["From Min"].default_value, cover.inputs["From Max"].default_value = 0.08, 0.8
        t.links.new(edge, cover.inputs["Value"])
        ground = t.nodes.new("ShaderNodeHueSaturation")
        ground.inputs["Saturation"].default_value, ground.inputs["Value"].default_value = 0.8, 0.5
        if colour.is_linked:
            t.links.new(colour.links[0].from_socket, ground.inputs["Color"])
        else:
            ground.inputs["Color"].default_value = colour.default_value
        mix = t.nodes.new("ShaderNodeMixRGB")
        mix.inputs[2].default_value = (0.8, 0.84, 0.9, 1)
        t.links.new(cover.outputs[0], mix.inputs[0])
        t.links.new(ground.outputs[0], mix.inputs[1])
        # Haze thickens toward the limb.
        rim = t.nodes.new("ShaderNodeLayerWeight")
        rim.inputs["Blend"].default_value = 0.22
        haze = t.nodes.new("ShaderNodeMixRGB")
        haze.inputs[2].default_value = (0.2, 0.42, 0.85, 1)
        t.links.new(math("MULTIPLY", math("POWER", rim.outputs["Facing"], 2.5), 0.6), haze.inputs[0])
        t.links.new(mix.outputs[0], haze.inputs[1])
        t.links.new(haze.outputs[0], colour)

    def air(self, centre, sun):
        """Thin blue line above the horizon."""
        m = self.mat((0.16, 0.42, 1), glow=1.1, alpha=0.5)
        t = m.node_tree
        geo = t.nodes.new("ShaderNodeNewGeometry")
        dot = t.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        t.links.new(geo.outputs["Normal"], dot.inputs[0])
        t.links.new(geo.outputs["Incoming"], dot.inputs[1])
        fade = t.nodes.new("ShaderNodeMapRange")
        fade.interpolation_type = "SMOOTHSTEP"
        # Transparent at the silhouette of the shell and brightest just above the ground.
        fade.inputs["From Max"].default_value = 0.1
        fade.inputs["To Max"].default_value = 0.75
        size = t.nodes.new("ShaderNodeMath")
        size.operation = "ABSOLUTE"
        t.links.new(dot.outputs["Value"], size.inputs[0])
        t.links.new(size.outputs[0], fade.inputs["Value"])
        far = t.nodes.new("ShaderNodeMath")
        far.operation = "SUBTRACT"
        far.inputs[0].default_value = 1
        t.links.new(geo.outputs["Backfacing"], far.inputs[1])
        both = t.nodes.new("ShaderNodeMath")
        both.operation = "MULTIPLY"
        t.links.new(far.outputs[0], both.inputs[0])
        t.links.new(fade.outputs[0], both.inputs[1])
        t.links.new(both.outputs[0], t.nodes["Principled BSDF"].inputs["Alpha"])
        t.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
        t.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
        shell = self.ball(m, centre, 6404, 256)
        shell.name = "Air"
        # Keep only the far side, so the shell does not veil the ground.
        shell.data.flip_normals()
        shell.visible_shadow = shell.visible_diffuse = shell.visible_glossy = False

    # Meshes

    def group(self, name, loc=(0, 0, 0), parent=None, moving=False):
        ob = self.add(bpy.data.objects.new(name, None))
        ob.location, ob.parent = loc, parent
        if moving:
            self.moving.add(ob)
        return ob

    def mesh(self, name, verts, faces, m, parent=None, smooth=False):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.materials.append(m)
        data.polygons.foreach_set("use_smooth", [smooth] * len(faces))
        ob = self.add(bpy.data.objects.new(name, data))
        ob.parent = parent
        return ob

    def bars(self, name, segments, m, parent=None, sides=6):
        """Many round bars (a, b, radius) in one mesh."""
        verts, faces = [], []
        for a, b, r in segments:
            a, b = Vector(a), Vector(b)
            u = (b - a).orthogonal().normalized()
            v = (b - a).cross(u).normalized()
            i = len(verts)
            for end in (a, b):
                verts += [
                    end + r * (cos(tau * k / sides) * u + sin(tau * k / sides) * v)
                    for k in range(sides)
                ]
            faces += [
                (i + k, i + (k + 1) % sides, i + sides + (k + 1) % sides, i + sides + k)
                for k in range(sides)
            ]
            faces += [
                tuple(i + k for k in reversed(range(sides))),
                tuple(i + sides + k for k in range(sides)),
            ]
        return self.mesh(name, verts, faces, m, parent)

    def block(self, m, loc, size, parent, bevel=0.05):
        x, y, z = (s / 2 for s in size)
        verts = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        ob = self.mesh("Block", verts, faces, m, parent)
        ob.location = loc
        if bevel:
            mod = ob.modifiers.new("Bevel", "BEVEL")
            mod.width, mod.segments = bevel, 2
        return ob

    def band(self, name, x, centre, r, width, start, end, m, thick=0.06, parent=None):
        """Curved strap around a tank between two bearings."""
        n = 40
        verts, faces = [], []
        for i in range(n + 1):
            a = start + (end - start) * i / n
            for dx, dr in ((0, 0), (width, 0), (width, thick), (0, thick)):
                q = (r + dr) * Vector((0, cos(a), sin(a)))
                verts.append(Vector((x + dx, 0, 0)) + Vector(centre) + q)
        for i in range(n):
            for j in range(4):
                a, b = 4 * i + j, 4 * i + (j + 1) % 4
                faces.append((a, b, b + 4, a + 4))
        faces += [(3, 2, 1, 0), tuple(4 * n + j for j in range(4))]
        return self.mesh(name, verts, faces, m, parent, True)

    # Ships

    def load(self):
        with bpy.data.libraries.load(str(SHIP)) as (src, dst):
            dst.collections = [c for c in src.collections if c[:2] in {f"0{i}" for i in range(1, 8)}]
        self.parts = {c.name[:2]: c for c in dst.collections}
        for c in self.parts.values():
            self.s.collection.children.link(c)
        bpy.context.view_layer.update()
        self.finish_tanks()
        # Radiators are cold until the drive runs.
        for m in bpy.data.materials:
            if m.name.startswith(("Thermal faces", "Heat rejection")) and m.use_nodes:
                p = m.node_tree.nodes.get("Principled BSDF")
                for link in list(p.inputs["Emission Strength"].links):
                    m.node_tree.links.remove(link)
                p.inputs["Emission Strength"].default_value = 0
        self.kits = {k: self.kit(k, c.objects) for k, c in self.parts.items() if k not in ("01", "04")}
        frame = self.parts["01"].objects
        self.kits["frame"] = self.kit("frame", [o for o in frame if not o.name.startswith("Forward geom")])
        self.kits["screen"] = self.kit("screen", [o for o in frame if o.name.startswith("Forward geom")])
        tanks = self.parts["04"].objects
        self.kits["fore"] = self.kit("fore", [o for o in tanks if o.name.endswith("A") and o.name[0] == "W"])
        self.kits["aft"] = self.kit("aft", [o for o in tanks if o.name.endswith("B") and o.name[0] == "W"])
        self.kits["half"] = self.kit("half", [o for o in tanks if o.name[0] == "W" and o.name[-3:] in ("01A", "02A", "03A", "04A", "12A", "11A", "10A")])
        self.tanks = {int(o.name[-3:-1]): o for o in tanks if o.name.endswith("B") and o.name[0] == "W"}

    def finish_tanks(self):
        """Quilted insulation, barrel joints, orange bands and stencilled numbers."""
        for o in list(self.parts["04"].objects):
            n = int(o.name[-3:-1])
            c, me = seat(n), o.data
            x0 = min(v.co.x for v in me.vertices)
            uv = me.uv_layers.new(name="Quilt").data
            for f in me.polygons:
                ref = None
                for i in f.loop_indices:
                    v = me.vertices[me.loops[i].vertex_index].co
                    a = atan2(v.z - c.z, v.y - c.y)
                    ref = a if ref is None else ref
                    a += tau * round((ref - a) / tau)
                    uv[i].uv = (v.x - x0, a * TANK)
            for x, side in ((x0 + 5.3, 1), (x0 + 13.4, 1)):
                self.stencil(o, o.name[-3:], x, c, bearing(n) + 0.42 * (1 if cos(bearing(n)) < 0 else -1) * side)
        for name, tone in (("Cell A", (0.60, 0.59, 0.555)), ("Cell B", (0.64, 0.63, 0.60))):
            m = bpy.data.materials.get(name)
            if m:
                self.insulation(m, tone)

    def insulation(self, m, tone):
        m.use_nodes = True
        t = m.node_tree
        p = t.nodes["Principled BSDF"]
        p.inputs["Metallic"].default_value = 0
        if "Sheen Weight" in p.inputs:
            p.inputs["Sheen Weight"].default_value = 0.15

        def math(op, a, b=0.0):
            n = t.nodes.new("ShaderNodeMath")
            n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    t.links.new(v, n.inputs[i])
            return n.outputs[0]

        uv = t.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "Quilt"
        xy = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(uv.outputs[0], xy.inputs[0])
        u, v = xy.outputs[0], xy.outputs[1]
        pos = t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]

        def noise(scale, detail):
            n = t.nodes.new("ShaderNodeTexNoise")
            n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
            t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], n.inputs["Vector"])
            return n.outputs["Fac"]

        wobble = math("MULTIPLY", math("SUBTRACT", noise(1.7, 3), 0.5), 0.12)
        # 12 diamonds around the tank so the pattern closes on itself.
        k = 12 / TANK / 2
        a = math("ABSOLUTE", math("SINE", math("ADD", math("MULTIPLY", math("ADD", u, v), k), wobble)))
        b = math("ABSOLUTE", math("SINE", math("ADD", math("MULTIPLY", math("SUBTRACT", u, v), k), wobble)))
        quilt = math("POWER", math("MULTIPLY", a, b), 0.4)
        # Domes are plain foil-backed blankets.
        barrel = math("MULTIPLY", math("GREATER_THAN", u, 1.58), math("LESS_THAN", u, 18.22))
        height = math("ADD", math("MULTIPLY", math("MULTIPLY", quilt, barrel), 0.045), math("MULTIPLY", noise(3.1, 6), 0.035))
        joint = math("LESS_THAN", math("PINGPONG", math("SUBTRACT", u, 1.58), 1.664), 0.028)
        height = math("SUBTRACT", height, math("MULTIPLY", joint, 0.04))
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.8, 1
        t.links.new(height, bump.inputs["Height"])
        t.links.new(bump.outputs[0], p.inputs["Normal"])

        def mix(fac, one, two):
            n = t.nodes.new("ShaderNodeMixRGB")
            t.links.new(fac, n.inputs[0])
            for i, v in ((1, one), (2, two)):
                if isinstance(v, tuple):
                    n.inputs[i].default_value = (*v, 1)
                else:
                    t.links.new(v, n.inputs[i])
            return n.outputs[0]

        worn = mix(math("MULTIPLY", noise(0.9, 7), 0.55), tone, tuple(0.72 * c for c in tone))
        seam = mix(math("MULTIPLY", math("LESS_THAN", quilt, 0.3), barrel), worn, tuple(0.5 * c for c in tone))
        band = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", u, 1.86)), 0.09)
        paint = mix(band, seam, (0.62, 0.13, 0.012))
        t.links.new(mix(joint, paint, (0.09, 0.09, 0.09)), p.inputs["Base Color"])
        t.links.new(math("ADD", 0.42, math("MULTIPLY", noise(2.3, 4), 0.3)), p.inputs["Roughness"])

    def stencil(self, tank, text, x, c, a0, size=0.95):
        """Number wrapped round the barrel and joined to the tank object by parenting."""
        curve = bpy.data.curves.new("Stencil", "FONT")
        curve.body, curve.size, curve.align_x, curve.align_y = text, size, "CENTER", "CENTER"
        tmp = self.add(bpy.data.objects.new("Stencil", curve))
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp)
        import bmesh

        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(2):
            bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.12], cuts=2)
            bmesh.ops.triangulate(bm, faces=bm.faces)
        way = -1 if cos(a0) < 0 else 1
        for v in bm.verts:
            a = a0 + way * v.co.y / TANK
            v.co = Vector((x - way * v.co.x, c.y + (TANK + 0.03) * cos(a), c.z + (TANK + 0.03) * sin(a)))
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        me.materials.append(self.dark)
        ob = bpy.data.objects.new("Stencil " + text, me)
        ob.parent = tank
        self.parts["04"].objects.link(ob)

    def kit(self, name, objects):
        """Linked copies, so moving the hero ship's tanks leaves its neighbours alone."""
        c = bpy.data.collections.new("Kit " + name)
        for o in objects:
            if o.type != "MESH":
                continue
            copy = bpy.data.objects.new("Kit " + o.name, o.data)
            copy.matrix_world = o.matrix_world
            c.objects.link(copy)
        return c

    def neighbour(self, loc, kits):
        root = self.group("Neighbour", loc)
        for k in kits:
            ob = self.group("Kit " + k, parent=root)
            ob.instance_type, ob.instance_collection = "COLLECTION", self.kits[k]
        return root

    def cradles(self, strapped):
        """Inner saddles wait on struts. Seated tanks also carry the outer strap."""
        struts = []
        for n in range(1, 13):
            a, c = bearing(n), seat(n)
            out = Vector((0, cos(a), sin(a)))
            for x in SADDLES:
                self.band("Saddle", x, c, TANK + 0.03, 0.42, a + 0.62 * pi, a + 1.38 * pi, self.steel, 0.09)
                foot = Vector((x + 0.21, 0, 0))
                struts += [
                    (foot + out * 1.8, foot + out * (RING - TANK - 0.08), 0.09),
                ]
                if n in strapped:
                    self.band("Strap", x, c, TANK + 0.03, 0.42, a - 0.62 * pi, a + 0.62 * pi, self.steel)
        self.bars("Saddle struts", struts, self.steel)

    # Scaffolding

    def truss(self, a, b, w, bay=None):
        """Four chords, frames and diagonals as bar segments."""
        a, b = Vector(a), Vector(b)
        d = b - a
        bay = bay or w * 1.25
        n = max(1, round(d.length / bay))
        d = d.normalized()
        u = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        v = d.cross(u).normalized()
        corners = [(u * i + v * j) * w / 2 for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        r = w * 0.045
        out = [(a + c, b + c, r) for c in corners]
        step = (b - a) / n
        for i in range(n + 1):
            p = a + step * i
            for k in range(4):
                c, e = corners[k], corners[(k + 1) % 4]
                out.append((p + c, p + e, r * 0.6))
                if i < n:
                    c, e = (c, e) if i % 2 else (e, c)
                    out.append((p + c, p + step + e, r * 0.55))
        return out

    def dock(self):
        """C-shaped portals, open toward -Y where the tanks arrive."""
        bars, rails, lamps = [], [], []
        top, back = 13.2, 13.2
        xs = [8, 32, 56, 84, 112]
        for x in xs:
            bars += self.truss((x, back, -top), (x, back, top), 1.5)
            for z in (-top, top):
                bars += self.truss((x, -9.5, z), (x, back, z), 1.5)
                lamps.append((x, -9.5, z * 0.93))
            lamps.append((x, back - 0.9, 0))
        for y, z in ((back, top), (back, -top), (-9.5, top), (-9.5, -top), (back, 0)):
            bars += self.truss((2, y, z), (118, y, z), 1.2)
        # Catwalk with handrails along the back wall and the upper outer beam.
        for y, z in ((back - 1.5, -4), (-9.5, top + 0.75)):
            for side in (-0.5, 0.5):
                for h in (0, 0.55, 1.1):
                    (rails if h else bars).append(((2, y + side, z + h), (118, y + side, z + h), 0.032))
                bars += [((x, y + side, z), (x, y + side, z + 1.1), 0.028) for x in range(2, 119, 2)]
            bars += [((x / 2, y - 0.5, z), (x / 2, y + 0.5, z), 0.03) for x in range(4, 237)]
        c = bpy.data.collections.new("Kit dock")
        for ob in (
            self.bars("Scaffold", bars, self.steel, sides=5),
            self.bars("Handrails", rails, self.orange),
            self.bars("Work lights", [(Vector(p) - Vector((0.45, 0, 0)), Vector(p) + Vector((0.45, 0, 0)), 0.13) for p in lamps], self.lamp),
        ):
            if ob.name.startswith("Handrails"):
                continue  # Too thin to survive at a distance, so only the near dock has them.
            self.s.collection.objects.unlink(ob)
            c.objects.link(ob)
        self.s.collection.children.link(c)
        self.kits["dock"] = c
        for x in (56, 84):
            self.spot("Work light", (x, -9, 11.8), (x + 5, -5, 0), 3800, (1, 0.8, 0.56))

    def spot(self, name, loc, target, energy, rgb, angle=80):
        data = bpy.data.lights.new(name, "SPOT")
        data.energy, data.color, data.spot_size, data.spot_blend = energy, rgb, radians(angle), 0.6
        data.shadow_soft_size = 0.3
        ob = self.add(bpy.data.objects.new(name, data))
        ob.location = loc
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ob

    def neighbours(self):
        self.neighbour((10, 62, -5), ("dock", "frame", "02", "03", "05", "fore", "aft", "07"))
        self.neighbour((-8, 124, -12), ("dock", "frame", "05", "half"))
        self.neighbour((152, 34, -34), ("dock", "frame", "02", "03", "05", "half"))
        return self.neighbour((30, 186, -18), ("dock", "frame", "02", "03", "05", "06", "07", "fore", "aft"))

    # Robots

    def tug(self, x, n):
        """Tank handler. Local +Y points away from the ship."""
        root = self.group("Tug", moving=True)
        root.rotation_euler.x = bearing(n)
        g = self.group("Tug body", (x, TANK + 1.5, 0), root)
        self.tug_body(g)
        # Braking jets fire toward the ship, clear of the tank.
        jets = []
        for sz in (-1, 1):
            jet = self.plume((0, 0.1, 0.9 * sz), (0, -0.55, sz), 1.3, 0.16, g)
            for node in jet.data.materials[0].node_tree.nodes:
                if node.type == "MAP_RANGE":
                    node.inputs["To Min"].default_value = 0.05
            self.moving.add(jet)
            jets.append(jet)
        return root, jets

    def tug_body(self, g):
        self.block(self.white, (0, 0.1, 0), (2.0, 0.95, 1.35), g, 0.12)
        self.block(self.dark, (0, 0.62, 0), (1.3, 0.16, 0.9), g)
        self.block(self.orange, (0, -0.05, 0), (2.06, 0.2, 1.41), g, 0.06)
        arms = []
        for sx in (-1, 1):
            for sz in (-1, 1):
                self.block(self.dark, (1.12 * sx, 0.3, 0.6 * sz), (0.34, 0.5, 0.34), g)
                # Jointed arm down to a pad on the tank skin.
                a = 0.62 * sz
                y, z = TANK * cos(a) - TANK - 1.5, TANK * sin(a)
                elbow = (0.72 * sx, -0.75, 1.28 * sz)
                arms += [((0.6 * sx, -0.2, 0.55 * sz), elbow, 0.075), (elbow, (0.72 * sx, y + 0.1, z), 0.06)]
                pad = self.block(self.dark, (0.72 * sx, y + 0.05, z), (0.42, 0.1, 0.36), g, 0.03)
                pad.rotation_euler.x = a
        self.bars("Arms", arms, self.steel, g, 10)
        for sx in (-1, 1):
            self.ball(self.lamp, (0.75 * sx, -0.42, 0), 0.07, 12).parent = g
        for m, sx in ((self.red, -1), (self.cyan, 1)):
            self.ball(m, (0.9 * sx, 0.68, 0.6), 0.06, 12).parent = g
        # Radiator louvres, camera mast, tool rail and propellant bottles.
        for i in range(7):
            self.block(self.steel, (0, 0.715, -0.36 + 0.12 * i), (1.16, 0.03, 0.03), g, 0)
        self.bars("Fittings", [
            ((-0.8, 0.55, -0.72), (0.8, 0.55, -0.72), 0.035), ((-0.8, 0.25, -0.72), (0.8, 0.25, -0.72), 0.035),
            ((0.55, 0.55, 0.6), (0.55, 1.15, 0.6), 0.025), ((-0.7, 0.55, 0.45), (-0.7, 1.35, 0.45), 0.012),
        ], self.steel, g, 10)
        self.bars("Bottles", [((sx * 0.35 - 0.28, 0.35, 0.75), (sx * 0.35 + 0.28, 0.35, 0.75), 0.13) for sx in (-1, 1)], self.steel, g, 20)
        self.block(self.dark, (0.55, 1.15, 0.6), (0.22, 0.14, 0.16), g, 0.03)

    def scout(self):
        """Small free-flying inspection drone."""
        g = self.group("Inspection drone", moving=True)
        self.block(self.white, (0, 0, 0), (0.55, 0.42, 0.3), g, 0.08)
        self.block(self.dark, (0, -0.24, 0), (0.24, 0.1, 0.2), g, 0.03)
        self.bars("Booms", [((-0.6, 0, 0), (0.6, 0, 0), 0.03), ((0, 0, -0.45), (0, 0, 0.45), 0.03)], self.steel, g)
        for x in (-0.6, 0.6):
            self.block(self.orange, (x, 0, 0), (0.12, 0.2, 0.34), g, 0.03)
        self.ball(self.cyan, (0, -0.3, 0.02), 0.05, 12).parent = g
        self.ball(self.red, (0, 0, 0.47), 0.05, 12).parent = g
        return g

    def welder(self, x, n):
        """Crawler on the outer strap. Rotating its root about X moves it round the tank."""
        root = self.group("Welder", Vector((x, 0, 0)) + seat(n), moving=True)
        # Built with the torch at +X, then mirrored toward the camera side of the strap.
        g = self.group("Welder body", (0.42, 0, 0), root)
        g.scale.x = -1
        r = TANK + 0.09
        self.block(self.white, (0.2, r + 0.22, 0), (0.46, 0.2, 0.6), g, 0.05)
        self.block(self.orange, (0.2, r + 0.335, 0.1), (0.38, 0.05, 0.3), g, 0.02)
        self.block(self.dark, (0.2, r + 0.35, -0.17), (0.2, 0.1, 0.14), g, 0.03)
        wheels = [
            ((0.2 + s * 0.13, r + 0.07, z), (0.2 + s * 0.2, r + 0.07, z), 0.07)
            for s in (-1, 1)
            for z in (-0.21, 0, 0.21)
        ]
        self.bars("Wheels", wheels, self.dark, g, 20)
        tip = Vector((0.45, TANK + 0.1, 0))
        self.bars(
            "Torch arm",
            [((0.4, r + 0.24, 0), (0.64, r + 0.36, 0), 0.032), ((0.64, r + 0.36, 0), tip + Vector((0.05, 0.1, 0)), 0.024)],
            self.steel, g, 12,
        )
        self.bars("Nozzle", [(tip + Vector((0.055, 0.11, 0)), tip + Vector((0.012, 0.03, 0)), 0.034)], self.orange, g, 12)
        self.ball(self.cyan, (0.2, r + 0.4, -0.2), 0.02, 12).parent = g
        tip.x = 0.42 - tip.x
        return root, tip

    def seam(self, x, n, start, end):
        """Weld bead that appears at the torch and cools behind it. Returns set(angle)."""
        c = seat(n)
        m = self.mat((0.2, 0.2, 0.21))
        t = m.node_tree
        p = t.nodes["Principled BSDF"]
        p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 0.8, 0.35
        pos = t.nodes.new("ShaderNodeSeparateXYZ")
        shift = t.nodes.new("ShaderNodeVectorMath")
        shift.operation, shift.inputs[1].default_value = "SUBTRACT", c
        t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"], shift.inputs[0])
        t.links.new(shift.outputs[0], pos.inputs[0])

        def math(op, a, b):
            node = t.nodes.new("ShaderNodeMath")
            node.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    node.inputs[i].default_value = v
                else:
                    t.links.new(v, node.inputs[i])
            return node.outputs[0]

        # Angle measured from the middle of the run, so atan2 never wraps inside it.
        mid = (start + end) / 2
        y = math("ADD", math("MULTIPLY", pos.outputs["Y"], cos(mid)), math("MULTIPLY", pos.outputs["Z"], sin(mid)))
        z = math("SUBTRACT", math("MULTIPLY", pos.outputs["Z"], cos(mid)), math("MULTIPLY", pos.outputs["Y"], sin(mid)))
        head = t.nodes.new("ShaderNodeValue")
        way = 1 if end > start else -1
        behind = math("MULTIPLY", math("SUBTRACT", head.outputs[0], math("ARCTAN2", z, y)), way)
        ramp = t.nodes.new("ShaderNodeValToRGB")
        stops = [(0, (1, 0.8, 0.45)), (0.05, (1, 0.36, 0.05)), (0.2, (0.6, 0.06, 0.003)), (0.5, (0.09, 0.003, 0)), (1, (0, 0, 0))]
        e = ramp.color_ramp.elements
        for i, (at, rgb) in enumerate(stops):
            stop = e[i] if i < 1 else (e[-1] if i == len(stops) - 1 else e.new(at))
            stop.position, stop.color = at, (*rgb, 1)
        t.links.new(math("DIVIDE", behind, 0.75), ramp.inputs[0])
        t.links.new(ramp.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 9
        t.links.new(math("GREATER_THAN", behind, 0), p.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
        # Overlapping scallops read as a stacked bead at close range.
        verts, faces, rows, ring = [], [], 420, 7
        for i in range(rows + 1):
            a = start + (end - start) * i / rows
            size = 0.021 + 0.004 * abs(sin(pi * i / 3))
            for k in range(ring):
                b = pi * k / (ring - 1)
                r = TANK + 0.012 + size * sin(b)
                verts.append(c + Vector((x + 1.25 * size * cos(b), r * cos(a), r * sin(a))))
        for i in range(rows):
            for k in range(ring - 1):
                j = i * ring + k
                faces.append((j, j + 1, j + ring + 1, j + ring))
        self.mesh("Weld bead", verts, faces, m, smooth=True)

        def at(angle, frame):
            head.outputs[0].default_value = angle - mid
            head.outputs[0].keyframe_insert("default_value", frame=frame)

        return at

    def arc(self, size, energy, seed, count):
        """Arc light, halo and sparks. Sparks fly straight because nothing pulls them down."""
        rng = random.Random(seed)
        root = self.group("Arc", moving=True)
        core = self.ball(self.mat((0.72, 0.86, 1), glow=60), (0, 0, 0), 0.02 * size, 16)
        core.parent = root
        data = bpy.data.lights.new("Arc", "POINT")
        data.color, data.shadow_soft_size = (0.6, 0.78, 1), 0.03 * size
        light = self.add(bpy.data.objects.new("Arc", data))
        light.parent = root
        m = self.mat((0.55, 0.75, 1), glow=5, alpha=0.5)
        t = m.node_tree
        grad = t.nodes.new("ShaderNodeTexGradient")
        grad.gradient_type = "SPHERICAL"
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], grad.inputs[0])
        fall = t.nodes.new("ShaderNodeMath")
        fall.operation, fall.inputs[1].default_value = "POWER", 3.5
        t.links.new(grad.outputs["Fac"], fall.inputs[0])
        t.links.new(fall.outputs[0], t.nodes["Principled BSDF"].inputs["Alpha"])
        halo = self.mesh("Halo", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, root)
        halo.visible_shadow = False
        face = halo.constraints.new("COPY_ROTATION")
        face.target = self.cam
        self.moving.add(halo)
        hot = self.mat((1, 0.5, 0.14), glow=26)
        sparks = []
        for _ in range(count):
            ob = self.bars("Spark", [((0, 0, -0.5), (0, 0, 0.5), 0.5)], hot, sides=4)
            ob.visible_shadow = False
            self.moving.add(ob)
            sparks.append({"ob": ob, "born": -9, "life": 0})

        def at(t, frame, pos, normal, on=True):
            root.location = pos
            flick = rng.uniform(0.55, 1.15) if on else 0
            data.energy = energy * flick
            data.keyframe_insert("energy", frame=frame)
            core.scale = (1 if on else 0.001,) * 3
            core.keyframe_insert("scale", frame=frame)
            halo.scale = (0.55 * size * (0.7 + 0.4 * flick) if on else 0.001,) * 3
            normal = Vector(normal).normalized()
            for s in sparks:
                ob = s["ob"]
                if t - s["born"] > s["life"]:
                    if on:
                        away = normal * 0.8 + Vector([rng.gauss(0, 0.75) for _ in range(3)])
                        if away.dot(normal) < 0.1:
                            away -= normal * (away.dot(normal) - 0.1)
                        s.update(p=Vector(pos), v=away.normalized() * rng.uniform(1, 4.2) * size**0.5,
                                 life=rng.uniform(0.15, 0.7), born=t - rng.uniform(0, 0.15))
                    else:
                        s.update(born=t, life=0.01, p=Vector(pos), v=normal)
                age = t - s["born"]
                fade = max(0, 1 - age / max(s["life"], 1e-3)) if on or age < s["life"] else 0
                ob.location = s["p"] + s["v"] * age
                ob.rotation_euler = s["v"].to_track_quat("Z", "Y").to_euler()
                w = 0.0045 * size**0.8 * fade + 1e-5
                ob.scale = (w, w, s["v"].length * 0.035 * (0.4 + fade) if fade else 1e-5)

        return at

    def bake(self, seconds, fps, update):
        s = self.s
        frames = round(seconds * fps)
        s.render.fps, s.frame_start, s.frame_end = fps, 1, frames
        for f in range(1, frames + 1):
            update((f - 1) / fps, f)
            for ob in {self.cam, *self.moving}:
                for path in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(path, frame=f)
