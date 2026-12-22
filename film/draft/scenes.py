"""Six grey scenes. Edit cameras and timing here, then run film/draft/make.py.

blender -b --factory-startup -P film/draft/scenes.py -- FPS SHOT [SHOT ...]
"""

import sys
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa: F403

FPS = 12


def middle(info, part):
    p = info["parts"][part]
    return sum((Vector(p["min"]), Vector(p["max"])), Vector()) / 2


# 1 · Build-up


def s1a():
    k = Shot(ambient=0.35)
    root, parts, info = k.ship()
    for name, ob in parts.items():
        ob.hide_render = ob.hide_viewport = name != "shield"
    root.rotation_euler.y = pi / 2  # Flight face up
    r = info["shield_diameter_m"] / 2
    root.location.z = 1.5
    floor, steel, dark = k.mat(0.22), k.mat(0.4), k.mat(0.1)
    k.box(floor, (0, 20, -0.05), (240, 100, 0.1))
    k.box(k.mat(0.3), (0, 34, 14), (240, 0.4, 28))
    for x in range(-96, 97, 12):
        k.box(steel, (x, 33, 12), (0.8, 1, 24))
    k.box(dark, (0, 4, 17), (90, 1.6, 1.8))
    k.box(dark, (3, 4, 14.5), (0.15, 0.15, 5))
    for i in range(8):
        a = tau * i / 8
        k.box(steel, (0.7 * r * cos(a), 0.7 * r * sin(a), 0.6), (0.4, 0.4, 1.2))
    for x, y in [(-r - 2, -3), (-r - 1, -4.2), (r + 2.5, 1), (4, -r - 2), (15, 12)]:
        k.person((x, y, 0))
    k.sun((-0.4, -0.5, 1), 3, 0.3)
    k.lens(28)

    def update(t):
        u = ease(t / 6)
        k.look(lerp((-17, -25, 2.2), (-8, -25, 5.5), u), (0, 0, 2.6))
        return f"Shield Ø{info['shield_diameter_m']:g} m · people 1.8 m"

    k.run("1a", "1A  BUILD-UP · high bay", 6, FPS, update)


def s1b():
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
        done = 0
        for name, arrive, offset in order:
            left = 1 - ease((t - arrive + 1.6) / 1.6)
            parts[name].location = Vector(offset) * left * 1.6
            # Parked parts wait behind the camera until their turn.
            if left == 1 and arrive:
                parts[name].location = (0, -9000, 0)
            done += left == 0
        u = ease(t / 9)
        k.look(lerp((-25, -125, 40), (5, -118, 22), u), (mid, 0, 0))
        return f"Assembly in orbit, time-lapse · {done}/{len(order)} modules"

    k.lens(30)
    k.run("1b", "1B  BUILD-UP · assembly in orbit", 9, FPS, update)


# 2 · Departure


def s2a():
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
    k.look((-52, -46, 9), (18, 0, -2))

    def update(t):
        burn = max(0, t - 1.5)
        root.location.x = -0.5 * ACCEL * burn**2
        plume.scale = (1, 1, max(0.001, ease(burn / 0.8)))
        return f"Real time · {-root.location.x:4.1f} m moved · {ACCEL * burn:3.1f} m/s"

    k.run("2a", "2A  DEPARTURE · engines start, locked camera", 9, FPS, update)


def s2b():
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
        return (
            f"T+{now / 3600:4.1f} h · {row[1]:,.0f} km from Earth's centre"
            f" · {row[2]:.1f} km/s"
        )

    k.run("2b", "2B  DEPARTURE · Earth shrinks to Moon distance", 9, FPS, update)


# Flight deck. In this set +Z is toward the nose, so departure thrust pulls down.


def flight_deck(name, title, seconds, pull, text, fade_out=0):
    """pull(t) gives (seconds since onset, sign), or None in free fall."""
    k = Shot(ambient=0.12)
    k.cam.data.clip_start = 0.05
    wall, steel, dark = k.mat(0.34), k.mat(0.5), k.mat(0.08)
    k.box(k.mat(0.25), (0, 0, -0.1), (11, 11, 0.2))
    k.box(wall, (0, 2.4, 1.4), (11, 0.1, 2.8))
    for x in (-2.6, 2.75):
        k.box(steel, (x, 2.2, 1.4), (0.18, 0.3, 2.8))
    # The nose is overhead, so the forward window is in the ceiling.
    for x in (-3.4, 3.4):
        k.box(wall, (x, 0, 2.9), (4.2, 11, 0.2))
    k.box(k.mat(0.55, glow=0.25), (0, 0, 3.4), (2.6, 11, 0.05))
    k.box(dark, (0.35, 2.3, 1.55), (1.5, 0.08, 0.85))
    dot = k.mat(0, glow=3)
    for x, z in [(0.35, 1.6), (0.05, 1.8), (0.7, 1.35), (0.85, 1.75)]:
        k.ball(dot, (x, 2.24, z), 0.012, 12)
    for x, tone in ((-1.35, 0.62), (1.75, 0.42)):
        k.box(steel, (x - 0.22, 0.4, 0.75), (0.1, 0.5, 1.1))
        k.box(steel, (x + 0.12, 0.4, 0.34), (0.6, 0.5, 0.08))
        k.person((x, 0.4, 0), seated=True, m=k.mat(tone))
    clip = Vector((-0.35, 0.1, 1.55))
    k.box(steel, (clip.x, 1.2, clip.z), (0.05, 2.2, 0.05))
    pouch = k.box(k.mat(0.9, glow=0.15), clip, (0.13, 0.05, 0.17))
    tether = k.cone(k.mat(0.8, glow=0.2), (0, 0, 0), (0, 0, 1), 0.006, 0.006)
    for v in tether.data.vertices:
        v.co.z += 0.5
    tether.location = clip
    k.moving = {pouch, tether}
    k.sun((-0.45, -1, 0.32), 2.6, 0.4)
    k.lens(35)
    k.look((0.1, -5.1, 1.5), (0.1, 0, 1.6))
    reach = 0.36

    def update(t):
        drift = Vector((0.13 + 0.03 * sin(0.7 * t), 0, 0.05 * sin(0.5 * t + 0.6)))
        state = pull(t)
        offset, spin = drift, 0.35 * sin(0.6 * t)
        if state:
            since, sign = state
            swing = 0.10 * sin(2 * pi * since / 3.8) * 2.718 ** (-since / 3)
            end = Vector((swing, 0, sign * sqrt(reach**2 - swing**2)))
            # Free fall from rest until the tether is taut.
            start = pull.onset if hasattr(pull, "onset") else None
            if start is not None:
                fall = 0.5 * ACCEL * since**2 / (2 * reach) * 2
                offset = drift.lerp(end, min(1, fall / 1.0))
                spin *= 1 - min(1, fall)
            else:
                offset, spin = end, 0
        pouch.location = clip + offset
        pouch.rotation_euler.y = spin
        tether.rotation_euler = offset.to_track_quat("Z", "Y").to_euler()
        tether.scale.z = max(0.01, offset.length)
        return text(t)

    k.run(name, title, seconds, FPS, update, fade_out)


def s2c():
    flight_deck(
        "2c", "2C  DEPARTURE · pouch hangs aft", 5,
        lambda t: (t + 2, -1),
        lambda t: "0.10 g · apparent down is AFT (screen down)",
    )


# 3 · Solar system. Ten units per AU, orbits to scale, bodies enlarged.


def s3():
    k = Shot(ambient=0.10)
    k.stars(count=900)
    au, km = 10.0, 1.495978707e8
    planets = [  # Name, AU, days, starting angle. Alignment is illustrative.
        ("Mercury", 0.387, 88, 40), ("Venus", 0.723, 225, 200),
        ("Earth", 1, 365, 300), ("Mars", 1.524, 687, 95),
        ("Jupiter", 5.2, 4333, 20), ("Saturn", 9.58, 10759, 150),
        ("Uranus", 19.2, 30687, 250), ("Neptune", 30.07, 60190, 60),
    ]
    ship = k.ball(k.mat(0, glow=8), (0, 0, 0), 1, 16)
    k.labels["ORION"] = ship  # First, so it wins when labels crowd.
    k.labels["Sun"] = k.ball(k.mat(0, glow=6), (0, 0, 0), 0.9)
    light = bpy.data.lights.new("Sun", "SUN")
    light.energy = 2
    k.add(bpy.data.objects.new("Fill", light))
    ring_mat = k.mat(0, glow=0.22)
    bodies = {}
    for name, a, period, angle in planets:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=a * au, minor_radius=a * au * 0.0016,
            major_segments=256, minor_segments=6,
        )
        bpy.context.object.data.materials.append(ring_mat)
        ob = k.ball(k.mat(0.7, glow=0.5), (0, 0, 0), a * au * 0.013 + 0.06, 24)
        bodies[name] = (ob, a, period, angle)
        k.labels[name] = ob

    def place(name, days):
        ob, a, period, angle = bodies[name]
        w = radians(angle) + tau * days / period
        ob.location = (a * au * cos(w), a * au * sin(w), 0)

    place("Earth", 0)
    origin = bodies["Earth"][0].location.copy()
    # Alpha Centauri, assumed from the 4.37 ly distance. Ecliptic J2000 direction.
    lon, lat = radians(239.5), radians(-42.6)
    heading = Vector((cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)))
    trail = k.cone(k.mat(0, glow=2.5), (0, 0, 0), (0, 0, 1), 1, 1)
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
        return (
            f"Day {days:4.1f} · {ship.location.length / au:4.1f} AU from Sun"
            f" · {ACCEL * days * 86.4:,.0f} km/s"
        )

    k.run("3a", "3  SOLAR SYSTEM · 36 days in 11 seconds", 12, FPS, update)


# 4 · Cruise


def s4a():
    k = Shot(ambient=0.05)
    root, parts, info = k.ship()
    k.stars(beta=BETA, count=3200)
    k.sun((0.35, -0.35, 0.8), 2.2, 0.1)
    mid = info["length_m"] / 2
    k.lens(32)

    def update(t):
        a = radians(-118 + 12 * t / 7)
        k.look((mid + 125 * cos(a), 125 * sin(a), 16), (mid - 8, 0, 0))
        return f"{BETA:.2f}c · engines off · coast lasts {COAST_YEARS:.2f} years aboard"

    k.run("4a", "4A  CRUISE · stillness", 7, FPS, update)


def s4b():
    flight_deck(
        "4b", "4B  CRUISE · pouch floats", 6, lambda t: None,
        lambda t: "0 g · no apparent down",
    )


# 5 · Braking


def s5a():
    def pull(t):
        return (t - 2, 1) if t > 2 else None

    pull.onset = 2
    flight_deck(
        "5a", "5A  BRAKING · pouch swings to the nose", 7, pull,
        lambda t: (
            "0.10 g · apparent down is FORWARD (screen up)"
            if t > 2 else f"Year {BURN_YEARS + COAST_YEARS:.2f} aboard · brake armed"
        ),
    )


def brake_plumes(k, root, info):
    out = []
    for x, y, z in info["brake_outlets"]:
        side = Vector((0, y, z)).normalized()
        d = Vector((-1, 0, 0)) * cos(radians(20)) + side * sin(radians(20))
        out.append(k.plume(Vector((x, y, z)) + 0.5 * d, d, 32, 0.1763, root))
    return out


def s5b():
    k = Shot(ambient=0.05)
    root, parts, info = k.ship()
    k.stars(beta=BETA, count=3200)
    k.sun((-0.35, -0.8, 0.5), 2.2, 0.1)
    plumes = brake_plumes(k, root, info)
    k.moving = set(plumes)
    k.lens(28)

    def update(t):
        for p in plumes:
            p.scale = (1, 1, max(0.001, ease((t - 1.2) / 1.2)))
        u = ease(t / 8)
        k.look(lerp((-66, -62, 22), (-50, -70, 16), u), (16, 0, 0))
        return f"Nose stays forward · bow engines · {BURN_YEARS:.2f} years to stop"

    k.run("5b", "5B  BRAKING · bow engines light", 8, FPS, update)


# 6 · Arrival


def s6a():
    k = Shot(ambient=0.07)
    root, parts, info = k.ship()
    k.stars(count=1600)
    far = 1.5e6
    k.ball(k.mat(0, glow=12), Vector((-1, 0.25, 0.035)).normalized() * far, far * 0.012)
    k.ball(k.mat(0, glow=6), Vector((-1, 0.31, 0.06)).normalized() * far, far * 0.003)
    k.sun((-1, 0.25, 0.035), 4)
    k.sun((0.5, -0.8, 0.5), 0.9, 0.2)  # Fill, so the draft hull reads
    plumes = brake_plumes(k, root, info)
    k.moving = {root, *plumes}
    stop = 6.0
    k.lens(26)
    k.look((165, -78, 34), (42, 4, 4))

    def update(t):
        left = max(0, stop - t)
        root.location.x = 0.5 * ACCEL * left**2
        for p in plumes:
            p.scale = (1, 1, max(0.001, ease(left / 0.5)))
        years = 2 * BURN_YEARS + COAST_YEARS
        return f"Year {years:.2f} aboard · {ACCEL * left:3.1f} m/s left · real time"

    k.run("6a", "6A  ARRIVAL · the last metres", 8, FPS, update)


def s6b():
    flight_deck(
        "6b", "6B  ARRIVAL · pouch floats again", 4, lambda t: None,
        lambda t: "0 g · at rest", fade_out=1.5,
    )


SHOTS = {
    "1a": s1a, "1b": s1b, "2a": s2a, "2b": s2b, "2c": s2c, "3a": s3,
    "4a": s4a, "4b": s4b, "5a": s5a, "5b": s5b, "6a": s6a, "6b": s6b,
}

if __name__ == "__main__":
    fps, *names = [a for a in sys.argv[sys.argv.index("--") + 1 :] if a != "--stills"]
    FPS = int(fps)
    for shot in names:
        SHOTS[shot]()
