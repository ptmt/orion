"""Blender geometry and direct-sky checks for a four-outlet nose-forward brake."""
import json
import sys
from pathlib import Path
from math import pi, cos, sin, tan, radians

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_drive import layout, reservations, sleeve

X = Vector((1, 0, 0))
AZIMUTHS = (30, 120, 210, 300)
STATIONS = (2.25, 4, 6)
CANTS = (20, 25, 30, 35, 45, 55)
DIVERGENCE = radians(10)
GUARDED = .15 + .10
HOUSING = .26
DEPTH = .75


def basis(azimuth):
    a = radians(azimuth)
    radial = Vector((0, cos(a), sin(a)))
    return radial, X.cross(radial)


def nozzle(radius, x, cant, azimuth):
    radial, lateral = basis(azimuth)
    angle = radians(cant)
    axis = -cos(angle) * X + sin(angle) * radial
    normal = sin(angle) * X + cos(angle) * radial
    start = x * X + (radius - .6) * radial
    n = 96
    ring = [cos(2*pi*i/n)*normal + sin(2*pi*i/n)*lateral for i in range(n)]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))

    def solid(name, a, b, spread):
        vertices = [start + t*axis + (b + t*spread)*v for t in (0, a) for v in ring]
        return f"{name} {azimuth}", vertices, faces

    return [solid("Housing", -DEPTH, HOUSING, 0),
            solid("Plume", 24, GUARDED, tan(DIVERGENCE))]


def case(radius, obstacles, x, cant):
    # The inward generator slopes at cant minus divergence. Resolve the
    # normal aperture guard at the rear face of the solid 220 mm disk.
    slope = radians(cant) - DIVERGENCE
    margin = (x - .22)*tan(slope) - .6 - GUARDED*cos(DIVERGENCE)/cos(slope)
    # Bound every housing point by its greatest possible radius and x.
    shadow = (radius*cos(pi/96) - (radius - .6 + HOUSING)
              - (x + DEPTH + HOUSING)*layout.TA - .15)
    solids = [s for az in AZIMUTHS for s in nozzle(radius, x, cant, az)]
    hits = [s[0] for s in solids if layout.tree([s]).overlap(obstacles)]
    return dict(x_m=x, cant_deg=cant, plume_margin_m=margin,
                shadow_margin_m=shadow, contacts=hits,
                clear=not hits and margin >= 0 and shadow >= 0)


def housing_box(radius, azimuth):
    """Bound all candidate housings for one conservative sky sample."""
    radial, lateral = basis(azimuth)
    points = [x*X + r*radial + t*lateral
              for t in (-HOUSING, HOUSING)
              for x in (min(STATIONS)-HOUSING, max(STATIONS)+DEPTH+HOUSING)
              for r in (radius-.6-DEPTH-HOUSING, radius-.6+HOUSING)]
    faces = [(0,1,3,2), (4,5,7,6), (0,1,5,4), (2,3,7,6), (0,2,6,4), (1,3,7,5)]
    return f"Housing bounds {azimuth}", points, faces


def probe(d):
    q = layout.shape(d, 115, 40, True, fin_inset=.001 if d > 17 else 0)
    gap = q["axis"] - q["rr"] - .05 - 1.92
    members = layout.frame_members() + [sleeve(k, v) for k, v in reservations(gap).items()]
    obstacles = layout.tree([*members, *q["guarded"], *q["fins"],
                             q["core"], q["keepout"], q["nose"]])
    cases = [case(d/2, obstacles, x, a) for x in STATIONS for a in CANTS]
    boxes = [housing_box(d/2, az) for az in AZIMUTHS]
    sky = layout.sky(q, False, 18, 96, members + boxes)
    return dict(diameter_m=d, sky=sky, cases=cases)


def render(row, out):
    """Meridian sections of four outlets at identical scale and viewpoint."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.world = bpy.data.worlds.new("Slate")
    scene.world.color = (.009, .017, .032)
    scene.display.shading.background_type = "WORLD"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "OBJECT"
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = 2000
    scene.render.resolution_y = 1500
    scene.render.resolution_percentage = 100
    camera = bpy.data.cameras.new("Axial section")
    cam = bpy.data.objects.new("Camera", camera)
    scene.collection.objects.link(cam)
    cam.location = (10, -60, 7.5)
    cam.rotation_euler = (pi/2, 0, 0)
    camera.type = "ORTHO"
    camera.ortho_scale = 20
    scene.camera = cam

    white = (.86, .92, 1)
    muted = (.42, .58, .77)
    teal = (.06, .81, .70)
    red = (1, .19, .12)
    gold = (1, .61, .09)
    panel = (.016, .036, .064)

    def place(name, data, color, x, y, z):
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = (x, y, z)
        obj.color = (*color, 1)
        return obj

    def label(text, x, z, size, color=white):
        data = bpy.data.curves.new(text, "FONT")
        data.body = text
        data.size = size
        data.align_y = "CENTER"
        place(text, data, color, x, -12, z).rotation_euler.x = pi/2

    def polygon(name, points, depth, color):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(x, depth, z) for x, z in points], [], [tuple(range(len(points)))])
        mesh.update()
        place(name, mesh, color, 0, 0, 0)

    def box(x1, x2, z1, z2, depth, color):
        polygon("Strip", [(x1,z1), (x1,z2), (x2,z2), (x2,z1)], depth, color)

    label("ORION     /     Nose-forward braking", .5, 14.35, .50)
    label("19 m shield    +    115 m hull      /      forward to the left", 11.6, 14.33, .30, muted)
    for i, (x, a) in enumerate([(2.25, 30), (2.25, 45), (4, 25), (6, 20)]):
        case = next(c for c in row["cases"] if (c["x_m"], c["cant_deg"]) == (x, a))
        color = teal if case["clear"] else red
        left = .5 + i%2*9.65
        z = 9.72 - i//2*6.06
        origin = left + 1.77
        box(left, left+9, z-1.82, z+3.97, 3, panel)
        label(f"{a}°   /   x = {x:g} m", left+.25, z+3.45, .39)
        label(f'{case["plume_margin_m"]:+.3f} m at rim', left+5.88, z+3.45, .33, color)
        # Exact axial cut through the rear and leading edges of the screen.
        box(origin, origin+.22, z-1.82, z, 0, muted)
        box(origin+.22, left+9, z-.009, z+.009, 1, (.13,.21,.32))
        box(origin+.22, left+9, z-.607, z-.593, 1, (.08,.15,.25))
        angle = radians(a)

        def vertex(t, radius):
            return (origin+x-t*cos(angle)+radius*sin(angle),
                    z-.6+t*sin(angle)+radius*cos(angle))

        def section(name, t, radius, slope, depth, fill):
            end = radius + t*slope
            polygon(name, [vertex(0,radius), vertex(t,end), vertex(t,-end),
                           vertex(0,-radius)], depth, fill)

        t = min((x+1.25-GUARDED*sin(angle))/(cos(angle)+tan(DIVERGENCE)*sin(angle)),
                (3.4-GUARDED*cos(angle))/(sin(angle)+tan(DIVERGENCE)*cos(angle)))
        section("Housing", -DEPTH, HOUSING, 0, -1, gold)
        section("Guard", t, GUARDED, tan(DIVERGENCE), -.4, color)
        section("Plume", t, .15, tan(DIVERGENCE), -.6, tuple(.46*c for c in color))
        label("HIT" if not case["clear"] else "CLEAR", left+.29, z-1.4, .30, color)

    for x, color, text in [(.5, muted, "Screen"), (3.1, gold, "Housing"),
                           (5.8, teal, "Guarded plume"), (9.5, red, "Rim contact")]:
        box(x, x+.24, .73, .97, 0, color)
        label(text, x+.36, .86, .28)
    label("10° spread    /    100 mm guard", 13.1, .86, .29, muted)
    box(18.45, 19.45, .92, .96, 0, white)
    label("1 m", 18.73, .68, .25, white)
    scene.render.filepath = str((out / "section.png").resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--") + 1])
    out.mkdir(parents=True, exist_ok=True)
    rows = [probe(d) for d in (17, 19, 19.5)]
    (out / "geometry.json").write_text(json.dumps(rows, indent=2) + "\n")
    render(rows[1], out)
