"""Reopen the delivered negatives and verify staging in world space."""

from pathlib import Path
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import hypot, cos, radians, tan, pi

out = Path(__file__).resolve().parents[2] / "renders/voyage21"


def check_pods(s):
    def tree(o):
        return BVHTree.FromPolygons(
            [o.matrix_world @ v.co for v in o.data.vertices],
            [tuple(f.vertices) for f in o.data.polygons],
        )

    fixtures = {
        o: tree(o)
        for o in s.objects
        if o.name.startswith(("Lamp support", "Lamp face", "Lamp shroud"))
    }
    assert len(fixtures) == 30
    margin = min(
        9.75 * cos(pi / 96) - hypot(y, z) - x * tan(radians(1))
        for o in fixtures
        for x, y, z in (o.matrix_world @ v.co for v in o.data.vertices)
    )
    print("New pod margin at one degree", margin)
    assert margin > 0
    contacts = []
    for o in s.objects:
        if (
            o in fixtures
            or o.type != "MESH"
            or max((o.matrix_world @ Vector(v)).x for v in o.bound_box) < 60
            or min((o.matrix_world @ Vector(v)).x for v in o.bound_box) > 62
        ):
            continue
        mesh = tree(o)
        for part, t in fixtures.items():
            if mesh.overlap(t):
                contacts.append((part.name, o.name))
    print("Mount contacts", contacts)
    assert len(set(part for part, target in contacts)) == 6
    assert all(
        part.startswith("Lamp support") and target.startswith("Service collar")
        for part, target in contacts
    )
    collar = [ob for ob in s.objects if ob.name.startswith("Service collar")]
    assert len(collar) == 192
    tank_trees = [
        tree(o)
        for o in s.objects
        if o.name.startswith(("Working fluid ", "Cartridges"))
    ]
    for part in collar:
        mesh = tree(part)
        assert not any(mesh.overlap(other) for other in tank_trees), part.name


def check(name, count):
    bpy.ops.wm.open_mainfile(
        filepath=str(out / (name + ".blend")), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    s.frame_set(1)
    camera = s.camera
    fixed = camera.matrix_world.copy(), camera.data.lens, s.view_settings.exposure
    assert (s.frame_start, s.frame_end, s.render.fps) == (1, count, 24)
    lamps = [o for o in s.objects if o.type == "LIGHT"]
    sun = [o for o in lamps if o.data.type == "SUN"]
    assert len(sun) == (
        2 if name in ("release", "ignite") else 1 if name == "alone" else 0
    )
    if name == "alone":
        check_pods(s)
        assert (
            abs(sun[0].data.energy - 126000 / 85 / s["distance_flown_AU"] ** 2) < 1e-6
        )
    if name in ("alone", "burn", "stern", "depart"):
        print(name, s["peak_K"], s["distance_flown_AU"])
        assert s.world.node_tree.nodes["Background"].inputs[1].default_value == 0
        assert len([o for o in lamps if o.data.type == "SPOT"]) == 22
        assert (
            len(
                [
                    o
                    for o in s.objects
                    if o.name.startswith("Radiator fin ")
                    and o.material_slots[1].material.name.startswith("Thermal faces")
                ]
            )
            == 8
        )
    if name == "ignite":
        axis = Vector((1, 0, 0))
        centre = (s.objects["Earth"].location - camera.location).normalized()
        print("Plume axis dot nadir", centre.dot(axis))
        assert centre.dot(axis) < cos(radians(70 + 5))
    if name in ("release", "depart"):
        assert not any(o.name.startswith("Outlet.") for o in s.objects)
    root = s.objects["Orion | reference frame"]
    for f in range(1, count + 1):
        s.frame_set(f)
        assert (
            camera.matrix_world,
            camera.data.lens,
            s.view_settings.exposure,
        ) == fixed
        p = root.matrix_world.translation
        t = (f - 1) / 24
        expected = {
            "release": 12 - 14 * t,
            "ignite": 26 - 14 * t - 0.4903325 * max(0, t - 1) ** 2,
            "depart": -110 * t,
        }.get(name, 0)
        assert abs(p.x - expected) < 0.0002
        assert (
            s.objects["Forward geometric screen"].matrix_world.translation - p
        ).length < 1e-4
        if name == "ignite":
            assert all(
                (o.data.energy > 0) == (f >= 25)
                for o in lamps
                if o.name.startswith("Startup spill")
            )
            assert (
                hypot(camera.location.y, camera.location.z)
                > (camera.location.x - p.x) * tan(radians(5)) + 4
            )
        if name == "release":
            assert (camera.location - p - Vector((57, 0, 0))).length > 160
        if name == "alone":
            assert sum(
                o.data.energy > 0 for o in lamps if o.data.type == "SPOT"
            ) == sum(
                n for a, n in [(19, 2), (38, 4), (53, 4), (70, 6), (89, 6)] if f >= a
            )
    print("Validated", name, count, flush=True)


for take, n in dict(
    release=168, alone=144, ignite=96, burn=86, stern=93, depart=132
).items():
    if "--partial" not in sys.argv or (out / (take + ".blend")).is_file():
        check(take, n)
