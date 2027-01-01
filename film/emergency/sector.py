"""Ground assembly, ring A, sector 07. Detail on the original factory axis."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from set11 import *
import bmesh

for ob in scene.objects:
    if ob.name.startswith("Crew ") or ob.type == "VOLUME":
        ob.hide_render = True
tool, drive, bolt = [scene.objects[n] for n in ("Torque carriage", "Drive", "Fastener")]
for o in (tool, drive, bolt):
    o.animation_data_clear()
for name in ("Hex head", "Socket", "Rotation index"):
    scene.objects[name].hide_render = True
origin = bolt.location.copy()
origin.x = 5.9


def pos(x, y=0, z=0):
    return origin + Vector((x, y, z))


joint = obj("A07 | outer mounting hole", None, origin)
steel = paint("Machined socket", (0.32, 0.38, 0.43), 0.84, 0.27, 72)
iron = paint("Carrier insert", (0.055, 0.067, 0.084), 0.72, 0.38, 140)
head = paint("Passivated steel", (0.62, 0.51, 0.34), 0.78, 0.3, 86)
white = paint("Witness enamel", (0.94, 0.68, 0.23), 0.18, 0.39)
ink = paint("Stamp", (0.015, 0.02, 0.024))
# Remove the low-detail hardware at the four corners in this close-up.
proxy = scene.objects["Sector bolts"]
bm = bmesh.new()
bm.from_mesh(proxy.data)
bmesh.ops.delete(
    bm, geom=[v for v in bm.verts if (proxy.matrix_world @ v.co - origin).length < 0.56], context="VERTS"
)
bm.to_mesh(proxy.data)
bm.free()


def ring(x, r, n=48):
    return [(x, r * cos(i * tau / n), r * sin(i * tau / n)) for i in range(n)]


def sleeve(parent, mat, a, b, r, bore, n=48):
    return bevel(
        shell("Sleeve", mat, [ring(a, r, n), ring(b, r, n), ring(b, bore, n), ring(a, bore, n)], parent),
        0.00055,
    )


# Rebuild the local sector with its original polar edges and an actual bore.
panels = scene.objects["Shield sectors"]
bm = bmesh.new()
bm.from_mesh(panels.data)
bm.verts.ensure_lookup_table()
m = 26
start = m * 3 * 6
outline = [tuple(panels.matrix_world @ bm.verts[start + 2 * m + i].co - origin) for i in range(m)]
back = [tuple(panels.matrix_world @ bm.verts[start + i].co - origin) for i in range(m)]
bmesh.ops.delete(bm, geom=[bm.verts[start + i] for i in range(m * 3)], context="VERTS")
bm.to_mesh(panels.data)
bm.free()


def bore(x):
    return [
        (x, 0.016 * y / (y * y + z * z) ** 0.5, 0.016 * z / (y * y + z * z) ** 0.5)
        for _, y, z in outline
    ]


shell(
    "Removable sector A07",
    panels.data.materials[0],
    [outline, [(0.015, y, z) for _, y, z in back], back, bore(0.1), bore(0)],
    joint,
)
sleeve(joint, iron, 0.1, 0.16, 0.066, 0.014)
sleeve(joint, steel, -0.006, 0, 0.039, 0.0155)
cap = tube(bolt, head, (-0.009, 0, 0), 0.026, 0.018, X, 6, 0.001)
# Check all six internal flats against the actual bevelled head.
for v in cap.data.vertices:
    _, y, z = cap.rotation_euler.to_matrix() @ v.co
    assert max(
        y * cos(a * pi / 3 + pi / 6) + z * sin(a * pi / 3 + pi / 6) for a in range(6)
    ) < 0.0268 * cos(pi / 6)
tube(bolt, steel, (0.078, 0, 0), 0.015, 0.156, X, 48)
for z in (-0.008, 0.008):
    solid(bolt, ink, (-0.0181, 0, z), (0.0003, 0.015, 0.0016), 0.0001)
for r in (3.13, 3.47):
    for sign in (-1, 1):
        if r == 3.13 and sign == 1:
            continue
        point = (5.9, sign * r * sin(0.16 / r), 11.35 - r * cos(0.16 / r))
        mount = obj("Adjacent fastener", None, point)
        tube(mount, steel, (-0.003, 0, 0), 0.039, 0.006, X, 48, 0.0004)
        tube(mount, head, (-0.015, 0, 0), 0.026, 0.018, X, 6, 0.001)
# Local text faces -X. Increasing screen X follows -Y when looking straight at the shield.
for y, tag in [(0, "A07"), (-0.32, "A06")]:
    text(joint, white, (-0.0003, y, 0.074), tag, 0.025, (pi / 2, 0, -pi / 2))
    solid(joint, white, (-0.0003, y, 0.056), (0.0005, 0.075, 0.002))
tube(drive, steel, (-0.094, 0, 0), 0.029, 0.108, X, 48, 0.0008)
tube(drive, iron, (-0.108, 0, 0), 0.032, 0.009, X, 48, 0.0005)
# Six flat internal faces indexed to the bolt. The nut runner moves on guide rods.
sleeve(drive, steel, -0.044, 0, 0.042, 0.0268, 6)
for i in range(3):
    a = tau * i / 3
    solid(
        drive, white, (-0.075, 0.029 * cos(a), 0.029 * sin(a)), (0.038, 0.001, 0.005), 0.0003, (a, 0, 0)
    )
for f in range(1, 85):
    turns = smooth(17, 49, f)
    # Right hand thread, 3.5 mm lead. Stop with the underside on the washer.
    x = -0.006 - 0.0035 * (1 - turns)
    retreat = 0.091 * (1 - smooth(1, 16, f)) + 0.225 * smooth(54, 79, f)
    key(bolt, f, location=pos(x), rotation_euler=(turns * tau, 0, 0))
    key(drive, f, rotation_euler=(turns * tau, 0, 0))
    key(tool, f, location=pos(x - 0.0015 - retreat))
    assert x <= -0.006 and x + 0.156 > 0.14
scene.view_settings.exposure = -0.6
light("Raking work strip", pos(-0.16, -0.39, 0.26), origin, 10, (0.62, 0.79, 1), 0.39, 0.052)
dolly(
    "Seat and release",
    43,
    9,
    [
        (1, pos(-0.58, -0.54, 0.245), pos(-0.035, -0.082, 0.008), origin),
        (46, pos(-0.386, -0.391, 0.154), pos(-0.028, -0.025, 0.026), pos(-0.042)),
        (84, pos(-0.334, -0.286, 0.124), pos(-0.021, -0.014, 0.036), pos(-0.022)),
    ],
)
render("sector", 84)
