"""Orion in the orbital yard. Three five-second shots at 24 fps.

blender -b --python-exit-code 1 -P film/assembly/render.py -- tanks|weld|yard [--frames 1 60] [--save]
"""

import argparse
import sys
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from closeup import boom, crawler, handler, label  # noqa: E402
from detail import weather  # noqa: E402
from yard import ROOT, SADDLES, TANK, Yard, bearing, ease, seat  # noqa: E402

FPS, SECONDS = 24, 5


def out(n):
    return Vector((0, cos(bearing(n)), sin(bearing(n))))


def approach(t, arrive, brake=1.5):
    """Distance left under constant braking, so the tank stops as it touches."""
    return 0.5 * brake * max(0, arrive - t) ** 2


def deliver(k, n, arrive, brake=1.5):
    """One tank, two tugs. They hold it into the saddles, let go and back away."""
    ob = k.tanks[n]
    carrier = k.group("Tank path", moving=True)
    world = ob.matrix_world.copy()
    ob.parent = carrier
    ob.matrix_parent_inverse.identity()
    ob.matrix_basis = world
    tugs = [k.tug(x, n) for x in (67.4, 75.2)]
    d, c = out(n), seat(n)

    def at(t):
        gap = approach(t, arrive, brake)
        carrier.location = d * gap + Vector((0.05 * gap, 0, 0))
        away = 0.5 * 1.7 * max(0, t - arrive - 0.35) ** 2
        for i, (tug, jets) in enumerate(tugs):
            tug.location = c + carrier.location + d * away + Vector((0.25 * away * (2 * i - 1), 0, 0))
            braking = 0 < arrive - t and int(t * 7 + i) % 3 != 0
            for jet in jets:
                jet.scale = (1, 1, 1) if braking else (1e-4,) * 3

    return at


def tanks(k):
    """Two tugs ease tank 6 through the last metre while the strap on 5 is welded."""
    k.dock()
    k.neighbours()
    k.cradles({1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12})
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    first = deliver(k, 6, 4.8, 0.09)
    spark = k.arc(3.2, 900, 4, 45)
    scouts = [k.scout() for _ in range(3)]
    k.lens(30)

    def update(t, f):
        first(t)
        a = bearing(5) - 0.5 + 0.09 * t
        n = Vector((0, cos(a), sin(a)))
        spark(t, f, seat(5) + n * (TANK + 0.12) + Vector((SADDLES[0] + 0.45, 0, 0)), n, t % 1.9 < 1.5)
        scouts[0].location = (58 + 2.1 * t, -13.5 + 0.3 * t, 6.4 - 0.25 * t)
        scouts[1].location = (88 - 1.4 * t, -10.5, -3 + 0.5 * t)
        scouts[2].location = (80 + 0.6 * t, 3 + 1.2 * t, 10.6)
        u = t / SECONDS
        k.look(Vector((50, -25.5, 9.5)).lerp((54.5, -23.5, 8), u), Vector((70, -6.5, 0.6)).lerp((71, -6.5, 0.6), u))

    return update


def seat_shot(k):
    """Hull-mounted view of tank 6 creeping through the last 0.6 m. The tugs never let go."""
    k.tug_body = lambda g: handler(k, g)
    k.dock()
    k.neighbours()
    k.cradles({1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12})
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    bring = deliver(k, 6, 4.8, 0.052)  # Last 0.6 m, first contact just before the cut
    bot, tip = k.welder(SADDLES[0], 5)
    a5 = bearing(5) + radians(41)
    bot.rotation_euler.x = a5
    n5 = Vector((0, cos(a5), sin(a5)))
    spark = k.arc(1.5, 260, 4, 60)
    weather(k)
    boom(k)
    crawler(k)
    label(k, 6, "B", 67.2, 0.14, 0.42)
    label(k, 5, "B", 69.2, 0.68, 0.5)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.parent and ob.parent.name.startswith("Tug body") and ob in k.moving:
            ob.hide_render = True  # Gas is invisible in vacuum and reads as a solid sheet up close.
    k.lens(33)
    k.cam.data.dof.use_dof = True
    k.cam.data.dof.aperture_fstop = 0.9
    k.cam.data.dof.focus_distance = 14

    def update(t, f):
        bring(t)
        spark(t, f, seat(5) + Vector((SADDLES[0] + tip.x, 0, 0)) + n5 * (TANK + 0.035), n5 - Vector((0.5, 0, 0)))
        u = t / SECONDS
        k.look(Vector((54.2, -16.7, 5.6)).lerp((54.7, -16.6, 5.5), u), Vector((70, -7.9, 1.4)))

    return update


def weld(k):
    """The crawler closes the strap on tank 6. The bead cools from white to grey."""
    k.dock()
    k.neighbours()
    k.cradles(set(range(1, 13)))
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    x = SADDLES[0]
    begin, end = bearing(6) + radians(48), bearing(6) - radians(8)
    bot, tip = k.welder(x, 6)
    bead = k.seam(x - 0.015, 6, bearing(6) + radians(95), end - 0.2)
    spark = k.arc(1, 65, 9, 70)
    scouts = [k.scout() for _ in range(2)]
    k.spot("Edge", (x - 4, -14, 7), (x, -7.8, 2), 420, (1, 0.78, 0.55), 50)
    k.lens(30)

    def update(t, f):
        a = begin + (end - begin) * t / SECONDS
        bot.rotation_euler.x = a
        n = Vector((0, cos(a), sin(a)))
        spark(t, f, seat(6) + Vector((x + tip.x, 0, 0)) + n * (TANK + 0.035), n - Vector((0.5, 0, 0)))
        bead(a, f)
        scouts[0].location = (x + 9 - 0.5 * t, -9.6, 5.2 + 0.25 * t)
        scouts[1].location = (x + 20 - 1.1 * t, -12, 1 + 0.3 * t)
        u = ease(t / SECONDS)
        k.look(
            Vector((x - 3.5, -11.3, 2.3)).lerp((x - 3.1, -11.8, 3.5), u),
            Vector((x + 1.5, -7.95, 1.25)).lerp((x + 1.5, -8.05, 1.95), u),
        )

    return update


def yard(k):
    """Reveal the row of docks. The next tanks queue on the near side."""
    k.dock()
    far = k.neighbours()
    k.cradles({1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12})
    k.parts["06"].hide_render = k.parts["06"].hide_viewport = True
    k.parts["01"].objects["Forward geometric screen"].hide_render = True
    last = deliver(k, 7, 4.2)
    screen = k.group("Screen path", parent=far, moving=True)
    screen.instance_type, screen.instance_collection = "COLLECTION", k.kits["screen"]
    queue = []
    for i in range(3):
        g = k.group("Waiting tank", moving=True)
        ob = k.add(bpy.data.objects.new("Waiting tank", k.tanks[6].data))
        ob.matrix_world = k.tanks[6].matrix_world
        ob.parent = g
        tug = k.tug(71.2, 6)[0]
        k.moving.discard(tug)
        tug.parent, tug.location = g, seat(6)
        queue.append(g)
    arcs = [k.arc(7, 5000, 20 + i, 16) for i in range(3)]
    spots = [((SADDLES[0], -7.6, 6.8), (0, -1, 1)), ((62, 54.5, 1), (0, -1, 0.6)), ((44, 116.5, -5), (0, -1, 0.7))]
    scouts = [k.scout() for _ in range(5)]
    k.lens(25)

    def update(t, f):
        last(t)
        screen.location = (-9 + 0.55 * t, 0, 0)
        for i, g in enumerate(queue):
            g.location = (-34 - 25 * i + 2.0 * t, -17 - 2.5 * i, -7 - 1.5 * i)
        for i, (arc, (p, n)) in enumerate(zip(arcs, spots)):
            arc(t, f, p, n, (t + 0.7 * i) % 1.7 < 1.25)
        for i, g in enumerate(scouts):
            g.location = (4 + 21 * i + (1.8 - i) * t, -15 - 2 * (i % 2), 9 - 3.7 * i + 0.4 * t)
        u = t / SECONDS
        k.look(Vector((-36, -62, 33)).lerp((-41, -68, 40), u), Vector((52, 14, -5)).lerp((50, 18, -6), u))

    return update


SHOTS = {"tanks": tanks, "weld": weld, "yard": yard, "seat": seat_shot}
SUN = {"seat": (0.86, -0.42, 0.24)}

p = argparse.ArgumentParser()
p.add_argument("shot", choices=SHOTS)
p.add_argument("--frames", type=int, nargs="*")
p.add_argument("--range", type=int, nargs=2, help="render part of the shot")
p.add_argument("--resume", action="store_true", help="keep frames that are already rendered")
p.add_argument("--save", action="store_true")
p.add_argument("--width", type=int, default=1280)
p.add_argument("--samples", type=int, default=24)
p.add_argument("--traced", action="store_true", help="path traced, for stills")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])

k = Yard(SUN[a.shot]) if a.shot in SUN else Yard()
k.bake(SECONDS, FPS, SHOTS[a.shot](k))
s, r = k.s, k.s.render
if a.traced:
    r.engine = "CYCLES"
    devices = bpy.context.preferences.addons["cycles"].preferences
    devices.compute_device_type = "METAL" if sys.platform == "darwin" else "NONE"
    devices.get_devices()
    s.cycles.device = "GPU" if sys.platform == "darwin" else "CPU"
    s.cycles.samples, s.cycles.use_denoising = a.samples, True
    r.use_persistent_data = True
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 5, 24
else:
    r.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = a.samples
r.use_motion_blur = True
r.motion_blur_shutter = 0.4
r.resolution_x, r.resolution_y = a.width, round(a.width / 2.4 / 2) * 2
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
folder = ROOT / "renders/assembly" / a.shot
(folder / "frames").mkdir(parents=True, exist_ok=True)
if a.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / f"Orion-{a.shot}.blend"), compress=True)
if a.frames:
    for f in a.frames:
        s.frame_set(f)
        r.filepath = str(folder / f"still-{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    first, last = a.range or (1, s.frame_end)
    for f in range(first, last + 1):
        path = folder / "frames" / f"{f:04d}.png"
        if a.resume and path.exists():
            continue
        s.frame_set(f)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)
