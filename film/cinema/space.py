"""Exterior shots: suited riggers in the orbital yard and the ship under thrust."""

import random
from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Matrix, Vector

from closeup import Build, boom, crawler, handler, label, paint
from common import Shot, ease
from cut import WAKE_SPEED
from detail import weather
from people import SCALE, SOLE, Rigger
from yard import SADDLES, TANK, Yard, bearing, seat


def spline(points, u):
    """Catmull-Rom through evenly spaced points."""
    pts = [Vector(p) for p in points]
    pts = [2 * pts[0] - pts[1], *pts, 2 * pts[-1] - pts[-2]]
    f = min(max(u, 0), 1) * (len(pts) - 3)
    i = min(int(f), len(pts) - 4)
    t = f - i
    a, b, c, d = pts[i : i + 4]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)


def stance(up, face):
    """Rotation from the rig frame, which stands on Z and faces -Y."""
    z = Vector(up).normalized()
    y = -(Vector(face) - z * Vector(face).dot(z)).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


def footing(n, x, angle, lift=0.0):
    """Point on tank n at a world bearing in degrees, and the outward direction."""
    out = Vector((0, cos(radians(angle)), sin(radians(angle))))
    return seat(n) + Vector((x, 0, 0)) + out * (TANK + lift), out


def rigger():
    """Tank 6 closes on its saddles. The rigger on tank 5 talks it in by hand signals."""
    k = Yard((0.86, -0.42, 0.24))
    k.tug_body = lambda g: handler(k, g)
    k.dock()
    k.neighbours()
    k.cradles({1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12})
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    tank = k.tanks[6]
    carrier = k.group("Tank path", moving=True)
    world = tank.matrix_world.copy()
    tank.parent = carrier
    tank.matrix_parent_inverse.identity()
    tank.matrix_basis = world
    tugs = [k.tug(x, 6)[0] for x in (67.4, 75.2)]
    bot, tip = k.welder(SADDLES[1], 5)
    a5 = bearing(5) + radians(22)
    bot.rotation_euler.x = a5
    n5 = Vector((0, cos(a5), sin(a5)))
    spark = k.arc(1.5, 420, 4, 60)
    weather(k)
    boom(k)
    crawler(k)
    label(k, 6, "B", 67.2, 0.14, 0.42)
    label(k, 5, "B", 69.2, 0.68, 0.5)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.parent and ob.parent.name.startswith("Tug body") and ob in k.moving:
            ob.hide_render = True  # Gas is invisible in vacuum.

    # The sleeve between the tanks is bare metal and flares white in the gap.
    for ob in k.parts["05"].objects:
        if ob.name == "Partner":
            ob.hide_render = True

    leader, second = Rigger(), Rigger()
    plates, tethers = Build(), Build()
    spots = []
    for n, x, angle in ((5, 63.75, 163), (5, 71.0, 152)):
        p, up = footing(n, x, angle, 0.13)
        turn = Matrix.Rotation(radians(angle), 3, "X")
        # Foot restraint clamped to the insulation.
        plates.box(p - up * 0.02, (0.52, 0.035, 0.46), turn)
        for dx in (-0.2, 0.2):
            plates.rod(p + Vector((dx, 0, 0)) - up * 0.2, p + Vector((dx, 0, 0)), 0.022, 12)
        waist = p + up * 1.02
        side = up.cross(Vector((1, 0, 0)))
        # Slack line from the hip to a ring on the insulation.
        anchor = footing(n, x + 1.25, angle + 14, 0.03)[0]
        tethers.cable((waist + Vector((0.17, 0, 0)), waist + Vector((0.55, 0, 0)) + up * 0.12, anchor.lerp(waist, 0.45) + Vector((0.32, 0, 0)), anchor + up * 0.12, anchor), 0.011)
        plates.rod(anchor - up * 0.05, anchor + up * 0.05, 0.035, 14)
        spots.append((p, up))
    plates.make(k, "Foot restraints", k.finish["alloy"], bevel=0.006)
    tethers.make(k, "Tethers", k.finish["mark"])
    down = [Vector((0, -up.z, up.y)) for _, up in spots]  # Along the skin, toward tank 6 from tank 5
    down = [d if d.z < 0 else -d for d in down]
    faces = [Vector((0.55, 0, 0)) + down[0], Vector((-0.5, 0, 0)) + down[1]]
    turns = [stance(up, face) for (_, up), face in zip(spots, faces)]
    p0, up0 = spots[0]

    k.lens(30)
    dof = k.cam.data.dof
    dof.use_dof, dof.aperture_fstop = True, 1.1
    seconds = 7

    def update(t, f):
        out = Vector((0, cos(bearing(6)), sin(bearing(6))))
        carrier.location = out * (0.72 - 0.075 * t)
        for tug in tugs:
            tug.location = seat(6) + carrier.location
        spark(t, f, seat(5) + Vector((SADDLES[1] + tip.x, 0, 0)) + n5 * (TANK + 0.035), n5 - Vector((0.5, 0, 0)), t % 2.3 < 1.9)
        beat = sin(tau * 0.42 * t)
        poses = (
            # One arm beckons the tank closer, the other holds the tether.
            dict(spine=0.14, twist=0.10 + 0.05 * beat, legs=((0.18, 0.34), (0.05, 0.22)),
                 wrists=[(0.20, -0.29 - 0.05 * beat, 0.13 + 0.12 * beat), (-0.16, -0.20, -0.26)],
                 poles=[(1, 0.4, -0.5), (-1, 0.6, -0.2)],
                 aims=[((0.1, -0.7, 0.7 + 0.5 * beat), (-1, 0, 0)), ((0.2, -1, -0.2), (0, 0.2, 1))], curl=0.12),
            dict(spine=0.34 + 0.02 * beat, legs=((0.35, 0.6), (0.25, 0.5)),
                 wrists=[(0.02, -0.34, -0.12 + 0.03 * beat), (-0.02, -0.33, -0.16)],
                 aims=[((-0.2, -1, -0.3), (0, 0.2, 1)), ((0.2, -1, -0.3), (0, 0.2, 1))]),
        )
        for i, (body, (p, up), turn, pose) in enumerate(zip((leader, second), spots, turns, poses)):
            body.act(f, **pose)
            sway = Matrix.Rotation(0.025 * sin(0.9 * t + i), 3, "X")
            height = body.rig.location.z  # Hips above the boots in this pose
            place = turn @ sway
            body.rig.location = p + place @ Vector((0, 0, height))
            body.rig.rotation_euler = place.to_euler()
            for path in ("location", "rotation_euler"):
                body.rig.keyframe_insert(path, frame=f)
        # Past the leader's shoulder, then out to the whole scale of the tank.
        u = 0.8 * ease(t / seconds) + 0.2 * t / seconds
        eye = spline(((60.6, -9.4, 7.7), (58.6, -11.8, 7.2), (56.4, -14.4, 6.3), (54.6, -16.6, 5.4)), u)
        head = p0 + up0 * 1.25
        aim = spline((head + Vector((0.9, 0.0, -0.35)), (65.6, -7.9, 4.5), (67.6, -7.7, 3.0), (68.6, -7.6, 2.7)), u)
        k.look(eye, aim)
        near, far = (head - eye).length, (Vector((66.5, -8, 2)) - eye).length
        dof.focus_distance = near + (far - near) * ease((t - 3.2) / 2.4)
        dof.keyframe_insert("focus_distance", frame=f)

    return k, update, seconds


class Deep(Yard):
    """The finished ship alone between the stars. Its own radiators are the main light."""

    def __init__(self):
        Shot.__init__(self, ambient=0.0025)
        self.cam.data.clip_start, self.cam.data.clip_end = 0.1, 5e6
        self.steel = self.metal((0.33, 0.35, 0.37), 0.42)
        self.dark = self.mat((0.035, 0.04, 0.045))
        self.white = self.mat((0.66, 0.67, 0.66))
        self.orange = self.mat((0.72, 0.16, 0.015))
        self.lamp = self.mat((1, 0.86, 0.66), glow=30)
        self.load()


def ember(m):
    """Glowing faces: hottest at the root by the spine, mottled by the coolant channels."""
    m.use_nodes = True
    t = m.node_tree
    p = t.nodes["Principled BSDF"]
    for name in ("Emission Strength", "Emission Color", "Base Color"):
        for link in list(p.inputs[name].links):
            t.links.remove(link)
    p.inputs["Base Color"].default_value = (0.02, 0.018, 0.017, 1)
    pos = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"], pos.inputs[0])

    def math(op, a, b):
        n = t.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                t.links.new(v, n.inputs[i])
        return n.outputs[0]

    noise = t.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.9, 7
    t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Position"], noise.inputs["Vector"])
    ribs = math("PINGPONG", pos.outputs[0], 0.21)
    reach = math("POWER", math("ADD", math("POWER", pos.outputs[1], 2), math("POWER", pos.outputs[2], 2)), 0.5)
    heat = math("SUBTRACT", 1390, math("MULTIPLY", reach, 47))
    heat = math("ADD", heat, math("MULTIPLY", math("SUBTRACT", noise.outputs["Fac"], 0.5), 260))
    heat = math("SUBTRACT", heat, math("MULTIPLY", math("LESS_THAN", ribs, 0.022), 230))
    # Pushed toward orange from true black-body red, which the film curve turns pink.
    glow = t.nodes.new("ShaderNodeValToRGB")
    glow.color_ramp.elements[0].color = (4.0, 0.34, 0.008, 1)
    glow.color_ramp.elements[1].color = (5.6, 1.15, 0.05, 1)
    t.links.new(math("DIVIDE", math("SUBTRACT", heat, 1000), 330), glow.inputs[0])
    t.links.new(glow.outputs[0], p.inputs["Emission Color"])
    # Dimmer to the lens than to the hull: the film would clip the faces to white otherwise.
    seen = t.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"]
    level = math("SUBTRACT", 1.1, math("MULTIPLY", seen, 0.86))
    t.links.new(math("MULTIPLY", level, math("POWER", math("DIVIDE", heat, 1200), 8)), p.inputs["Emission Strength"])


def sky(k, radius=2e6):
    """Fine star field with a denser, tilted band. Aberration gathers it toward the nose."""
    rng = random.Random(19)
    pole = Vector((0.25, -0.42, 0.87)).normalized()
    groups = ([], [], [])
    for i in range(26000):
        d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
        if i > 6000:
            d = (d - pole * d.dot(pole)).normalized() + pole * rng.gauss(0, 0.13)
            d.normalize()
            # Dust lane along the middle of the band.
            if abs(d.dot(pole) - 0.02 * sin(9 * d.x)) < 0.025 and rng.random() < 0.75:
                continue
        mu, nose = -d.x, Vector((-1, 0, 0))
        side = d - mu * nose
        if side.length < 1e-6:
            continue
        side.normalize()
        mu = (mu + WAKE_SPEED) / (1 + WAKE_SPEED * mu)
        d = mu * nose + max(0, 1 - mu * mu) ** 0.5 * side
        bright = rng.random() ** 9
        groups[rng.choices((0, 1, 2), (5, 3, 2))[0]].append((d, radius * (0.00020 + 0.00075 * bright)))
    for group, rgb in zip(groups, ((0.75, 0.86, 1), (1, 0.95, 0.88), (1, 0.72, 0.48))):
        verts, faces = [], []
        for d, size in group:
            u = d.orthogonal().normalized() * size
            v = d.cross(u)
            i = len(verts)
            verts += [d * radius + q for q in (u, v, -u, -v)]
            faces.append((i, i + 1, i + 2, i + 3))
        k.mesh("Stars", verts, faces, k.mat(rgb, glow=1.6)).visible_shadow = False


def burn():
    """2D. From the glowing radiators along the tanks to the whole ship."""
    k = Deep()
    weather(k)
    faces = {m for o in k.parts["06"].objects if o.type == "MESH" for slot in o.material_slots if (m := slot.material)}
    for m in (m for m in faces if m.name.startswith(("Thermal faces", "Heat rejection"))):
        ember(m)
    sky(k)
    # A faint cold key, as if from a bright star field, and work lamps along the hull.
    k.sun((-0.62, -0.50, 0.60), 1.15, 0.08).data.color = (0.50, 0.68, 1)
    k.sun((0.3, 0.8, 0.25), 0.5, 0.05).data.color = (0.55, 0.70, 1)
    k.spot("Shield key", (-34, -30, 24), (0, 0, 0), 150000, (0.62, 0.76, 1), 34)
    lamps = []
    for x in (19.5, 29.5, 40.3, 51, 61.1, 71.2, 81.6):
        for n in (4.5, 7.5):
            a = radians(30 * n)
            p = Vector((x, 8.25 * cos(a), 8.25 * sin(a)))
            lamps.append((p, p + Vector((0.28, 0, 0)), 0.05))
            data = bpy.data.lights.new("Hull lamp", "POINT")
            data.energy, data.color, data.shadow_soft_size = 130, (1, 0.80, 0.56), 0.06
            k.add(bpy.data.objects.new("Hull lamp", data)).location = p + Vector((0.14, 0.45 * cos(a), 0.45 * sin(a)))
    k.bars("Hull lamps", lamps, k.lamp, sides=10)
    k.lens(24)
    seconds = 8

    def update(t, f):
        u = 0.65 * ease(t / seconds) + 0.35 * t / seconds
        eye = spline(((104, -12.5, 5.0), (87, -13.5, 5.6), (62, -22, 9), (30, -46, 15), (-9, -70, 20)), u)
        aim = spline(((88, -3.5, 1.5), (68, -4, 1.5), (56, -3, 0.5), (51, 0, 0), (45, 0, 0)), u)
        k.look(eye, aim)

    return k, update, seconds
