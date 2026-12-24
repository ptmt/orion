"""Orion at departure cutoff. Render the foreground and export the camera for the sky and ion passes."""

import argparse
import json
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for folder in (
    "film/cinema",
    "film/assembly",
    "film/performance",
    "film/draft",
    "tools",
    "film/stern",
):
    sys.path.insert(0, str(ROOT / folder))

from mesh import export_mesh
from telemetry import cutoff
from radiator_light import rgb
from space import Deep, ease, weather

OUT = ROOT / "renders/stern"
FPS, FRAMES = 24, 144


def radiators(peak):
    # Keep the original joint mask and the axial temperature gradient.
    for bank in "AB":
        tree = bpy.data.materials["Thermal faces " + bank].node_tree
        tree.animation_data_clear()
        for stop in tree.nodes["Color Ramp"].color_ramp.elements:
            stop.color = (*rgb(peak * (1 - stop.position * 50 / 1300)), 1)
        bs = tree.nodes["Principled BSDF"]
        tree.links.new(
            tree.nodes["Bump"].inputs["Height"].links[0].from_socket,
            bs.inputs["Emission Strength"],
        )


def hardware(k):
    """Seams on the existing blade meshes and film dressing on the aft annulus."""
    seams, bolts, rails, lights = [], [], [], []
    for j in range(8):
        vs = bpy.data.objects[f"Radiator fin {j+1}"].data.vertices
        a, b, c, d = (vs[i].co.lerp(vs[i + 4].co, 0.5) for i in range(4))
        rails.extend(((d, c, 0.066), (a, b, 0.085)))
        for i in range(8):
            root, edge = a.lerp(b, i / 7), d.lerp(c, i / 7)
            seams.append((root, edge, 0.063))
            for f in (0.08, 0.52, 0.97):
                bolts.append(
                    (root.lerp(edge, f - 0.017), root.lerp(edge, f + 0.017), 0.09)
                )
        for i in range(1, 5):
            rails.append((a.lerp(d, i / 5), b.lerp(c, i / 5), 0.029))

    def at(x, r, i):
        angle = tau * i / 96
        return Vector((x, r * cos(angle), r * sin(angle)))

    for i in range(96):
        for x, r in (
            (111, 3.26),
            (113.9, 3.26),
            (114.6, 3.22),
            (114.61, 2.45),
            (114.59, 2.12),
        ):
            rails.append((at(x, r, i), at(x, r, i + 1), 0.055))
        bolts.append((at(114.6, 3.06, i), at(114.69, 3.06, i), 0.062))
        if i % 4 == 0:
            seams.append((at(114.6, 2.13, i), at(114.6, 3.25, i), 0.062))
            rails.append((at(111, 3.25, i), at(114.6, 3.25, i), 0.06))
        if i % 12 == 0:
            lights.append((at(114.66, 2.67, i + 1), at(114.66, 2.67, i + 2), 0.028))
    k.bars("Panel dividers", seams, k.dark)
    k.bars("Edge rails", rails, k.steel)
    k.bars("Fasteners", bolts, k.metal((0.49, 0.32, 0.2), 0.35))
    k.bars("Aft markers", lights, k.mat((1, 0.33, 0.08), glow=0.16))


def outlet(k):
    """Faint, stationary plasma at the annular outlet. Art direction only."""
    for radius, thickness, strength in ((2.33, 0.024, 0.023), (2.92, 0.048, 0.039)):
        rim = []
        for i in range(240):

            def at(j):
                a = tau * j / 240
                return (114.69, radius * cos(a), radius * sin(a))

            rim.append((at(i), at(i + 1), thickness))
        k.bars("Outlet glow", rim, k.mat((0.23, 0.62, 1), glow=strength))
    for i in range(12):
        a = tau * i / 12
        data = bpy.data.lights.new("Outlet spill", "POINT")
        data.energy, data.color, data.shadow_soft_size = 0.15, (0.25, 0.58, 1), 0.44
        k.add(bpy.data.objects.new("Outlet spill", data)).location = (
            114.99,
            2.67 * cos(a),
            2.67 * sin(a),
        )


def build(row, long_take):
    k = Deep()
    weather(k)
    radiators(row["hot_K"])
    hardware(k)
    if long_take:
        outlet(k)
    # Film lighting, scaled for the long exposure needed for the dark red fins.
    k.s.world.node_tree.nodes["Math"].inputs[1].default_value = -0.00008
    k.s.world.node_tree.nodes["Math"].inputs[2].default_value = 0.00008
    k.sun((-0.65, -0.4, 0.7), 0.052, 0.11).data.color = (0.50, 0.72, 1)
    k.sun((0.65, 0.85, 0.32), 0.013, 0.09).data.color = (0.46, 0.64, 1)
    lamps = []
    for x in (20, 39, 61.1, 81.4):
        for i in range(6):
            a = tau * (i + 0.25) / 6
            p = Vector((x, 8.19 * cos(a), 8.19 * sin(a)))
            lamps.append((p, p + Vector((0.18, 0, 0)), 0.055))
            light = bpy.data.lights.new("Inspection", "POINT")
            light.energy, light.color, light.shadow_soft_size = (
                1.8,
                (0.72, 0.88, 1),
                0.1,
            )
            k.add(bpy.data.objects.new("Inspection", light)).location = p + Vector(
                (0.09, 0.3 * cos(a), 0.3 * sin(a))
            )
    k.bars("Inspection lamps", lamps, k.mat((0.65, 0.84, 1), glow=0.6))
    k.lens(31)

    def update(t, frame):
        v = (frame - 1) / (FRAMES - 1)
        u = 0.35 * v + 0.65 * ease(v)
        k.look(
            (
                150 - 6 * u,
                (-7.5 - 39.5 * u) if long_take else (-5 - 42 * u),
                1.8 + 10 * u,
            ),
            (96 - 14 * u, -1.5 + 1.5 * u, -0.7 - 2 * u),
        )
        k.cam.rotation_euler.rotate_axis("Z", 0.045 - 0.12 * u)

    k.bake(FRAMES / FPS, FPS, update)
    return k.s


def main():
    global OUT, FRAMES
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--frames", type=int, nargs="+")
    parser.add_argument("--metal", action="store_true")
    parser.add_argument("--long", action="store_true")
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    row = cutoff()
    if args.long:
        FRAMES = 20 * FPS
        OUT = OUT / "long"
    if args.width is None:
        args.width = 3840 if args.long else 1280
    if args.step < 1:
        parser.error("--step must be positive")
    s = build(row, args.long)
    r = s.render
    r.engine = "CYCLES"
    if args.metal:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        s.cycles.device = "GPU"
    s.cycles.samples = args.samples
    if args.long:
        s.cycles.adaptive_min_samples = 3
        s.cycles.adaptive_threshold = 0.045
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.sample_clamp_indirect = 0.18
    r.use_persistent_data = True
    r.use_motion_blur, r.motion_blur_shutter = True, 0.45
    r.resolution_x, r.resolution_y = args.width, round(args.width / 4.8) * 2
    r.resolution_percentage = 100
    r.film_transparent = True
    r.image_settings.media_type = "MULTI_LAYER_IMAGE"
    r.image_settings.color_depth = "32"
    s.view_layers[0].use_pass_z = True
    s.view_settings.exposure = 5
    folder = OUT / "plates"
    folder.mkdir(parents=True, exist_ok=True)
    r.filepath = str(folder / "####")
    cameras = {}
    for frame in range(1, FRAMES + 1):
        s.frame_set(frame)
        cameras[frame] = [list(v) for v in s.camera.matrix_world.inverted()]
    (OUT / "camera.json").write_text(
        json.dumps(
            dict(
                beta=row["beta"],
                hot_K=row["hot_K"],
                fps=FPS,
                focal=s.camera.data.lens / s.camera.data.sensor_width,
                poses=cameras,
            )
        )
    )
    s.frame_set(1)
    if args.long:
        export_mesh(s, OUT / "triangles.bin")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Orion-stern.blend"), compress=True)
    todo = args.frames or [*range(1, FRAMES, args.step), FRAMES]
    for frame in todo:
        s.frame_set(frame)
        r.filepath = str(folder / f"{frame:04d}.exr")
        if args.resume and Path(r.filepath).exists():
            continue
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
