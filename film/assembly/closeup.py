"""Parts that only the close `seat` shot needs: tank handlers, boom skin and tank markings."""

import random
from math import cos, sin, tau

import bpy
from mathutils import Matrix, Vector

from detail import graph
from yard import TANK, bearing, seat

BOX = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))


class Build:
    """Collects boxes and turned parts into one mesh per material."""

    def __init__(self):
        self.verts, self.faces, self.smooth = [], [], []

    def box(self, loc, size, turn=None):
        i, loc = len(self.verts), Vector(loc)
        for sx in (-0.5, 0.5):
            for sy in (-0.5, 0.5):
                for sz in (-0.5, 0.5):
                    v = Vector((sx * size[0], sy * size[1], sz * size[2]))
                    self.verts.append(loc + (turn @ v if turn else v))
        self.faces += [tuple(i + j for j in f) for f in BOX]
        self.smooth += [False] * 6

    def lathe(self, a, b, profile, sides=20):
        """Turned part along a-b. Profile is (fraction along, radius)."""
        a, b = Vector(a), Vector(b)
        d = b - a
        u = d.orthogonal().normalized()
        v = d.cross(u).normalized()
        i = len(self.verts)
        for f, r in profile:
            self.verts += [a + d * f + r * (cos(tau * k / sides) * u + sin(tau * k / sides) * v) for k in range(sides)]
        for j in range(len(profile) - 1):
            for k in range(sides):
                p, q = i + j * sides + k, i + j * sides + (k + 1) % sides
                self.faces.append((p, q, q + sides, p + sides))
                self.smooth.append(abs(profile[j][0] - profile[j + 1][0]) > 1e-4)
        last = i + (len(profile) - 1) * sides
        self.faces += [tuple(i + k for k in reversed(range(sides))), tuple(last + k for k in range(sides))]
        self.smooth += [False] * 2

    def rod(self, a, b, r, sides=12):
        self.lathe(a, b, ((0, r), (1, r)), sides)

    def cable(self, points, r):
        """Smooth hose through the given points."""
        pts = [Vector(p) for p in points]
        pts = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
        line = []
        for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
            for j in range(8):
                t = j / 8
                line.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
        line.append(pts[-2])
        for a, b in zip(line, line[1:]):
            self.rod(a, b, r, 8)

    def make(self, k, name, m, parent=None, bevel=0.0):
        ob = k.mesh(name, self.verts, self.faces, m, parent)
        ob.data.polygons.foreach_set("use_smooth", self.smooth)
        if bevel:
            mod = ob.modifiers.new("Bevel", "BEVEL")
            mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
        return ob


def paint(k, rgb, metal=0.0, rough=0.5, dirt=0.6, scale=1.0):
    """Plain finish with stains and scuffs, without drawn panel lines."""
    m = k.mat(rgb)
    t, math, noise = graph(m)
    p = t.nodes["Principled BSDF"]
    stain = math("ADD", 1 - dirt * 0.75, math("MULTIPLY", noise(2.2 * scale, 9, (0.5, 1, 1), 0.4), dirt))
    scuff = math("SUBTRACT", 1, math("MULTIPLY", math("GREATER_THAN", noise(11 * scale, 8, (0.4, 1, 1)), 0.64), 0.45 * dirt))
    out = t.nodes.new("ShaderNodeVectorMath")
    out.operation, out.inputs[0].default_value = "SCALE", rgb
    t.links.new(math("MULTIPLY", stain, scuff), out.inputs["Scale"])
    t.links.new(out.outputs[0], p.inputs["Base Color"])
    t.links.new(math("ADD", rough - 0.15, math("MULTIPLY", noise(5 * scale, 7), 0.3)), p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = metal
    return m


def finishes(k):
    if not hasattr(k, "finish"):
        k.finish = {
            "shell": paint(k, (0.40, 0.39, 0.365), rough=0.48),
            "frame": paint(k, (0.10, 0.105, 0.11), 0.6, 0.42),
            "alloy": paint(k, (0.34, 0.345, 0.35), 0.9, 0.36),
            "rubber": paint(k, (0.022, 0.023, 0.025), rough=0.6),
            "foil": paint(k, (0.40, 0.27, 0.11), 0.85, 0.34, 0.8, 2.5),
            "mark": paint(k, (0.34, 0.085, 0.02), rough=0.55),
        }
    return k.finish


def handler(k, g):
    """Tank handler body. Local +Y points away from the ship, the tank is below."""
    f = finishes(k)
    b = {name: Build() for name in f}
    shell, frame, alloy, rubber, foil, mark = (b[n] for n in ("shell", "frame", "alloy", "rubber", "foil", "mark"))

    # Open chassis: two side frames joined by cross members, with a machinery core.
    frame.box((0, 0.02, 0), (1.5, 0.42, 0.62))
    for sz in (-1, 1):
        for y in (-0.36, 0.42):
            frame.box((0, y, 0.56 * sz), (2.0, 0.07, 0.07))
        for i in range(6):
            frame.box((-0.975 + 0.39 * i, 0.03, 0.56 * sz), (0.05, 0.74, 0.05))
    for x in (-0.975, -0.2, 0.2, 0.975):
        for y in (-0.36, 0.42):
            frame.box((x, y, 0), (0.06, 0.06, 1.1))
    # Avionics units bolted into the bays, each with a raised lid and connectors.
    rng = random.Random(8)
    for sz in (-1, 1):
        for i, x in enumerate((-0.78, -0.39, 0, 0.39, 0.78)):
            h, deep = rng.uniform(0.42, 0.62), rng.uniform(0.12, 0.2)
            y = 0.03 + rng.uniform(-0.06, 0.06)
            unit = foil if (i + (sz > 0)) % 4 == 3 else shell
            unit.box((x, y, (0.55 + deep / 2) * sz), (0.31, h, deep))
            alloy.box((x, y, (0.558 + deep) * sz), (0.24, h - 0.1, 0.016))
            for dx in (-0.09, 0.03, 0.09):
                alloy.rod((x + dx, y - h / 2, (0.6) * sz), (x + dx, y - h / 2 - 0.06, 0.6 * sz), 0.018, 8)
            rubber.cable(((x + 0.03, y - h / 2 - 0.05, 0.6 * sz), (x + 0.1, -0.42, 0.63 * sz), (x + 0.28, -0.42, 0.6 * sz), (x + 0.4, -0.3, 0.52 * sz)), 0.013)
    # End bulkheads: hatch, handrail and a connector plate.
    for sx in (-1, 1):
        shell.box((1.0 * sx, 0.03, 0), (0.05, 0.62, 0.92))
        for z, w in ((-0.23, 0.36), (0.21, 0.4)):
            shell.box((1.032 * sx, 0.05, z), (0.03, 0.46, w))
            alloy.box((1.05 * sx, 0.05, z + w * 0.36), (0.02, 0.14, 0.03))
        for z in (-0.4, -0.05, 0.38):
            for y in (-0.14, 0.24):
                alloy.rod((1.03 * sx, y, z), (1.055 * sx, y, z), 0.014, 8)
        mark.box((1.05 * sx, -0.22, 0.21), (0.012, 0.045, 0.34))
        alloy.rod((1.13 * sx, 0.36, -0.36), (1.13 * sx, 0.36, 0.36), 0.016)
        for z in (-0.36, 0.36):
            alloy.rod((1.0 * sx, 0.36, z), (1.13 * sx, 0.36, z), 0.016)
        # Floodlight under the bulkhead, aimed at the tank.
        frame.lathe((0.9 * sx, -0.36, 0), (0.93 * sx, -0.52, 0), ((0, 0.05), (0.4, 0.09), (1, 0.1)))
        k.ball(k.lamp, (0.93 * sx, -0.5, 0), 0.055, 12).parent = g
    # Finned radiator in a frame, standing off the chassis.
    for x in (-0.46, 0.46):
        alloy.box((x, 0.58, 0), (0.04, 0.17, 0.96))
    for z in (-0.47, 0.47):
        alloy.box((0, 0.58, z), (0.96, 0.17, 0.03))
    frame.box((0, 0.5, 0), (0.9, 0.02, 0.92))
    for i in range(22):
        alloy.box((0, 0.58, -0.43 + 0.041 * i), (0.88, 0.13, 0.008))
    # Propellant bottles in bands, one pair on each end of the deck.
    for sx in (-1, 1):
        for z in (-0.25, 0.25):
            foil.lathe((0.72 * sx, 0.6, z - 0.2), (0.72 * sx, 0.6, z + 0.2), ((0, 0.03), (0.05, 0.1), (0.16, 0.155), (0.3, 0.17), (0.7, 0.17), (0.84, 0.155), (0.95, 0.1), (1, 0.03)), 28)
            for dz in (-0.09, 0.09):
                alloy.lathe((0.72 * sx, 0.6, z + dz - 0.012), (0.72 * sx, 0.6, z + dz + 0.012), ((0, 0.177), (1, 0.177)), 28)
        rubber.cable(((0.72 * sx, 0.6, 0.46), (0.74 * sx, 0.55, 0.54), (0.8 * sx, 0.4, 0.58), (0.9 * sx, 0.2, 0.52)), 0.014)
    # Thruster quads on short outriggers.
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = Vector((1.12 * sx, 0.42, 0.66 * sz))
            alloy.rod((0.95 * sx, 0.38, 0.52 * sz), c, 0.03)
            shell.box(c, (0.17, 0.17, 0.17))
            for d in ((sx, 0, 0), (0, 1, 0), (0, 0, sz)):
                d = Vector(d)
                frame.lathe(c + d * 0.08, c + d * 0.23, ((0, 0.022), (0.2, 0.022), (0.5, 0.048), (1, 0.066), (1, 0.056), (0.55, 0.036)), 16)
    # Camera head with a hood and two lenses.
    alloy.rod((0.3, 0.42, 0.56), (0.3, 0.86, 0.6), 0.024)
    shell.box((0.3, 0.92, 0.6), (0.24, 0.15, 0.17))
    for z in (0.56, 0.64):
        rubber.rod((0.18, 0.92, z), (0.13, 0.92, z), 0.032)
    rubber.cable(((0.3, 0.86, 0.66), (0.35, 0.7, 0.66), (0.28, 0.5, 0.62), (0.3, 0.36, 0.5)), 0.012)
    alloy.rod((-0.42, 0.42, -0.56), (-0.42, 1.2, -0.56), 0.009, 8)
    # Small marker lamps in housings.
    for m, sx in ((k.red, -1), (k.cyan, 1)):
        frame.rod((0.98 * sx, 0.45, 0.4), (0.98 * sx, 0.5, 0.4), 0.036)
        k.ball(m, (0.98 * sx, 0.505, 0.4), 0.02, 12).parent = g

    # Arms. The pads stand on bare insulation, between the conduits and the grab rail.
    for sx in (-1, 1):
        for sz, a in ((-1, -0.36), (1, 0.72)):
            x = 0.72 * sx
            r = TANK + 0.05
            normal = Vector((0, cos(a), sin(a)))
            foot = Vector((x, r * cos(a) - TANK - 1.5, r * sin(a)))
            wrist = foot + normal * 0.2
            shoulder = Vector((x, -0.3, 0.66 * sz))
            mid = (shoulder + wrist) / 2
            reach = (wrist - shoulder).normalized()
            side = Vector((0, -reach.z, reach.y))
            side = side if side.z * sz > 0 else -side
            elbow = mid + side * 0.46
            for p, rad, w in ((shoulder, 0.12, 0.17), (elbow, 0.1, 0.16), (wrist, 0.065, 0.13)):
                frame.rod(p - Vector((w, 0, 0)), p + Vector((w, 0, 0)), rad, 24)
                for e in (-1, 1):
                    alloy.rod(p + Vector((e * w, 0, 0)), p + Vector((e * (w + 0.018), 0, 0)), rad * 0.62, 16)
            # Upper arm: two side plates around an actuator. Forearm: tapered tube.
            d = elbow - shoulder
            turn = Matrix((Vector((1, 0, 0)), d.normalized(), Vector((1, 0, 0)).cross(d.normalized()))).transposed()
            for e in (-0.085, 0.085):
                shell.box((shoulder + elbow) / 2 + Vector((e, 0, 0)), (0.03, d.length, 0.13), turn)
            alloy.rod(shoulder.lerp(elbow, 0.12), shoulder.lerp(elbow, 0.62), 0.045)
            alloy.rod(shoulder.lerp(elbow, 0.62), shoulder.lerp(elbow, 0.95), 0.024)
            shell.lathe(elbow, wrist, ((0.08, 0.075), (0.2, 0.08), (0.75, 0.055), (0.95, 0.05)), 20)
            alloy.lathe(elbow, wrist, ((0.6, 0.066), (0.66, 0.066)), 20)
            rubber.cable((shoulder + Vector((0.13, 0, 0)), shoulder.lerp(elbow, 0.5) + Vector((0.13, 0, 0)) + side * 0.06, elbow + side * 0.13 + Vector((0.07, 0, 0)), elbow.lerp(wrist, 0.5) + side * 0.1 + Vector((0.03, 0, 0)), wrist + side * 0.05), 0.014)
            # Compliant gripper: plate on a ball joint with four feet.
            flat = Matrix.Rotation(a, 3, "X")
            alloy.rod(wrist, foot + normal * 0.06, 0.035)
            frame.box(foot + normal * 0.045, (0.46, 0.035, 0.3), flat)
            for i in (-1, 1):
                alloy.box(foot + normal * 0.075 + flat @ Vector((0, 0, 0.1 * i)), (0.42, 0.03, 0.025), flat)
                for j in (-1, 1):
                    rubber.rod(foot - normal * 0.05 + flat @ Vector((0.17 * i, 0, 0.1 * j)), foot + normal * 0.03 + flat @ Vector((0.17 * i, 0, 0.1 * j)), 0.05, 16)
    for name, part in b.items():
        part.make(k, "Handler " + name, f[name], g, 0.008 if name in ("shell", "frame") else 0)


def boom(k):
    """Skin on the aft boom: ring frames, longerons and panels, still open near the engine."""
    f = finishes(k)
    pale, dull = paint(k, (0.25, 0.245, 0.23), 0.35, 0.46), paint(k, (0.15, 0.155, 0.16), 0.5, 0.44)
    skins, frame, alloy = (Build(), Build()), Build(), Build()
    rng = random.Random(5)
    first, bay, bays, sides, r = 82.0, 1.72, 16, 16, 2.2
    step = tau / sides
    for i in range(bays + 1):
        x = first + bay * i
        frame.lathe((x - 0.05, 0, 0), (x + 0.05, 0, 0), ((0, r - 0.06), (0, r + 0.09), (1, r + 0.09), (1, r - 0.06)), 64)
        for j in range(32):
            b = tau * (j + 0.5) / 32
            p = Vector((x, (r + 0.09) * cos(b), (r + 0.09) * sin(b)))
            alloy.rod(p, p + Vector((0, 0.025 * cos(b), 0.025 * sin(b))), 0.022, 6)
    for j in range(sides):
        b = step * j
        frame.box((first + bay * bays / 2, (r + 0.02) * cos(b), (r + 0.02) * sin(b)), (bay * bays, 0.07, 0.06), Matrix.Rotation(b, 3, "X"))
    for i in range(bays):
        x = first + bay * (i + 0.5)
        for j in range(sides):
            # Skinning runs aft from the tanks. The last bays wait for their panels.
            if rng.random() < (0.04 if i < 9 else 0.16 if i < 13 else 0.6):
                continue
            b = step * (j + 0.5)
            turn = Matrix.Rotation(b, 3, "X")
            away = Vector((0, cos(b), sin(b)))
            wide = 2 * r * sin(step / 2) - 0.1
            skins[(i // 3 + (j % 8 == 2)) % 2].box(Vector((x, 0, 0)) + away * (r * cos(step / 2) + 0.03), (bay - 0.17, 0.035, wide), turn)
            if rng.random() < 0.14:
                # Access door with a frame, same size and place in its panel every time.
                alloy.box(Vector((x - 0.3, 0, 0)) + away * (r + 0.035), (0.5, 0.03, wide * 0.6), turn)
    # Two service ducts and a cable tray run the full length on saddles.
    end = first + bay * bays
    for b, rad in ((2.62, 0.075), (2.72, 0.05), (3.62, 0.09), (1.5, 0.06), (4.6, 0.075)):
        way = Vector((0, cos(b), sin(b)))
        alloy.rod(Vector((first, 0, 0)) + way * (r + 0.24), Vector((end, 0, 0)) + way * (r + 0.24), rad, 16)
        for i in range(bays + 1):
            frame.box(Vector((first + bay * i, 0, 0)) + way * (r + 0.16), (0.09, 0.2, 2.6 * rad), Matrix.Rotation(b, 3, "X"))
    skins[0].make(k, "Boom skin", pale, bevel=0.012)
    skins[1].make(k, "Boom skin dark", dull, bevel=0.012)
    frame.make(k, "Boom frames", f["frame"])
    alloy.make(k, "Boom fittings", f["alloy"])


def label(k, n, row, x, a, size=0.62):
    """Tank number on its own sewn patch, clear of the rail and conduits. Local angle a."""
    import bmesh

    for o in [o for o in bpy.data.objects if o.name.startswith("Stencil") and o.parent == k.tanks[n]]:
        bpy.data.objects.remove(o)
    f = finishes(k)
    c, turn, r = seat(n), bearing(n) + a, TANK + 0.01
    way = -1 if cos(turn) < 0 else 1

    def wrap(px, py, h):
        b = turn + way * py / TANK
        return Vector((x - way * px, c.y + (r + h) * cos(b), c.z + (r + h) * sin(b)))

    text = f"{n:02d}{row}"
    curve = bpy.data.curves.new("Label", "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y = text, size, "CENTER", "CENTER"
    curve.offset = 0.008
    tmp = k.add(bpy.data.objects.new("Label", curve))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(3):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.06], cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts:
        v.co = wrap(v.co.x, v.co.y, 0.006)
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    ink = k.mat((0.012, 0.012, 0.013))
    ink.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    ink.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    me.materials.append(ink)
    ob = k.add(bpy.data.objects.new("Label " + text, me))
    ob.parent = k.tanks[n]
    w, h, rows = size * 2.5, size * 1.35, 12
    verts = [wrap(sx * w / 2, h * (j / rows - 0.5), 0) for j in range(rows + 1) for sx in (-1, 1)]
    k.mesh("Label patch", verts, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(rows)], f["shell"], k.tanks[n], True)


def crawler(k):
    """Replace the plain lid of the welding crawler with a wire reel, motors and hoses."""
    f = finishes(k)
    g = next(o for o in bpy.data.objects if o.name == "Welder body")
    for o in [o for o in g.children if o.name.startswith("Block")]:
        bpy.data.objects.remove(o)
    r = TANK + 0.09
    shell, frame, alloy, rubber, mark = (Build() for _ in range(5))
    frame.box((0.2, r + 0.14, 0), (0.44, 0.05, 0.62))
    for z in (-0.29, 0.29):
        alloy.box((0.2, r + 0.19, z), (0.5, 0.09, 0.025))
    for z in (-0.21, 0, 0.21):
        frame.rod((-0.03, r + 0.12, z), (-0.09, r + 0.12, z), 0.045, 16)
    # Controller, wire reel on its side stand, drive motor and torch feeder.
    shell.box((0.1, r + 0.25, -0.17), (0.24, 0.18, 0.22))
    alloy.box((0.1, r + 0.345, -0.17), (0.18, 0.012, 0.15))
    mark.box((0.1, r + 0.355, -0.115), (0.18, 0.01, 0.03))
    alloy.lathe((0.02, r + 0.31, 0.13), (0.18, r + 0.31, 0.13), ((0, 0.135), (0.12, 0.135), (0.12, 0.09), (0.88, 0.09), (0.88, 0.135), (1, 0.135)), 32)
    for x in (0, 0.2):
        frame.box((x, r + 0.23, 0.13), (0.02, 0.16, 0.07))
    frame.rod((0.3, r + 0.22, -0.24), (0.3, r + 0.22, 0.02), 0.055, 20)
    shell.box((0.35, r + 0.24, 0.06), (0.14, 0.14, 0.12))
    rubber.cable(((0.18, r + 0.4, 0.13), (0.28, r + 0.42, 0.11), (0.36, r + 0.36, 0.07), (0.38, r + 0.3, 0.06)), 0.01)
    rubber.cable(((0.1, r + 0.3, -0.28), (0.2, r + 0.34, -0.34), (0.34, r + 0.28, -0.3), (0.32, r + 0.22, -0.22)), 0.016)
    rubber.cable(((0.0, r + 0.24, -0.2), (-0.14, r + 0.2, -0.22), (-0.3, r + 0.03, -0.34), (-0.34, r - 0.05, -0.7), (-0.2, r - 0.05, -1.1)), 0.02)
    for name, part, bevel in (("shell", shell, 0.012), ("frame", frame, 0.006), ("alloy", alloy, 0), ("rubber", rubber, 0), ("mark", mark, 0)):
        part.make(k, "Crawler " + name, f[name], g, bevel)
