"""Blender 5.2. Build the selected mission at 1 BU/m and photograph it."""

import json, sys
from math import tau
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
from probe_mission import build
from probe_magnetic_shield import windings, LAYOUTS
from film.geometry.finishes import coat

design = json.loads((ROOT / "mission_design.json").read_text())
assert design["nose_diameter_m"] == 19.5 and design["drive"] == "fictional converter"
report, q, parts = build(design["nose_diameter_m"])
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.unit_settings.system = "METRIC"
s.render.engine = "CYCLES"
s.cycles.samples = 12
s.cycles.max_bounces = 4
s.cycles.use_denoising = True
s.render.image_settings.color_mode = "RGB"
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Deep space")
s.world.use_nodes = True
tree = s.world.node_tree
bg = tree.nodes.get("Background")
mix = tree.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.24, 0.32, 0.46, 1)
mix.inputs[2].default_value = (0.004, 0.009, 0.018, 1)
tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs[0], mix.inputs[0])
tree.links.new(mix.outputs[0], bg.inputs[0])
s.view_settings.look = "AgX - Medium High Contrast"


def group(name):
    c = bpy.data.collections.new(name)
    s.collection.children.link(c)
    return c


def finish(name, rgb, pitch=None, metal=0.52):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    coat(name, rgb, metal, 0.34, 14, 0.001, 0.12)
    if pitch:
        # Flush surface markings only. No added thickness on the flight meshes.
        t = m.node_tree
        bs = t.nodes["Principled BSDF"]
        pos = t.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        coord = t.nodes.new("ShaderNodeSeparateXYZ")
        t.links.new(pos, coord.inputs[0])

        def op(mode, a, b):
            n = t.nodes.new("ShaderNodeMath")
            n.operation = mode
            t.links.new(a, n.inputs[0])
            if isinstance(b, (int, float)):
                n.inputs[1].default_value = b
            else:
                t.links.new(b, n.inputs[1])
            return n.outputs[0]

        def stripe(axis, step, width):
            return op("LESS_THAN", op("FLOORED_MODULO", axis, step), width)

        x, y, z = coord.outputs
        mask = stripe(x, pitch, 0.06)
        if name == "Screen":
            radius = op(
                "SQRT", op("ADD", op("MULTIPLY", y, y), op("MULTIPLY", z, z)), 0
            )
            mask = op(
                "MAXIMUM",
                stripe(radius, 1.58, 0.04),
                stripe(op("ARCTAN2", y, z), 0.2617994, 0.005),
            )
        if name == "Ceramic":
            mask = op("MAXIMUM", mask, stripe(op("ARCTAN2", y, z), tau / 32, 0.005))
        if name == "Heat rejection":
            mask = op("MAXIMUM", mask, stripe(x, 4.15, 0.095))
        tint = t.nodes.new("ShaderNodeMixRGB")
        t.links.new(mask, tint.inputs[0])
        t.links.new(bs.inputs[0].links[0].from_socket, tint.inputs[1])
        tint.inputs[2].default_value = (0.022, 0.032, 0.043, 1)
        t.links.new(tint.outputs[0], bs.inputs[0])
        # Edge relief in the surface normals preserves the measured geometry.
        relief = t.nodes.new("ShaderNodeBump")
        relief.invert = True
        relief.inputs["Distance"].default_value = 0.012
        relief.inputs["Strength"].default_value = 0.55
        t.links.new(mask, relief.inputs["Height"])
        t.links.new(bs.inputs["Normal"].links[0].from_socket, relief.inputs["Normal"])
        t.links.new(relief.outputs[0], bs.inputs["Normal"])
        if name.startswith("Cell ") or name == "Screen":
            # Contrast bands sit just inside the capsule shoulders or screen rim.
            bands = t.nodes.new("ShaderNodeMixRGB")
            if name == "Screen":
                band = op("GREATER_THAN", radius, 9.43)
            else:
                start = 41.1 if name.endswith("A") else 61.3
                station = op("ABSOLUTE", op("SUBTRACT", x, start + 9.9), 0)
                band = op(
                    "LESS_THAN", op("ABSOLUTE", op("SUBTRACT", station, 7.85), 0), 0.135
                )
            t.links.new(band, bands.inputs[0])
            t.links.new(tint.outputs[0], bands.inputs[1])
            bands.inputs[2].default_value = (0.085, 0.12, 0.155, 1)
            t.links.new(bands.outputs[0], bs.inputs[0])
    return m


white = finish("Ceramic", (0.83, 0.79, 0.69), 1.5, 0.24)
screen = finish("Screen", (0.29, 0.32, 0.35), 1)
dark = finish("Structure", (0.13, 0.18, 0.23), 1.2)
steel = finish("Titanium", (0.58, 0.65, 0.71))
amber = finish("Copper", (0.98, 0.34, 0.059))
blue = finish("Coolant blue", (0.055, 0.54, 0.69))
cells = [
    finish("Cell " + tag, color, 3.3)
    for tag, color in [("A", (0.45, 0.68, 0.74)), ("B", (0.19, 0.4, 0.51))]
]
fin = finish("Heat rejection", (0.41, 0.152, 0.068), 0.415)
foil = finish("Source bays", (0.78, 0.45, 0.13), 0.65)
frame = group("01   Screen and load path")
brake = group("02   Fore engines and feeds")
skin = group("03   Pressure shell and warm panel")
storage = group("04   Split tanks")
systems = group("05   Source and distribution")
thermal = group("06   Radiators and cooling")
drive = group("07   Aft converter")
trial = group("Trial   Habitat windings")
sensors = group("Trial   Service head envelopes")
opened = []


def mesh(part, c, m):
    name, v, f = part
    data = bpy.data.meshes.new(name)
    data.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, data)
    c.objects.link(ob)
    data.materials.append(m)
    if c != thermal or not name.startswith("Radiator"):
        data.set_sharp_from_angle(angle=0.58)
        for p in data.polygons:
            p.use_smooth = True
    return ob


mesh(q["nose"], frame, screen)
mesh(q["core"], frame, dark)
mesh(q["shell"], skin, white)
for item in q["tanks"] + q["fins"] + parts:
    name, v, f = item
    tag = name.split()[0]
    c, m = systems, steel
    if tag == "Working":
        c, m = storage, cells[int(name.endswith("B"))]
    elif tag == "Radiator":
        c, m = thermal, fin
    elif tag in ("Rail", "H1", "aft", "fore", "Pin", "Arm"):
        c, m = frame, steel
    elif tag in ("Housing", "Source", "Fluid"):
        c, m = brake, blue if tag == "Fluid" else amber
    elif name == "Warm panel":
        c, m = skin, white
    elif name in ("Partner", "Cartridges"):
        m = foil if name == "Cartridges" else dark
    elif tag in ("Engine", "Mount", "Web", "Injector"):
        c, m = drive, amber if tag == "Mount" else dark
    elif tag in ("Coolant", "Hot", "Pump", "Warm"):
        c, m = thermal, blue
    elif tag in ("Header", "Valve", "Trunk", "Bypass", "Cartridge"):
        m = amber
    ob = mesh(item, c, m)
    if tag in ("Working", "Radiator") and sum(p.y for p in v) < 0:
        opened.append(ob)
for zone in LAYOUTS["wrap"]:
    for part in windings(zone):
        mesh(part, trial, amber if zone == "barrel" else blue)
for zone, row in report["service_layout"].items():
    for i, head in enumerate(row["sensors"]):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=16, ring_count=8, radius=0.065, location=head["position"]
        )
        o = bpy.context.object
        o.name = f"{zone} / bus {head['bus']} / {i+1}"
        o.rotation_euler = Vector(head["axis"]).to_track_quat("Z", "Y").to_euler()
        o.data.materials.append([blue, amber][head["bus"]])
        s.collection.objects.unlink(o)
        sensors.objects.link(o)
assert len(sensors.objects) == 82


def check_winding_views(zones):
    """Check only the extra occlusion caused by adding the trial windings."""
    # The probe meshes store vertices in ship coordinates with identity transforms.
    trees = [
        BVHTree.FromPolygons(
            [v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]
        )
        for o in trial.objects
    ]
    clearance = min(
        tree.find_nearest(head.location)[3] - 0.065
        for tree in trees
        for head in sensors.objects
    )
    print(f"Minimum camera to winding clearance: {clearance:.4f} m")
    for zone, layout in zones.items():
        remaining = [[0, 0] for _ in layout["targets"]]
        blocked = total = 0
        for head in layout["sensors"]:
            origin = Vector(head["position"])
            for index in head["pixels"]:
                target = int(index)
                ray = Vector(layout["targets"][target]) - origin
                total += 1
                if any(
                    tree.ray_cast(origin, ray.normalized(), ray.length)[0] is not None
                    for tree in trees
                ):
                    blocked += 1
                else:
                    remaining[target][head["bus"]] += 1
        print(
            f"{zone}: {blocked}/{total} rays blocked, minimum {min(map(min,remaining))} per bus"
        )


check_winding_views(report["service_layout"])
with bpy.data.libraries.load(str(ROOT / "models/habitat-tour/Orion-Ascent.blend")) as (
    src,
    dst,
):
    dst.collections = [
        n for n in src.collections if n.startswith(tuple(f"D{i} " for i in range(1, 7)))
    ]
decks = group("08   Crew decks")
for col in dst.collections:
    decks.children.link(col)
plugs = [o for o in decks.all_objects if o.name.startswith("Closed plug")]
assert len(plugs) == 2
bpy.context.view_layer.update()
for o in list(decks.all_objects):
    if o.name.startswith(("Closed plug", "Plug ", "LATCHED", "Gate proxy")):
        o.hide_render = o.hide_viewport = False
        o.hide_set(False)
assert all(not o.hide_render for o in plugs)
for power, color, direction in [
    (6, (1, 0.86, 0.69), (-1, -0.6, 1)),
    (4, (0.46, 0.74, 1), (0.4, 1, 0.65)),
    (1.6, (0.6, 0.8, 1), (0.8, -1, -0.35)),
]:
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = power
    data.angle = 0.09
    data.color = color
    lamp = bpy.data.objects.new("Sun", data)
    lamp.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    s.collection.objects.link(lamp)

out = ROOT / "docs/evidence/current"
out.mkdir(parents=True, exist_ok=True)


def shoot(name, eye, target, width, height, scale=None):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    s.collection.objects.link(cam)
    s.camera = cam
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    data.clip_end = 1000
    if name == "decks":
        data.clip_start = 57.8
    data.lens = 51
    if name == "Orion":
        cam.rotation_euler.rotate_axis("Z", 0.09)
        data.lens = 58
    if scale:
        data.type = "ORTHO"
        data.ortho_scale = scale
    s.render.resolution_x = width
    s.render.resolution_y = height
    s.render.filepath = str(out / (name + ".png"))
    if "--draft" in sys.argv:
        s.render.resolution_percentage = 25
        s.cycles.samples = 2
        s.render.filepath = "/tmp/orion-" + name + ".png"
    if name == "Orion" or "--hero-only" not in sys.argv:
        bpy.ops.render.render(write_still=True)
    return cam


def visible(c, on):
    c.hide_render = c.hide_viewport = not on


visible(sensors, False)
visible(trial, False)
shoot("profile", (57.5, -180, 0), (57.5, 0, 0), 3000, 600, 125)
visible(sensors, True)
shoot("service", (135, -45, 21), (96, 0, 0), 2000, 1000, 49)
visible(sensors, False)
visible(trial, True)
shoot("windings", (5, -65, 23), (30, 0, 0), 2100, 1050, 49)
visible(trial, False)
visible(skin, False)
for o in opened:
    o.hide_render = True
shoot("structure", (57.5, -180, 0), (57.5, 0, 0), 3000, 600, 125)
visible(frame, False)
visible(brake, False)
visible(storage, False)
visible(systems, False)
shoot("decks", (29.5, -60, 0), (29.5, 0, 0), 2200, 1240, 24)
visible(frame, True)
visible(brake, True)
visible(storage, True)
visible(systems, True)
for o in opened:
    o.hide_render = False
visible(skin, True)
# Main illustration combines both experimental layouts.
visible(sensors, True)
visible(trial, True)
mix.inputs[1].default_value = (0.075, 0.12, 0.21, 1)
for lamp, energy, direction in zip(
    [obj for obj in s.collection.objects if obj.type == "LIGHT"],
    [7.8, 8.5, 0.82],
    [(-0.65, -0.28, 1), (0.4, 1, 0.48), (0.8, -1, -0.35)],
    strict=True,
):
    lamp.data.energy = energy
    lamp.data.angle = 0.045
    lamp.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
s.cycles.samples = 96
s.cycles.max_bounces = 7
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.012
s.cycles.adaptive_min_samples = 12
s.render.filter_size = 1.15
shoot("Orion", (-73, -101, 57), (41, 0, -2.5), 5120, 2160)
s.render.filepath = "//Orion.png"
if "--draft" not in sys.argv:
    # Lightweight README copy from the same render buffer.
    s.render.image_settings.file_format = "WEBP"
    s.render.image_settings.quality = 94
    bpy.data.images["Render Result"].save_render(str(out / "Orion.webp"), scene=s)
    s.render.image_settings.file_format = "PNG"
    folder = ROOT / "models/current"
    folder.mkdir(exist_ok=True)
    # Store the three phase stills as camera and shader settings in the scene.
    from render_radiators import install
    install(s)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(folder / "Orion.blend"), compress=True, relative_remap=False
    )
