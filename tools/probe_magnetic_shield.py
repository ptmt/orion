"""Blender surface contact and radiator views for the habitat winding trial."""

from pathlib import Path
import sys, json
import bpy
from math import hypot, cos, pi
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_mission import build, layout, warm_view, tube, basis, X
from magnetic_shield import ZONES, COILS, OUT, LAYOUTS, stock


def windings(zone):
    left, right, a, b = ZONES[zone]
    for i in range(COILS):
        radial, _ = basis(15 + i * 360 / COILS)
        points = [
            x * X + r * radial
            for x, r in ((left, a), (left, b), (right, b), (right, a))
        ]
        for j, (p, q) in enumerate(zip(points, points[1:] + points[:1])):
            yield tube(f"{zone} {i} {j}", p, q, 0.07)


def review(q, coils):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_WORKBENCH"
    s.world = bpy.data.worlds.new("Slate")
    s.world.color = (0.012, 0.022, 0.04)
    sh = s.display.shading
    sh.background_type = "WORLD"
    sh.color_type = "OBJECT"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    cam = bpy.data.objects.new("Review", bpy.data.cameras.new("Review"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 55
    cam.location = (-7, -80, 33)
    cam.rotation_euler = (
        (Vector((30, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    s.render.resolution_x = 1440
    s.render.resolution_y = 720
    s.render.resolution_percentage = 100

    def add(part, color):
        name, v, f = part
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(v, [], f)
        obj = bpy.data.objects.new(name, mesh)
        obj.color = (*color, 1)
        s.collection.objects.link(obj)

    add(q["shell"], (0.36, 0.43, 0.48))
    add(q["core"], (0.12, 0.18, 0.23))
    for tank in q["tanks"]:
        if tank[0].endswith("A") and sum(v.y for v in tank[1]) >= 0:
            add(tank, (0.08, 0.32, 0.38))
    for zone in LAYOUTS["wrap"]:
        for piece in coils[zone]:
            add(piece, (0.98, 0.44, 0.06) if zone == "barrel" else (0.18, 0.83, 0.88))
    s.render.use_stamp = True
    for prop in s.render.bl_rna.properties:
        if prop.identifier.startswith("use_stamp_"):
            setattr(s.render, prop.identifier, False)
    s.render.use_stamp_note = True
    s.render.stamp_font_size = 22
    s.render.stamp_note_text = "ORION   /   HABITAT WINDINGS   /   FORE  +  BARREL  +  AFT    /    NEAR TANKS HIDDEN"
    s.render.filepath = str(OUT / "magnetic-wrap.png")
    bpy.ops.render.render(write_still=True)


def probe():
    _, q, parts = build(19.5)
    obstacles = [q["nose"], q["keepout"], q["core"], *q["guarded"], *q["fins"], *parts]
    trees = {part[0]: layout.tree([part]) for part in obstacles}
    coils = {name: list(windings(name)) for name in ZONES}
    zones = {}
    for name, pieces in coils.items():
        tree = layout.tree(pieces)
        hits = [key for key, other in trees.items() if tree.overlap(other)]
        residual = q["D"] / 2 * cos(pi / 96) - max(
            hypot(p.y, p.z) + layout.TA * p.x for _, verts, _ in pieces for p in verts
        )
        zones[name] = dict(contacts=hits, shadow_m=residual, **stock(name))
    scenarios = {}
    for label in ("barrel", "wrap"):
        pieces = [p for name in LAYOUTS[label] for p in coils[name]]
        scenarios[label] = dict(
            warm_view=warm_view(obstacles + pieces),
            sky=layout.sky(q, False, 18, 96, parts + pieces),
        )
    review(q, coils)
    return dict(diameter_m=q["D"], zones=zones, scenarios=scenarios)


if __name__ == "__main__":
    result = probe()
    print(result)
    (OUT / "magnetic-fit.json").write_text(json.dumps(result, indent=2) + "\n")
