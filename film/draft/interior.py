"""Interior blocking. +Z points to the bow. Figures face local -Y."""

from math import cos, pi, sin, sqrt
import bpy
from common import Shot, ease, lerp
from cut import ACCEL

HALF = pi / 2


class Set(Shot):
    def __init__(self, medical=False):
        super().__init__(ambient=0.07)
        self.cam.data.clip_start = 0.02
        self.shell = self.mat((0.42, 0.47, 0.49))
        self.ink = self.mat((0.016, 0.031, 0.049))
        self.steel = self.mat((0.09, 0.16, 0.21))
        self.rail = self.mat((1, 0.21, 0.024))
        self.strip = self.mat((0.55, 0.85, 1), glow=4)
        self.warm = self.mat((1, 0.49, 0.16), glow=3)
        self.live = self.mat((0.04, 1, 0.75), glow=3)
        self.suits = [
            self.rail,
            self.mat((0.05, 0.37, 0.5)),
            self.mat((0.78, 0.73, 0.59)),
            self.mat((0.48, 0.12, 0.21)),
        ]
        self.skin = [
            self.mat(c)
            for c in (
                (0.59, 0.32, 0.19),
                (0.38, 0.19, 0.11),
                (0.24, 0.11, 0.07),
                (0.69, 0.42, 0.31),
            )
        ]
        self.sun((-1, -0.5, 1), 2.4, 0.5).data.color = (
            (0.53, 0.8, 1) if medical else (1, 0.74, 0.52)
        )
        self.sun((0.6, 1, 0.6), 3, 0.35).data.color = (0.35, 0.65, 1)

    def group(self, name, xyz, parent=None, moving=False):
        ob = self.add(bpy.data.objects.new(name, None))
        ob.parent, ob.location = parent, xyz
        if moving:
            self.moving.add(ob)
        return ob

    def block(self, parent, m, xyz, dims, radius=0):
        ob = self.box(m, xyz, dims)
        ob.parent = parent
        if radius:
            for v in ob.data.vertices:
                for i in range(3):
                    v.co[i] *= dims[i]
            ob.scale = (1, 1, 1)
            bevel = ob.modifiers.new("Edge", "BEVEL")
            bevel.width, bevel.segments = radius, 3
        return ob

    def oval(self, parent, m, xyz, dims):
        ob = self.ball(m, xyz, 1, 24)
        ob.parent, ob.scale = parent, dims
        return ob

    def rod(self, parent, m, a, b, r):
        ob = self.cone(m, a, b, r, r)
        ob.parent = parent
        return ob

    def backdrop(self, y=2, base=0):
        for i in range(-4, 5):
            x = i * 0.94
            self.block(None, self.steel, (x, y, base + 1.4), (0.94, 0.12, 2.8))
            for z in (0.44, 1.38, 2.32):
                self.block(None, self.shell, (x, y - 0.08, base + z), (0.91, 0.15, 0.91), 0.05)
                self.box(self.ink, (x + 0.28, y - 0.16, base + z + 0.32), (0.19, 0.02, 0.044))
            self.box(self.strip, (x, y - 0.18, base + 2.06), (0.89, 0.04, 0.03))
        self.rod(None, self.rail, (-4, y - 0.24, base + 0.93), (4, y - 0.24, base + 0.93), 0.025)

    def human(self, i, xyz, pose, parent=None):
        """Hip origin. Hinge the seated torso independently of the thighs."""
        seat = pose == "seat"
        hips = self.group("Mara Ilya Jo Lev".split()[i], xyz, parent)
        chest = self.group("Spine", (0, 0, 0), hips, seat)
        head = self.group("Head", (0, 0, 0.68), chest)
        suit, skin = self.suits[i], self.skin[i]
        self.oval(chest, suit, (0, 0, 0.23), (0.208, 0.14, 0.35))
        self.oval(chest, self.ink, (0, 0, 0.01), (0.195, 0.145, 0.093))
        self.block(chest, self.shell, (0.089, -0.124, 0.35), (0.084, 0.02, 0.037))
        self.rod(chest, skin, (0, 0, 0.47), (0, 0, 0.6), 0.064)
        self.oval(head, skin, (0, 0, 0), (0.104, 0.112, 0.14))
        self.oval(head, self.ink, (0, 0.03, 0.046), (0.111, 0.117, 0.116))
        if i == 0:
            self.oval(head, self.ink, (0, 0.134, 0.096), (0.074, 0.067, 0.069))
        self.oval(head, skin, (0, -0.108, -0.012), (0.019, 0.021, 0.028))
        self.oval(head, self.steel, (0, -0.1, -0.057), (0.028, 0.006, 0.004))
        eyes = []
        for side in (-1, 1):
            x = side * 0.038
            eyes.append(self.oval(head, self.ink, (x, -0.102, 0.008), (0.018, 0.006, 0.003)))
            self.oval(head, self.ink, (x, -0.095, 0.041), (0.024, 0.008, 0.004))
            self.oval(head, skin, (side * 0.103, 0, 0), (0.016, 0.028, 0.035))
            x = side * 0.102
            if pose != "reach":
                knee = (x, -0.41, -0.03) if seat else (x, -0.025, -0.42)
                foot = (x, knee[1], -0.42 if seat else -0.81)
                self.rod(hips, self.steel, (x, 0, 0), knee, 0.092)
                self.oval(hips, self.steel, knee, (0.092,) * 3)
                self.rod(hips, self.steel, knee, foot, 0.068)
                self.oval(hips, self.ink, (x, foot[1] - 0.05, foot[2]), (0.075, 0.14, 0.068))
            shoulder = (side * 0.194, 0, 0.426)
            elbow = (side * 0.247, -0.055, 0.15)
            wrist = (side * 0.23, -0.07, -0.105)
            if seat:
                elbow, wrist = (side * 0.246, -0.22, 0.226), (side * 0.22, -0.47, 0.25)
            elif pose == "reach" and side == 1:
                elbow, wrist = (0.29, -0.18, 0.65), (0.29, -0.36, 0.86)
            arm = self.group("Shoulder", shoulder, chest, seat)

            def local(p):
                return tuple(a - b for a, b in zip(p, shoulder))

            shoulder, elbow, wrist = (local(p) for p in (shoulder, elbow, wrist))
            for pt in (shoulder, elbow):
                self.oval(arm, suit, pt, (0.076,) * 3)
            self.rod(arm, suit, shoulder, elbow, 0.074)
            self.rod(arm, suit, elbow, wrist, 0.058)
            self.oval(arm, skin, wrist, (0.049, 0.065, 0.077))
        return hips, chest, head, eyes


def galley(name, fps):
    k = Set()
    k.backdrop()
    for x in (-3.1, 3.1):
        k.box(k.steel, (x, 0, 1.4), (0.25, 4, 2.8))
    k.box(k.steel, (0, 2.15, 1.4), (8, 0.1, 2.8))
    k.box(k.ink, (0, 2.23, 3.3), (9, 0.06, 1.2))
    k.box(k.ink, (0, 0, -0.05), (10, 9, 0.1))
    k.block(None, k.steel, (0, 0, 0.69), (2.47, 1.16, 0.1), 0.048)
    k.box(k.ink, (0, 0, 0.32), (1.3, 0.5, 0.64))
    k.box(k.warm, (0, 0, 2.19), (2.52, 0.24, 0.048))
    seated = []
    for i, (x, side) in enumerate([(-0.61, 1), (0.61, 1), (-0.61, -1), (0.61, -1)]):
        y = 0.83 * side
        k.block(None, k.ink, (x, y, 0.377), (0.53, 0.42, 0.11), 0.05)
        k.block(None, k.steel, (x, y + 0.21 * side, 0.76), (0.54, 0.105, 0.78), 0.05)
        k.box(k.steel, (x, y, 0.18), (0.12, 0.12, 0.36))
        if name != "2c" or i == 0:
            hips, chest, head, eyes = k.human(i, (x, y, 0.52), "seat")
            hips.rotation_euler.z = 0 if side > 0 else pi
            k.moving.update([head, *eyes])
            if name == "2c":
                for eye in eyes:
                    eye.scale.z = 0.012
            seated.append((chest, head, eyes))
        if name == "2c" and i != 0:
            continue
        k.block(None, k.ink, (x, side * 0.33, 0.751), (0.76, 0.42, 0.017), 0.008)
        k.oval(None, k.shell, (x, side * 0.165, 0.79), (0.166, 0.14, 0.067))
        k.oval(None, k.rail, (x, side * 0.165, 0.829), (0.14, 0.12, 0.035))
        k.block(None, k.suits[i], (x + 0.33, side * 0.15, 0.85), (0.12, 0.12, 0.18), 0.034)
    spoon = k.group("Spoon", (0.39, 0.38, 0.823), moving=True)
    k.rod(spoon, k.shell, (0, 0, 0), (-0.09, -0.12, 0), 0.01)
    k.oval(spoon, k.shell, (-0.1, -0.13, 0), (0.033, 0.05, 0.013))
    replay = name == "1e"

    def update(t):
        if name == "2c":
            seated[0][1].rotation_euler.x = 0.25 - 0.5 * ease((t - 1) / 2)
            k.look((-1.7 + 0.22 * t, -1.65, 1.35), (-0.12, 0.6, 1.03))
            spoon.location.z = 0.76
            return "На четверых?" if t < 2 else "На одного."
        for i, (chest, head, eyes) in enumerate(seated):
            drop = ease((t - 2.1 - 0.09 * i) / 1.18)
            chest.rotation_euler.x = 0.05 + 0.91 * drop
            # Hands slide outward as the torso falls onto the table.
            for arm in chest.children:
                if arm.name.startswith("Shoulder"):
                    arm.rotation_euler.x = -1.42 * drop
                    arm.rotation_euler.z = (1 if arm.location.x > 0 else -1) * 0.28 * drop
            head.rotation_euler.x = 0.43 * drop
            head.rotation_euler.z = (-1) ** i * (0.32 + 0.1 * sin(3 * t)) * (1 - drop)
            for eye in eyes:
                eye.scale.z = 0.003 + 0.011 * (1 - drop)
        spoon.location.z = max(0.766, 0.818 - 0.5 * ACCEL * max(0, t - 2.16) ** 2)
        spoon.rotation_euler.x = (
            0.39 - 0.39 * abs(sin((t - 0.60) * pi / 0.43))
            if 0.60 < t < 1.46
            else 0.39 * (1 - ease((t - 2.16) / 0.42))
        )
        if replay:
            k.lens(21)
            k.look((1.7, -1.94, 2.72), (0, 0, 0.68))
            if t > 3.5:
                return "Гамма-вспышка. Все четыре дозиметра зашкалили."
        else:
            k.lens(46)
            k.look(
                (-0.15, -0.33 - 0.11 * t, 1.32), (0.36, 0.38, 0.81 + 0.11 * ease((t - 1.6) / 1.5))
            )

    title, seconds = {"1a": ("Два удара", 5), "1e": ("Камера 03", 8), "2c": ("Камбуз", 5)}[name]
    k.run(name, title, seconds, fps, update)


def rescue(fps):
    k = Set(True)
    k.backdrop(1.35)
    k.box(k.ink, (0, 0, -0.05), (20, 5, 0.1))
    for y in (-0.44, 0.44):
        k.box(k.steel, (0, y, 0), (20, 0.06, 0.02))
    carriers = []
    for i in range(3):
        cart = k.group("Carrier", (0, 0, 0), moving=True)
        carriers.append(cart)
        k.block(cart, k.steel, (0, 0, 0.28), (1.84, 0.66, 0.4), 0.11)
        k.block(cart, k.shell, (0, 0, 0.52), (2.12, 0.77, 0.15), 0.06)
        k.block(cart, k.ink, (0.75, -0.335, 0.28), (0.31, 0.05, 0.13), 0.025)
        k.block(cart, k.live, (0.78, -0.365, 0.28), (0.145, 0.016, 0.032))
        for x in (-0.62, 0.62):
            k.oval(cart, k.ink, (x, -0.31, 0.15), (0.15, 0.062, 0.15))
            k.oval(cart, k.shell, (x, -0.367, 0.15), (0.087, 0.017, 0.087))
            k.rod(cart, k.rail, (x, -0.35, 0.59), (x, -0.35, 0.84), 0.023)
        k.rod(cart, k.rail, (-0.62, -0.35, 0.84), (0.62, -0.35, 0.84), 0.023)
        patient = k.human(i, (0, 0, 0.74), "rest", cart)[0]
        patient.rotation_euler = (-HALF, 0, -HALF)
        for x in (-0.29, 0.23):
            k.block(cart, k.ink, (x, 0, 0.89), (0.08, 0.66, 0.024))
            for y in (-0.32, 0.32):
                k.block(cart, k.ink, (x, y, 0.73), (0.08, 0.025, 0.32))

    def update(t):
        k.look((-1.4 + t * 0.55, -2.72, 0.59), (0, 0, 0.57))
        for i, cart in enumerate(carriers):
            cart.location.x = 1.18 * t - 0.43 - i * 2.85

    k.run("1b", "Транспортировка", 5, fps, update)


def ward(name, fps):
    k = Set(True)
    k.backdrop(1.8)
    k.box(k.ink, (0, 0, -0.05), (10, 8, 0.1))
    pumps = []
    for i, (x, z) in enumerate([(-1.28, 0.53), (1.28, 0.53), (-1.28, 1.69), (1.28, 1.69)]):
        k.block(None, k.steel, (x, 0, z - 0.12), (2.24, 0.98, 0.21), 0.06)
        k.block(None, k.shell, (x, 0, z), (2.18, 0.94, 0.10), 0.042)
        body, chest, head, eyes = k.human(i, (x, 0, z + 0.2), "rest")
        body.rotation_euler = (-HALF, 0, HALF if x < 0 else -HALF)
        k.moving.add(chest)
        sign = 1 if x > 0 else -1
        k.block(None, k.shell, (x - sign * 0.29, 0, z + 0.18), (1.43, 0.79, 0.37), 0.143)
        k.box(k.strip, (x, -0.495, z - 0.1), (2.03, 0.02, 0.022))
        k.block(None, k.ink, (x + sign * 0.91, -0.47, z + 0.22), (0.34, 0.16, 0.41), 0.035)
        bar = k.box(k.live, (x + sign * 0.91, -0.555, z + 0.22), (0.23, 0.014, 0.04))
        k.moving.add(bar)
        pumps.append((bar, chest))
        if i == 0:
            mara, gaze = head, eyes
            k.moving.update([head, *eyes])
    for side in (-1, 1):
        k.box(k.steel, (side * 2.49, 0, 1.38), (0.16, 1.2, 2.76))
    k.box(k.ink, (0, 0, 1.38), (0.29, 1.2, 2.76))
    k.box(k.warm, (0, -0.62, 1.4), (0.033, 0.02, 2.48))

    def update(t):
        for i, (bar, chest) in enumerate(pumps):
            bar.scale.x = 0.13 + 0.1 * sin(t * 5 + i)
            chest.location.y = -0.006 * sin(t * 2 + i)
        if name == "1c":
            k.look((0, -7.6 + 0.22 * t, 1.52), (0, 0, 1.32))
            return ""
        k.lens(47)
        k.look((-1.94, -0.39, 1.34), (-1.93, 0, 0.76))
        mara.rotation_euler.z = -0.62 * ease((t - 1.6) / 1.9)
        for eye in gaze:
            eye.scale.z = 0.003 + 0.012 * ease((t - 0.82) / 0.28) * (
                1 - ease((t - 1.5) / 0.18) + ease((t - 1.8) / 0.25)
            )
        return "Покажи." if t > 3 else ""

    k.run(name, "Палата" if name == "1c" else "Мара", 6 if name == "1c" else 5, fps, update)


def drawer(fps):
    k = Set()
    k.backdrop(0.7)
    k.box(k.steel, (0, 0, -0.05), (7, 7, 0.1))
    drawer = k.group("Emergency rations", (0, 0, 0.9), moving=True)
    k.block(drawer, k.steel, (0, 0, 0), (0.85, 0.62, 0.04))
    k.block(drawer, k.shell, (0, -0.32, 0.12), (0.87, 0.04, 0.29), 0.016)
    k.rod(drawer, k.rail, (-0.26, -0.39, 0.14), (0.26, -0.39, 0.14), 0.025)
    for x in (-0.29, 0, 0.29):
        for y in (-0.14, 0.1):
            pack = k.group("Ration", (x, y, 0.12), drawer)
            k.block(pack, k.rail, (0, 0, 0), (0.231, 0.12, 0.18), 0.03)
            k.block(pack, k.shell, (0, 0, 0.019), (0.078, 0.126, 0.154))
            k.oval(pack, k.ink, (0, 0, 0.1), (0.029, 0.029, 0.016))
    k.moving.add(pack)
    grip = k.group("Hand", (0, 0, 0), pack, True)
    k.oval(grip, k.skin[0], (0.108, 0, 0.04), (0.048, 0.076, 0.076))
    k.rod(grip, k.rail, (0.124, -0.04, 0.046), (0.39, -0.59, 0.33), 0.067)
    for i in range(4):
        k.oval(grip, k.skin[0], (0.067, -0.069, -0.012 + 0.026 * i), (0.051, 0.017, 0.015))

    def update(t):
        drawer.location.y = 0.13 - 0.61 * ease(t / 1.6)
        grip.location.x = 0.78 * (1 - ease((t - 1.18) / 0.82))
        pack.location.z = 0.12 + 1.1 * ease((t - 2) / 2)
        k.look((0, -1.72, 1.96), (0, -0.29, 1.03))
        return "Я помню, куда ты их спрятал."

    k.run("2a", "Тайник", 4, fps, update)


def jump(fps):
    k = Set()
    for floor in range(4):
        z = floor * 3
        k.backdrop(1.18, z)
        for side in (-1, 1):
            k.box(k.steel, (side * 1.93, 0, z - 0.1), (2.44, 2, 0.2))
            k.box(k.warm, (side * 1.93, -1, z - 0.1), (2.36, 0.02, 0.032))
            k.box(k.ink, (side * 2.08, 0.33, z + 1.4), (1.1, 0.61, 2.8))
            k.box(k.strip, (side * 1.58, 0, z + 1.4), (0.019, 0.06, 2.5))
        sign = bpy.data.curves.new("Landing", "FONT")
        sign.body, sign.size = f"D{6-floor}", 0.48
        sign.materials.append(k.shell)
        ob = k.add(bpy.data.objects.new(sign.body, sign))
        ob.rotation_euler.x = HALF
        ob.location = (-2.38, -0.01, z + 1.1)
    k.box(k.ink, (0, 0, -0.1), (1.42, 2, 0.2))
    for x in (-0.32, 0.32):
        k.rod(None, k.rail, (x, 0.36, 0), (x, 0.36, 12), 0.036)
    for n in range(40):
        k.rod(None, k.steel, (-0.32, 0.36, n * 0.3), (0.32, 0.36, n * 0.3), 0.019)
    body, torso, head, eyes = k.human(0, (0, 0, 0.88), "reach")
    for eye in eyes:
        eye.scale.z = 0.013
    hand = next(ob for ob in torso.children if ob.name.startswith("Shoulder") and ob.location.x > 0)
    k.moving.update([body, torso, head, hand])
    legs = []
    for side in (-1, 1):
        hip = k.group("Hip", (side * 0.102, 0, 0), body, True)
        knee = k.group("Knee", (0, 0, -0.405), hip, True)
        ankle = k.group("Ankle", (0, 0, -0.405), knee, True)
        k.rod(hip, k.steel, (0, 0, 0), (0, 0, -0.405), 0.092)
        k.oval(knee, k.steel, (0, 0, 0), (0.092,) * 3)
        k.rod(knee, k.steel, (0, 0, 0), (0, 0, -0.405), 0.068)
        k.oval(ankle, k.ink, (0, -0.05, 0), (0.075, 0.14, 0.068))
        legs.append((hip, knee, ankle))
    body.rotation_euler.z = pi
    k.block(body, k.rail, (-0.23, -0.07, -0.16), (0.201, 0.11, 0.156), 0.025)
    k.block(body, k.shell, (-0.23, -0.07, -0.16), (0.065, 0.114, 0.161))
    flight = sqrt(18 / ACCEL)

    def update(t):
        elapsed = min(flight, max(0, t - 0.85))
        height = ACCEL * elapsed * (flight - 0.5 * elapsed)
        # Two equal links keep the soles on the floor during the crouch.
        bend = 0.79 * ease(t / 0.55) * (1 - ease((t - 0.55) / 0.30))
        arc = sin(pi * elapsed / flight)
        catch = ease((elapsed - flight + 0.9) / 0.9)
        for i, (hip, knee, ankle) in enumerate(legs):
            hip.rotation_euler.x = -bend + (0.17 - 0.62 * i) * arc - 0.32 * i * catch
            knee.rotation_euler.x = 2 * bend + (0.34 + 0.65 * i) * arc + 0.57 * i * catch
            ankle.rotation_euler.x = -bend - 0.31 * arc
        body.location = (0, -0.13 * (1 - catch), 0.88 + height - 0.81 * (1 - cos(bend)))
        torso.rotation_euler.x = 0.36 * bend - 0.12 * arc
        head.rotation_euler.x = -0.45 * (1 - catch)
        hand.rotation_euler.x = -0.33 * bend - 0.48 * arc
        # Track the jump with slight lag, then settle on the rail.
        aim = 1.05 + height - 0.45 * sin(pi * elapsed / flight)
        k.look((2.3 - 0.59 * t, -5.55, aim + 0.55), (0, 0, aim))

    k.run("2b", "Три палубы", 6, fps, update)
