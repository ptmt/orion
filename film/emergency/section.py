"""Section through the A07 fixture, explanatory plate only. Lengths in metres."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from set11 import *

clean()
out = stage.OUT
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.use_motion_blur = False
scene.view_settings.exposure = -0.2
scene.world.color = (0.012, 0.022, 0.034)
cam = stage.camera(1, "Section", (0.06, -1, 0), (0.06, 0, 0), 50, 4)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 0.388
cam.data.dof.use_dof = False
titanium = paint("Zinc", (0.52, 0.65, 0.79), 0.83, 0.26, 300)
alloy = paint("Sector", (0.33, 0.195, 0.09), 0.43, 0.48, 170)
base = paint("Frame", (0.065, 0.19, 0.34), 0.49, 0.47, 87)
brass = paint("Insert", (0.52, 0.24, 0.05), 0.57, 0.37, 180)
ink = paint("Label", (0.61, 0.81, 0.99), glow=1.5)
orange = paint("Index", (1, 0.41, 0.07), glow=2)
dark = paint("Backdrop", (0.009, 0.016, 0.027), glow=0.36)
bg = dark.node_tree.nodes["Principled BSDF"]
bg.inputs["Specular IOR Level"].default_value = 0
solid(None, dark, (0.06, 0.135, 0), (0.45, 0.02, 0.28))
# Section through the axis. Conventional unsectioned fastener and washer.
tube(None, titanium, (-0.015, 0, 0), 0.026, 0.018, X, 6, 0.001)
tube(None, titanium, (-0.003, 0, 0), 0.039, 0.006, X, 64, 0.00055)
tube(None, titanium, (0.045, 0, 0), 0.015, 0.102, X, 64, 0.00045)
tube(None, titanium, (0.123, 0, 0), 0.01293, 0.054, X, 64, 0.0004)
# The diagram resolves the helical thread omitted at screen scale.
lead = 0.0035
v = []
f = []
for i in range(16 * 64 + 1):
    a = tau * i / 64
    for d, r in [(-0.00167, 0.01291), (-0.00026, 0.015), (0.00026, 0.015), (0.00167, 0.01291)]:
        v.append((0.094 + lead * i / 64 + d, r * cos(a), r * sin(a)))
    if i:
        for j in range(3):
            k = (i - 1) * 4 + j
            f.append((k, k + 4, k + 5, k + 1))
m = bpy.data.meshes.new("Thread detail")
m.from_pydata(v, [], f)
m.materials.append(titanium)
obj("Right-hand thread", m, (0, 0, 0))
# Cut through the internal helix at y=0. Its two visible edges are
# half a lead apart. Leave radial clearance at both crest and root.
inner = []
for i in range(49):
    angle = -pi / 2 + pi * i / 48
    row = []
    for j in range(601):
        x = 0.1 + j * 0.0001
        phase = abs((x - 0.094 - lead * angle / tau + lead / 2) % lead - lead / 2)
        r = 0.01316 + 0.00205 * min(1, max(0, (0.00167 - phase) / 0.00141))
        row.append((x, r * cos(angle), r * sin(angle)))
    inner.append(
        row
        + [
            (0.16, 0.025 * cos(angle), 0.025 * sin(angle)),
            (0.10, 0.025 * cos(angle), 0.025 * sin(angle)),
        ]
    )
sleeve = shell("Tapped carrier bore", brass, inner, closed=False)
import bmesh

bm = bmesh.new()
bm.from_mesh(sleeve.data)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(sleeve.data)
bm.free()
for s in (-1, 1):
    solid(None, alloy, (0.05, 0.043, s * 0.037), (0.1, 0.086, 0.042), 0.00086)
    solid(None, base, (0.13, 0.043, s * 0.046), (0.06, 0.086, 0.042), 0.00075)

    for i in range(10):
        solid(
            None,
            alloy,
            (0.006 + 0.00975 * i, -0.00015, s * 0.037),
            (0.00032, 0.0003, 0.041),
            rot=(0, 0.0, 0),
        )


def copy(msg, x, z, sz, mat=ink, align="LEFT"):
    l = text(None, mat, (x, -0.078, z), msg, sz)
    l.data.align_x = align
    l.data.space_character = 1.05


def leader(*points):
    wire(None, ink, [[(x, -0.073, z) for x, z in pair] for pair in zip(points, points[1:])], 0.00024)
    tube(None, orange, (points[-1][0], -0.074, points[-1][1]), 0.00128, 0.0004, Y, 24)


copy("ORION    /    NOSE SHIELD", -0.117, 0.092, 0.0082, orange)
copy("A07     /     JOINT SECTION", 0.235, 0.092, 0.0071, ink, "RIGHT")
copy("Hex bolt", -0.114, 0.037, 0.0095)
leader((-0.113, 0.029), (-0.062, 0.029), (-0.019, 0.009))
copy("Washer", -0.114, -0.042, 0.0095)
leader((-0.113, -0.034), (-0.05, -0.034), (-0.003, -0.029))
copy("Removable sector", 0.051, 0.071, 0.0085, ink, "CENTER")
leader((0.051, 0.066), (0.051, 0.049))
copy("Carrier", 0.235, 0.05, 0.0095, ink, "RIGHT")
leader((0.232, 0.042), (0.145, 0.042))
copy("Threaded seat", 0.236, -0.038, 0.0083, ink, "RIGHT")
leader((0.234, -0.03), (0.18, -0.03), (0.144, -0.02))
copy("100 mm", 0.05, -0.071, 0.0071, ink, "CENTER")
for x in (0, 0.1):
    solid(None, ink, (x, -0.075, -0.071), (0.0004, 0.0005, 0.007))
for x in (0.015, 0.085):
    solid(None, ink, (x, -0.075, -0.071), (0.03, 0.0004, 0.0004))
copy("ASSEMBLY DETAIL     /     CONCEPT ONLY", -0.117, -0.094, 0.0058, orange)
copy("30 mm SHANK     /     3.5 mm LEAD", 0.235, -0.094, 0.0058, ink, "RIGHT")
light("Key", (-0.06, -0.16, 0.145), (0.04, 0, 0), 1.46, (1, 0.85, 0.67), 0.2, 0.055)
light("Rim", (0.15, -0.082, -0.098), (0.1, 0, 0), 0.62, (0.37, 0.64, 1), 0.18, 0.042)
scene.render.filepath = str(out / "A07.png")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "section.blend"), compress=True)
bpy.ops.render.render(write_still=True)
