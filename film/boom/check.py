"""Reopen the delivered set. Distances are in ship coordinates, metres."""

import sys
import bpy
import numpy as np
from pathlib import Path
from math import cos, pi, tan
from mathutils.bvhtree import BVHTree

locked = "--locked" in sys.argv
out = Path(__file__).resolve().parents[2] / ("renders/voyage17" if locked else "renders/voyage15")
bpy.ops.wm.open_mainfile(filepath=str(out / "boom.blend"))
s = bpy.context.scene
s.frame_set(1)
base, head, scope, left, right = [
    s.objects[k]
    for k in ("L01 | Spine saddle", "L01 | Lift", "L01 | Beam director", "Cover | -1", "Cover | 1")
]
assert head.parent == base and scope.parent == head and base.parent is None
assert (s.frame_start, s.frame_end, s.render.fps) == (1, 264, 24)
shots = (
    [
        (1, "Bow and spine"),
        (44, "Clear the lip"),
        (102, "Cover travel"),
        (169, "The catch"),
        (192, "Behind the screen"),
    ]
    if locked
    else [(1, "01  /  Above the rim"), (97, "02  /  Aperture"), (169, "03  /  Behind the shield")]
)
assert sorted((m.frame, m.camera.name) for m in s.timeline_markers) == shots
assert all(o.data.body.isascii() for o in s.objects if o.type == "FONT" and not o.override_library)


def transform(points, matrix):
    m = np.asarray(matrix)
    return points @ m[:3, :3].T + m[:3, 3]


def vertices(o):
    mesh = o.to_mesh()
    p = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", p.ravel())
    o.to_mesh_clear()
    return transform(p, o.matrix_world)


def envelope(parent, exclude=()):
    items = set(parent.children_recursive) - set(exclude)
    p = np.concatenate([vertices(o) for o in items if o.type in ("MESH", "CURVE", "FONT")])
    return transform(p, parent.matrix_world.inverted())


disk = vertices(s.objects["Forward geometric screen"])
radius = np.hypot(*disk[:, 1:].T).max()
back = disk[:, 0].max()
assert abs(radius - 9.75) < 1e-4 and abs(back - 0.22) < 1e-4


# Conservative shadow of a 96-sided disk for the project's 1-degree envelope.
def margin(p):
    return radius * cos(pi / 96) - np.max(np.hypot(*p[:, 1:].T) + p[:, 0] * tan(pi / 180))


fixed = transform(envelope(base, head.children_recursive), base.matrix_world)
carriage = envelope(head, scope.children_recursive)
column = carriage[carriage[:, 2] < -1.3]
cradle = carriage[carriage[:, 2] >= -1.3]
barrel = envelope(scope, left.children_recursive + right.children_recursive)
covers = [envelope(o) for o in (left, right)]


# Inner slide swept prism. Check against each fixed saddle member, including
# the angled stays at the bottom of the mast.
def prism(lo, hi):
    corners = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return BVHTree.FromPolygons(corners, faces)


rod = transform(column, head.matrix_world)
shaft = prism(rod.min(0), rod.max(0) + [0, 0, 3.63])
for o in set(base.children_recursive) - set(head.children_recursive):
    if o.type == "MESH":
        mesh = o.data
        tree = BVHTree.FromPolygons(
            [o.matrix_world @ v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]
        )
        assert not shaft.overlap(tree), o.name

z = []
stowed = []
raised = []
limits = []
shutter = []

lo = np.full(3, np.inf)
hi = -lo
for f in range(1, 265):
    s.frame_set(f)
    assert s.camera.name == next(name for frame, name in reversed(shots) if frame <= f)
    z.append(head.matrix_world.translation.z)
    director = transform(barrel, scope.matrix_world)
    platform = transform(cradle, head.matrix_world)
    doors = np.concatenate([transform(a, o.matrix_world) for a, o in zip(covers, (left, right))])
    relative = transform(doors, scope.matrix_world.inverted())
    assert np.hypot(*relative[:, 1:].T).max() < 0.916 * cos(pi / 128)
    assert relative[:, 0].min() > -1.346 and relative[:, 0].max() < -1.271
    assert abs(left.location.y + right.location.y) < 1e-6
    assert 0 <= right.location.y < 0.406
    if right.location.y > 1e-6:
        assert abs(z[-1] - 11.68) < 1e-5 and abs(scope.rotation_euler.y) < 1e-6
        shutter.append(f)
    if 139 <= f <= 169:
        assert min(abs(relative[:, 1])) > 0.398
        raised.append(min(director[:, 2].min(), platform[:, 2].min()) - radius)
    if f <= 5 or f >= 256:
        stowed.append(min(margin(p) for p in (fixed, platform, director, doors, rod)))
    limits.append(
        min(director[:, 0].min(), platform[:, 0].min(), doors[:, 0].min(), rod[:, 0].min()) - back
    )
    assert platform[:, 2].min() > fixed[:, 2].max()
    for part in (director, platform, doors):
        lo = np.minimum(lo, part.min(0))
        hi = np.maximum(hi, part.max(0))
    eye = s.camera.matrix_world.translation
    if f >= 256:
        # Even with parallax the last camera cannot see the stored unit.
        points = np.concatenate([director, platform, doors, rod, fixed])
        rays = points - np.asarray(eye)
        hits = np.asarray(eye) - rays * eye.x / rays[:, 0:1]
        assert np.hypot(*hits[:, 1:].T).max() < radius * cos(pi / 96)
# Swept boxes for the moving rod and for the equipment above it. Use the
# evaluated geometry for the library arms as their axes are oblique.
sweep = prism(lo, hi)
library = [o for o in s.objects if o.type == "MESH" and o.data.library]
assert len(library) > 0
for o in library:
    points = vertices(o)
    if np.any(points.min(0) > hi) or np.any(points.max(0) < np.minimum(lo, rod.min(0))):
        continue
    mesh = o.to_mesh()
    tree = BVHTree.FromPolygons(points.tolist(), [p.vertices[:] for p in mesh.polygons])
    o.to_mesh_clear()
    assert not sweep.overlap(tree) and not shaft.overlap(tree), o.name
print("Checked moving equipment against", len(library), "linked meshes")
assert min(stowed) > 0.5 and min(raised) > 0.6 and min(limits) > 3

assert np.all(np.diff(z[:96]) >= 0) and np.all(np.diff(z[168:]) <= 0)
assert abs(z[0] - z[-1]) < 1e-6 and abs(max(z) - min(z) - 3.63) < 1e-5
assert (shutter[0], shutter[-1]) == (101, 183)
print("264 frames. Shutters part on frames", shutter[0], "through", shutter[-1])
print(
    "Minimum axial gap to disk %.3f m, parked margin %.3f m, raised platform %.3f m"
    % (min(limits), min(stowed), min(raised))
)
print(
    "Travel %.3f m, peak speed %.3f m/s, peak acceleration %.3f m/s^2"
    % (max(z) - min(z), max(abs(np.diff(z))) * 24, max(abs(np.diff(z, 2))) * 24**2)
)
