"""Orion opening. Run from make.py or Blender with -- FPS SHOT [SHOT ...]."""

import sys
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Shot, Vector, bpy, ease, escape, lerp
from cut import ACCEL, BURN_YEARS, COAST_YEARS, MISSION, TARGET, WAKE_SPEED
from interior import drawer, galley, jump, rescue, ward

FPS = 12


def s2d():
    k = Shot(ambient=0.024)
    root, parts, info = k.ship()
    parts["radiators"].data.materials[0] = k.mat((1, 0.079, 0.009), glow=1.18)
    k.sun((-0.1, -0.5, 0.9), 1.65, 0.2).data.color = (0.46, 0.67, 1)
    k.stars(beta=WAKE_SPEED, count=9500)
    mid = info["length_m"] * 0.5
    k.lens(29)

    def update(t):
        u = ease(t / 8)
        k.look(lerp((99, -19, 7), (27, -134, 26), u), lerp((86, 0, 3), (mid, 0, 0), u))

    k.run("2d", "Разгон", 8, FPS, update)


def s2e():
    """Side camera. A great circle bends as the velocity changes, lens fixed."""
    from random import Random
    from math import atanh, tanh

    rng = Random(31)
    k = Shot()
    k.lens(15)
    k.look((0, 0, 0), (0, 1, 0))
    # Forward is -X. Project onto a fixed plane at y=100 after aberration.
    # x'/y' = gamma * (x - beta) / y, z'/y' = z / y for a unit sightline.
    stars = []
    for i in range(15900):
        x = rng.uniform(-1.35, 3.3)
        z = rng.uniform(-0.54, 0.54) if i < 3900 else rng.gauss(0.25 - 0.083 * x, 0.041)
        if i >= 3900 and abs(z - 0.25 + 0.083 * x) < 0.012:
            continue
        stars.append((x, z, 0.054 + 0.118 * rng.random() ** 8))
    stars.extend([(-0.13, -0.11, 0.39), (0, -0.13, 0.26), (0.045, -0.08, 0.2)])

    def field(beta):
        for x, z, r in stars:
            p = 100 * (x - beta * sqrt(1 + x * x + z * z)) / sqrt(1 - beta * beta)
            for dx, dz in ((r, 0), (0, r), (-r, 0), (0, -r)):
                yield (p + dx, 100, 100 * z + dz)

    mesh = bpy.data.meshes.new("Optical sky")
    mesh.from_pydata(
        list(field(0)), [], [tuple(range(i, i + 4)) for i in range(0, 4 * len(stars), 4)]
    )
    mesh.materials.append(k.mat((0.55, 0.78, 1), glow=2.2))
    sky = k.add(bpy.data.objects.new("Camera 08", mesh))
    sky.shape_key_add(name="Departure")
    # Sample rapidity at equal proper time intervals, then hold the current sky.
    for j in range(1, 11):
        key = sky.shape_key_add(name=f"Epoch {j}")
        beta = tanh(atanh(WAKE_SPEED) * j / 10)
        key.data.foreach_set("co", [v for point in field(beta) for v in point])
        for step in (j - 1, j, j + 1):
            key.value = float(step == j)
            key.keyframe_insert("value", frame=1 + round(FPS * (1.5 + 0.5 * step)))
            if j == step == 10:
                break

    def update(t):
        return "Покажи с самого старта." if t < 1.6 else ""

    k.run("2e", "Бортовая оптика", 9, FPS, update)


def s3a():
    k = Shot(ambient=0.095)
    root, parts, info = k.ship()
    for name, ob in parts.items():
        ob.hide_render = ob.hide_viewport = name != "shield"
    root.rotation_euler.y = pi / 2  # Flight face up
    r = info["shield_diameter_m"] / 2
    root.location.z = 1.5
    floor, steel, dark = k.mat((0.08, 0.13, 0.19)), k.mat(0.4), k.mat((1, 0.26, 0.03))
    k.box(floor, (0, 20, -0.05), (240, 100, 0.1))
    k.box(k.mat((0.24, 0.34, 0.44)), (0, 34, 14), (240, 0.4, 28))
    for x in range(-96, 97, 12):
        k.box(steel, (x, 33, 12), (0.8, 1, 24))
    k.box(dark, (0, 4, 17), (90, 1.6, 1.8))
    k.box(dark, (3, 4, 14.5), (0.15, 0.15, 5))
    for i in range(8):
        a = tau * i / 8
        k.box(steel, (0.7 * r * cos(a), 0.7 * r * sin(a), 0.6), (0.4, 0.4, 1.2))
    for x, y in [(-r - 2, -3), (-r - 1, -4.2), (r + 2.5, 1), (4, -r - 2), (15, 12)]:
        k.person((x, y, 0), m=dark)
    k.sun((-0.4, -0.5, 1), 3, 0.3).data.color = (1, 0.76, 0.54)
    band = k.mat((0.5, 0.73, 1), glow=3)
    for x in range(-48, 49, 4):
        k.box(band, (x, 32, 7), (0.25, 0.4, 12))
    for y in (-10, 10):
        k.box(dark, (0, y, 0.01), (60, 0.17, 0.02))
    k.lens(28)

    def update(t):
        u = ease(t / 10)
        k.look(lerp((-17, -25, 17), (-8, -25, 5.5), u), (0, 0, 2.6))
        if t < 5:
            return "Пока мы строили один цех, ИИ успевал спроектировать ещё тысячу."
        return "Он добился, чтобы на такие стройки шла десятая часть мирового ВВП."

    k.run("3a", "Земля", 11, FPS, update)


def s3b():
    """A factory tracer passes the same storage cell on the bench and in simulation."""
    k = Shot(0.055)
    dark, cold = k.mat((0.055, 0.11, 0.16)), k.mat((0.08, 0.7, 0.97), glow=2)
    k.sun((-1, -0.6, 1), 3, 0.3)
    k.box(dark, (0, 0, -0.1), (12, 12, 0.2))
    k.box(dark, (0, 3, 1.5), (12, 0.1, 4))
    metal = k.mat((0.66, 0.47, 0.29))
    for i in range(11):
        x = (i - 5) * 0.27
        k.box(dark, (x, 0, 0.3), (0.15, 1, 0.6))
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.59, minor_radius=0.115, location=(x, 0, 0.92), rotation=(0, pi / 2, 0)
        )
        bpy.context.object.data.materials.append(metal)
        k.box(cold, (x, 2.9, 1.2), (0.016, 0.04, 2.4))
    k.cone(k.mat(0.42), (-1.6, 0, 0.92), (1.6, 0, 0.92), 0.4, 0.4)
    probe = k.box(cold, (0, -0.8, 0.95), (0.019, 0.035, 1.8))
    k.moving.add(probe)

    def update(t):
        u = ease(t / 11)
        probe.location.x = -1.6 + 3.2 * u
        k.look(lerp((-2.9, -0.55, 1.23), (1.2, -4.1, 1.96), u), (0, 0, 0.92))
        if t < 3.7:
            return "Мы научились хранить антиматерию годами."
        if t < 7.5:
            return "Обмотки оставались сверхпроводящими при комнатной температуре."
        return "Квантовый компьютер предсказал место трещины до миллиметра."

    k.run("3b", "Испытательный стенд", 12, FPS, update)


def s3c():
    from interior import Set

    k = Set()
    k.backdrop(1.5)
    k.box(k.steel, (0, 0, -0.05), (20, 10, 0.1))
    crew = []
    for i in range(4):
        body, chest, head, eyes = k.human(i, ((i - 1.5) * 0.72, 0, 0.88), "stand")
        crew.append(head)
        k.moving.add(head)
        for eye in eyes:
            eye.scale.z = 0.012

    def update(t):
        u = ease(t / 11)
        k.look(
            lerp((-1.4, -1.29, 1.53), (0.21, -4.55, 1.25), u),
            lerp((-1.06, 0, 1.48), (0, 0, 1.14), u),
        )
        for i, head in enumerate(crew):
            head.rotation_euler.z = (-1) ** i * 0.43 * ease((t - 2 * i - 1) / 2)
        if t < 4:
            return "Из миллионов добровольцев ИИ оставил самых упорных."
        if t < 8:
            return "Разделил по тому, как у нас устроен мозг. И по характеру."
        return "А потом вытянул по одному имени вслепую."

    k.run("3c", "Жребий", 12, FPS, update)


def s3d():
    """Track past the four repair cartridges to the weekly injector."""
    from interior import Set

    k = Set(True)
    k.box(k.steel, (0, 0, -0.02), (4, 3, 0.04))
    for j, suit in enumerate(k.suits):
        x = j * 0.096 - 0.29
        k.block(None, k.ink, (x, 0, 0.015), (0.09, 0.32, 0.03), 0.01)
        k.rod(None, k.shell, (x, -0.09, 0.058), (x, 0.09, 0.058), 0.032)
        for side in (-1, 1):
            k.rod(None, suit, (x, 0.088 * side, 0.058), (x, 0.129 * side, 0.058), 0.037)
            k.oval(None, suit, (x, 0.129 * side, 0.058), (0.037, 0.006, 0.037))
        for tick in range(7):
            k.box(
                k.steel, (x, 0.02 * tick - 0.06, 0.09), (0.014 if tick % 2 else 0.025, 0.002, 0.001)
            )
    k.block(None, k.shell, (0.215, 0, 0.049), (0.262, 0.32, 0.098), 0.023)
    k.block(None, k.ink, (0.215, 0, 0.099), (0.22, 0.207, 0.012), 0.006)
    for n in range(7):
        k.box(
            k.live if n < 6 else k.warm, (0.128 + 0.029 * n, -0.057, 0.107), (0.022, 0.013, 0.002)
        )
    pen = k.group("Injector", (0.215, 0.035, 0.128), moving=True)
    k.rod(pen, k.shell, (-0.09, 0, 0), (0.07, 0, 0), 0.022)
    k.rod(pen, k.rail, (0.07, 0, 0), (0.098, 0, 0), 0.022)
    k.oval(pen, k.rail, (0.098, 0, 0), (0.004, 0.022, 0.022))
    k.lens(47)

    def update(t):
        u = ease((t - 1.6) / 4.3)
        pen.location.z = 0.128 + 0.045 * ease((t - 5) / 1.8)
        k.look((-0.31 + u * 0.54, -0.32, 0.51), (-0.19 + u * 0.4, 0, 0.085))
        if t < 4:
            return "Клеточная терапия восстанавливает ткани после облучения."
        return "А это раз в неделю. Чтобы не терять мышцы и кости."

    k.run("3d", "Аптечка", 8, FPS, update)


def s3e():
    k = Shot()
    root, parts, info = k.ship()
    earth = k.earth((-0.5, -0.7, 0.6))
    earth.location = Vector((0.1, 0.4, -0.9)).normalized() * 6791
    earth.rotation_euler = (radians(70), 0, radians(-100))
    k.sun((-0.5, -0.7, 0.6))
    # Part, seconds of arrival, direction it comes from.
    order = [
        ("frame", 0, (0, 0, 0)),
        ("systems", 1.4, (0, 0, 60)),
        ("habitat", 2.2, (-20, 0, 60)),
        ("tanks_a", 3.2, (0, -50, 40)),
        ("tanks_b", 4.0, (0, -50, 40)),
        ("drive", 4.8, (80, 0, 0)),
        ("radiators", 5.4, (70, 0, 30)),
        ("brake", 6.0, (-40, 0, 40)),
        ("shield", 6.9, (-70, 0, 0)),
    ]
    k.moving = {parts[n] for n, _, _ in order}
    mid = info["length_m"] / 2

    def update(t):
        for name, arrive, offset in order:
            left = 1 - ease((t - arrive + 1.6) / 1.6)
            parts[name].location = Vector(offset) * left * 1.6
            # Parked parts wait behind the camera until their turn.
            if left == 1 and arrive:
                parts[name].location = (0, -9000, 0)
        u = ease(t / 11)
        k.look(lerp((-25, -125, 40), (5, -118, 22), u), (mid, 0, 0))
        if t < 4:
            return "Секции собрали на Земле. На орбите мы их состыковали."
        if t < 8:
            distance = f"{MISSION['distance_ly']:.2f}".replace(".", ",")
            return f"{TARGET}. До неё {distance} светового года."
        return f"На борту пройдёт {2*BURN_YEARS+COAST_YEARS:.0f} лет. В один конец."

    k.run("3e", "Сборка", 12, FPS, update)


def s4a():
    from interior import Set

    k = Set(True)
    k.backdrop(1.63)
    k.box(k.ink, (0, 0, -0.07), (9, 8, 0.14))
    for z in (0.53, 1.69):
        k.block(None, k.steel, (0, 0.38, z - 0.12), (2.24, 0.98, 0.21), 0.06)
        k.block(None, k.shell, (0, 0.38, z), (2.18, 0.94, 0.10), 0.042)
        body = k.human(1 if z < 1 else 3, (0, 0.38, z + 0.2), "rest")[0]
        body.rotation_euler = (-pi / 2, 0, -pi / 2)
        k.block(None, k.shell, (-0.29, 0.38, z + 0.18), (1.43, 0.79, 0.37), 0.143)
        k.box(k.strip, (0, -0.115, z - 0.1), (2.03, 0.02, 0.022))
        k.rod(None, k.rail, (-1, -0.13, z + 0.24), (1, -0.13, z + 0.24), 0.019)
    seat = (-0.39, -0.79, 0.54)
    body, chest, head, eyes = k.human(0, seat, "seat")
    body.rotation_euler.z = 2.25
    k.block(None, k.steel, (-0.39, -0.79, 0.21), (0.51, 0.49, 0.42), 0.07)
    for eye in eyes:
        eye.scale.z = 0.013
    k.moving.add(head)
    tablet = k.group("Player", (0, -0.47, 0.24), chest, True)
    k.block(tablet, k.ink, (0, 0, 0), (0.411, 0.032, 0.246), 0.015)
    k.block(tablet, k.strip, (0, 0.018, 0), (0.38, 0.005, 0.21))
    k.lens(37)

    def update(t):
        u = ease((t - 1.6) / 2)
        head.rotation_euler.x = 0.53 - 0.28 * u
        head.rotation_euler.z = -0.13 - 0.14 * u
        tablet.rotation_euler.x = 0.73 - 0.53 * u
        k.look((1.44 - 0.15 * t, -2.35, 1.38), (0.1, -0.18, 0.92))
        return "Илья, помнишь, кто нас провожал?" if t > 1.6 else ""

    k.run("4a", "У койки", 5, FPS, update)


def s4b():
    k = Shot()
    root, parts, info = k.ship()
    earth = k.earth((-0.55, -0.6, 0.55))
    earth.location = Vector((0.25, 0.55, -0.8)).normalized() * 6791
    earth.rotation_euler = (radians(70), 0, radians(-100))
    k.sun((-0.55, -0.6, 0.55))
    aft = info["parts"]["drive"]["max"][0]
    plume = k.plume((aft, 0, 0), (1, 0, 0), 60, 0.12, root)
    k.moving = {root, plume}
    k.lens(28)
    k.look((-20, -116, 22), (54, 0, -2))

    def update(t):
        burn = max(0, t - 1.5)
        root.location.x = -0.5 * ACCEL * burn**2
        plume.scale = (1, 1, max(0.001, ease(burn / 0.8)))

    k.run("4b", "Первый разгон", 8, FPS, update)


def s4c():
    from interior import Set

    k = Set()
    root, parts, info = k.ship()
    k.stars(count=5800)
    drones = []
    for side in (-1, 1):
        drone = k.group("Scout", (-16, side * 13, 0), moving=True)
        drones.append(drone)
        k.block(drone, k.shell, (0, 0, 0), (1.46, 0.93, 0.95), 0.16)
        k.rod(drone, k.steel, (-1, 0, 0), (-0.65, 0, 0), 0.38)
        k.oval(drone, k.ink, (-1, 0, 0), (0.11, 0.36, 0.36))
        k.oval(drone, k.live, (-1.1, 0, 0), (0.033, 0.12, 0.12))
        for z in (-0.84, 0.84):
            k.block(drone, k.rail, (0, 0, z), (0.16, 0.15, 1.14))
            k.rod(drone, k.ink, (-0.48, 0, z * 1.52), (0.59, 0, z * 1.52), 0.21)
            k.oval(drone, k.strip, (-0.48, 0, z * 1.52), (0.035, 0.15, 0.15))

    def update(t):
        u = ease(t / 7)
        for i, drone in enumerate(drones):
            drone.location.x = -16 - 9 * u
            drone.rotation_euler.z = (1 - 2 * i) * 0.44 * u
        k.look(lerp((-21, -15.6, 1.4), (-52, -19, 8), u), lerp((-15, -13, 0), (0, 1, 0), u))
        return "Два разведчика впереди. У каждого своя половина неба."

    k.lens(25)
    k.run("4c", "Сопровождение", 7, FPS, update)


def s4d():
    from random import Random

    from mathutils.bvhtree import BVHTree

    k = Shot(0.035)
    k.stars(count=6400)
    k.sun((-0.7, -0.46, 1), 3.8, 0.15)
    rng = Random(101)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.44)
    rock = bpy.context.object
    for v in rock.data.vertices:
        v.co *= rng.uniform(0.86, 1.1)
        v.co.x *= 1.39
    rock.data.materials.append(k.mat((0.37, 0.27, 0.19)))
    surface = BVHTree.FromPolygons(
        [v.co for v in rock.data.vertices], [p.vertices[:] for p in rock.data.polygons]
    )
    source = Vector((-1.1, -0.9, -2.2))
    flash = k.mat((0.39, 0.82, 1), glow=9)
    spot = k.ball(flash, (0, 0, 0), 0.079, 12)
    jet = k.cone(flash, (0, 0, 0), (0, 0, 1), 0.025, 0.003)
    k.moving.update([rock, spot, jet])
    spray = []
    for _ in range(41):
        fleck = k.ball(k.mat((1, 0.49, 0.17), glow=3), (0, 0, 0), 0.012, 8)
        spray.append((fleck, Vector((rng.uniform(-1, 1), -0.8, rng.uniform(-3.2, -1)))))
        k.moving.add(fleck)
    k.lens(44)
    k.look((0, -5.8, 0), (0, 0, 0))

    def update(t):
        dt = max(0, t - 3)
        rock.location = (-1.57 + 0.42 * t, 0, -0.19 + 0.07 * t + dt * 0.23)
        rock.rotation_euler = (0.26 * t, 0.49 * t, 0.07 * t)
        # Aim through the centre. Terminate each pulse on the rotating near face.
        rotation = rock.rotation_euler.to_matrix()
        origin = rotation.transposed() @ (source - rock.location)
        hit, _, _, _ = surface.ray_cast(origin, -origin)
        p = rock.location + rotation @ hit
        spot.location = p
        jet.location = (p + source) / 2
        axis = p - jet.location
        jet.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
        on = any(0 <= dt - start < 0.14 for start in (0, 0.31, 0.62)) and t >= 3
        jet.scale = (1, 1, 2 * axis.length) if on else (0,) * 3
        spot.scale = (1,) * 3 if on else (0,) * 3
        for fleck, velocity in spray:
            fleck.location = p + velocity * dt
            fleck.scale = (1 - ease(dt / 1.26),) * 3 if dt else (0,) * 3
        return (
            "Метеороид. Оба видят. Идёт наперерез."
            if t < 3
            else "Лазер испарил тонкий слой. Этого хватило, чтобы камень ушёл."
        )

    k.run("4d", "Перехват", 7, FPS, update)


def s4e():
    k = Shot()
    root, parts, info = k.ship()
    earth = k.earth((-0.3, -0.8, 0.5))
    earth.rotation_euler = (radians(70), 0, radians(-100))
    k.stars()
    k.sun((-0.3, -0.8, 0.5))
    aft = info["parts"]["drive"]["max"][0]
    k.plume((aft, 0, 0), (1, 0, 0), 60, 0.12, root)
    path = escape()
    moon = next(row for row in path if row[1] >= 384_400)
    k.moving = {earth}
    k.lens(26)
    behind = Vector((1, 0.04, 0.04)).normalized()

    def update(t):
        now = moon[0] * min(1, t / 8.5) ** 1.6
        row = path[min(len(path) - 1, round(now / 2))]
        earth.location = behind * row[1]
        u = ease(t / 9)
        k.look(lerp((-55, -50, 20), (-62, -42, 14), u), (45, 8, -2))
        return f"До Земли  {row[1]:,.0f} км".replace(",", " ")

    k.run("4e", "Отход", 9, FPS, update)


def s4f():
    k = Shot(ambient=0.10)
    k.stars(count=900)
    au, km = 10.0, 1.495978707e8
    planets = [  # Name, AU, days, starting angle. Alignment is illustrative.
        ("Меркурий", 0.387, 88, 40),
        ("Венера", 0.723, 225, 200),
        ("Земля", 1, 365, 300),
        ("Марс", 1.524, 687, 95),
        ("Юпитер", 5.2, 4333, 20),
        ("Сатурн", 9.58, 10759, 150),
        ("Уран", 19.2, 30687, 250),
        ("Нептун", 30.07, 60190, 60),
    ]
    ship = k.ball(k.mat((1, 0.27, 0.02), glow=5), (0, 0, 0), 1, 16)
    k.labels["ORION"] = ship  # First, so it wins when labels crowd.
    k.labels["Солнце"] = k.ball(k.mat(0, glow=6), (0, 0, 0), 0.9)
    light = bpy.data.lights.new("Солнце", "SUN")
    light.energy = 2
    k.add(bpy.data.objects.new("Fill", light))
    ring_mat = k.mat(0, glow=0.22)
    bodies = {}
    for name, a, period, angle in planets:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=a * au,
            minor_radius=a * au * 0.0016,
            major_segments=256,
            minor_segments=6,
        )
        bpy.context.object.data.materials.append(ring_mat)
        ob = k.ball(k.mat(0.7, glow=0.5), (0, 0, 0), a * au * 0.013 + 0.06, 24)
        bodies[name] = (ob, a, period, angle)
        k.labels[name] = ob

    def place(name, days):
        ob, a, period, angle = bodies[name]
        w = radians(angle) + tau * days / period
        ob.location = (a * au * cos(w), a * au * sin(w), 0)

    place("Земля", 0)
    origin = bodies["Земля"][0].location.copy()
    # Alpha Centauri A. Ecliptic J2000 direction.
    lon, lat = radians(239.5), radians(-42.6)
    heading = Vector((cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)))
    trail = k.cone(k.mat((1, 0.29, 0.02), glow=2.5), (0, 0, 0), (0, 0, 1), 1, 1)
    for v in trail.data.vertices:
        v.co.z += 0.5
    trail.location = origin
    trail.rotation_euler = heading.to_track_quat("Z", "Y").to_euler()
    k.moving = {ship, trail, *(b[0] for b in bodies.values())}
    k.lens(32)

    def update(t):
        days = 36 * min(1, t / 11)
        metres = 0.5 * ACCEL * (days * 86400) ** 2
        flown = metres / 1000 / km
        for name in bodies:
            place(name, days)
        ship.location = origin + heading * flown * au
        view = 3.2 + 1.35 * flown  # AU across the subject
        ship.scale = (view * 0.045,) * 3
        trail.scale = (view * 0.012, view * 0.012, max(0.001, flown * au))
        aim = heading * flown * au * 0.42
        swing = radians(-20 + 14 * t / 12)
        eye = Vector((cos(swing), sin(swing), 0.42)).normalized() * view * au * 1.35
        k.look(aim + eye, aim)
        if t < 5:
            return "За Луной мы отпустили обоих."
        if t < 9:
            return "А ты ещё полчаса смотрел им вслед."
        return ""

    k.run("4f", "За орбитой Нептуна", 12, FPS, update)


def s4g():
    from interior import Set

    k = Set(True)
    k.backdrop(1)
    k.block(None, k.shell, (0, 0, 0.56), (2, 0.92, 0.28), 0.08)
    k.rod(None, k.rail, (-1, -0.22, 0.782), (1, -0.22, 0.782), 0.019)
    k.rod(None, k.suits[1], (-0.73, 0, 0.8), (-0.136, 0, 0.8), 0.067)
    k.oval(None, k.suits[1], (-0.14, 0, 0.8), (0.018, 0.067, 0.067))
    k.oval(None, k.skin[1], (-0.06, 0, 0.796), (0.117, 0.091, 0.049))
    for i in range(3):
        k.oval(None, k.skin[1], (0.06, 0.049 - i * 0.039, 0.776), (0.087, 0.021, 0.023))
    finger = k.group("Index", (-0.02, -0.06, 0.802), moving=True)
    k.oval(finger, k.skin[1], (0.054, -0.074, 0), (0.025, 0.109, 0.021)).rotation_euler.z = 0.61
    k.lens(61)

    def update(t):
        k.look((0.26 - 0.034 * t, -0.86, 1.068), (0, -0.06, 0.79))
        finger.rotation_euler.x = -sum(
            0.25 * sin(pi * (t - start) / 0.42) for start in (3.4, 3.83) if 0 < t - start < 0.42
        )
        return "Илья?" if t < 2 else ""

    k.run("4g", "Ответ", 7, FPS, update, fade_out=1.5)


def play(shot):
    if shot in ("1a", "1e", "2c"):
        galley(shot, FPS)
    elif shot == "1b":
        rescue(FPS)
    elif shot in ("1c", "1d"):
        ward(shot, FPS)
    elif shot == "2a":
        drawer(FPS)
    elif shot == "2b":
        jump(FPS)
    else:
        globals()["s" + shot]()


if __name__ == "__main__":
    fps, *names = [a for a in sys.argv[sys.argv.index("--") + 1 :] if a != "--stills"]
    FPS = int(fps)
    for shot in names:
        play(shot)
