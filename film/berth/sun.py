"""One Sun over Earth and cold Orion. Render with Blender 5.2 in background mode."""

import argparse
import sys
from math import cos, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
for folder in ("cinema", "assembly", "performance", "draft", "environments"):
    sys.path.insert(0, str(ROOT / "film" / folder))
from space import Deep, weather
from orbit import RADIUS, ALTITUDE, image, shell

OUT = ROOT / "renders/sun"
FPS, COUNT = 24, 144
AZIMUTH, ELEVATION = radians(100), radians(31)
SUN = Vector((sin(AZIMUTH) * cos(ELEVATION), cos(AZIMUTH) * cos(ELEVATION), sin(ELEVATION)))


def earth(scene):
    root = bpy.data.objects.new("Earth / 420 km orbit", None)
    scene.collection.objects.link(root)
    root.location.z = -(RADIUS + ALTITUDE)
    root.rotation_mode = "QUATERNION"
    orientation = Quaternion((0, 1, 0), radians(107)) @ Quaternion((0, 0, 1), radians(21))
    for f in (1, COUNT):
        root.rotation_quaternion = Quaternion((1, 0, 0), (f - 1) * 7200 / (FPS * RADIUS)) @ orientation
        root.keyframe_insert("rotation_quaternion", frame=f)
    _, n = shell("Surface / water & land", 0, root)
    day = image(n, "8k_earth_daymap.jpg")
    # Low red reflectance separates the ocean from most of the terrain.
    red = n("SeparateColor", ("Color", day)).outputs[0]
    roughness = n(
        "MapRange",
        ("Value", red),
        ("From Min", 0.006),
        ("From Max", 0.048),
        ("To Min", 0.22),
        ("To Max", 0.73),
    ).outputs[0]
    pigment = n("HueSaturation", ("Color", day), ("Value", 0.34), ("Saturation", 0.86))
    water = n("BsdfPrincipled", ("Base Color", pigment.outputs[0]), ("Roughness", roughness), ("IOR", 1.333))
    n("OutputMaterial", ("Surface", water.outputs[0]))
    _, n = shell("Clouds / 7 km", 7000, root)
    cover = image(n, "8k_earth_clouds.jpg")
    cover.node.image.colorspace_settings.name = "Non-Color"
    noise = n(
        "TexNoise",
        ("Vector", n("TexCoord").outputs["Generated"]),
        ("Scale", 2100),
        ("Detail", 7),
        ("Roughness", 0.63),
        ("Distortion", 0.42),
    ).outputs[0]
    offset = n("Math", (0, noise), (1, 1.3), (2, -0.65))
    offset.operation = "MULTIPLY_ADD"
    mask = n("Math", (0, cover), (1, offset.outputs[0]))
    alpha = n("MapRange", ("Value", mask.outputs[0]), ("From Min", 0.27), ("From Max", 0.83))
    white = n("BsdfDiffuse", ("Color", (0.8, 0.82, 0.84, 1)))
    mix = n("MixShader", (0, alpha.outputs[0]), (1, n("BsdfTransparent").outputs[0]), (2, white.outputs[0]))
    n("OutputMaterial", ("Surface", mix.outputs[0]))
    # Approximate atmosphere. The limb, ocean and clouds all receive the scene Sun.
    height, depth = 24000, 0.048
    _, n = shell("Air / %d m" % height, height, root)
    mu = n("LayerWeight", ("Blend", 0.5)).outputs["Facing"]
    path = n("Math", (0, 1.001), (1, mu))
    path.operation = "SUBTRACT"
    opacity = n("Math", (0, depth), (1, path.outputs[0]))
    opacity.operation = "DIVIDE"
    opacity.use_clamp = True
    fade = n("MapRange", ("Value", path.outputs[0]), ("From Min", 0.003), ("From Max", 0.085))
    veil = n("Math", (0, opacity.outputs[0]), (1, fade.outputs[0]))
    veil.operation = "MULTIPLY"
    scat = n("BsdfDiffuse", ("Color", (0.085, 0.305, 0.85, 1)))
    shader = n(
        "MixShader", (0, veil.outputs[0]), (1, n("BsdfTransparent").outputs[0]), (2, scat.outputs[0])
    )
    n("OutputMaterial", ("Surface", shader.outputs[0]))


def trim(k):
    # All fittings reflect sunlight, including the radiator perimeter and the nameplate.
    rails, joints = [], []
    for j in range(8):
        vs = bpy.data.objects[f"Radiator fin {j+1}"].data.vertices
        a, b, c, d = (vs[i].co.lerp(vs[i + 4].co, 0.5) for i in range(4))
        rails.extend(((d, c, 0.07), (a, b, 0.08)))
        for i in range(8):
            joints.append((a.lerp(b, i / 7), d.lerp(c, i / 7), 0.065))
        for i in range(1, 5):
            rails.append((a.lerp(d, i / 5), b.lerp(c, i / 5), 0.036))
    k.bars("Radiator edge rails", rails, k.steel)
    k.bars("Radiator joints", joints, k.dark)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    centre = Vector((32, 0, 0))
    outward = Vector((0, -cos(0.42), sin(0.42)))
    ok, hit, *_ = k.s.ray_cast(deps, centre + outward * 13, -outward)
    if not ok:
        raise RuntimeError("Missing habitat surface")
    r = (hit - centre).length
    curve = bpy.data.curves.new("Hull insignia", "FONT")
    curve.body, curve.align_x, curve.align_y, curve.size = "ORION", "CENTER", "CENTER", 1.94
    curve.offset = 0.026
    text = k.add(bpy.data.objects.new("Hull insignia", curve))
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(text.evaluated_get(deps))
    bpy.data.objects.remove(text)
    for vertex in mesh.vertices:
        x, y, _ = vertex.co
        a = 0.42 + y / r
        vertex.co = centre + Vector((x, -(r + 0.07) * cos(a), (r + 0.07) * sin(a)))
    mesh.materials.append(k.mat((0.012, 0.016, 0.019)))
    k.add(bpy.data.objects.new("ORION", mesh))
    hoops = []
    for x in (22.5, 37.5):
        points = [(x, -(r + 0.03) * cos(tau * i / 128), (r + 0.03) * sin(tau * i / 128)) for i in range(129)]
        hoops.extend((u, v, 0.08) for u, v in zip(points, points[1:]))
    k.bars("Habitat bands", hoops, k.steel)


def setup():
    k = Deep()
    weather(k)
    trim(k)
    s = k.s
    s.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    for m in bpy.data.materials:
        if m.library or not m.node_tree:
            continue
        for p in m.node_tree.nodes:
            if p.type == "BSDF_PRINCIPLED":
                e = p.inputs["Emission Strength"]
                for link in list(e.links):
                    m.node_tree.links.remove(link)
                e.default_value = 0
            assert p.type != "EMISSION", m.name
    k.sun(SUN, 6, radians(0.533))
    earth(s)
    k.cam.data.clip_end = 16e6
    k.lens(42)

    def update(t, frame):
        u = (frame - 1) / (COUNT - 1)
        u = 1.28 * u - 0.28 * u * u
        az = radians(25 + 20 * u)
        down = radians(17.1 - 0.6 * u)
        forward = Vector((sin(az) * cos(down), cos(az) * cos(down), -sin(down)))
        eye = Vector((49, 0, 0)) - (149 + 65 * u) * forward
        k.cam.location = eye
        k.cam.rotation_euler = (
            forward.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(-4))
        ).to_euler()

    k.bake(COUNT / FPS, FPS, update)
    assert [o.data.type for o in s.objects if o.type == "LIGHT"] == ["SUN"]
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--samples", type=int, default=24)
    parser.add_argument("--metal", action="store_true")
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    s = setup()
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
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.transparent_max_bounces = 16
    s.cycles.sample_clamp_indirect = 0
    r.use_persistent_data = True
    r.use_motion_blur, r.motion_blur_shutter = True, 0.42
    r.resolution_x, r.resolution_y = args.width, round(args.width / 4.8) * 2
    r.resolution_percentage = 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.0
    folder = OUT / ("test" if args.frames else "frames")
    folder.mkdir(parents=True, exist_ok=True)
    s.frame_set(1)
    r.filepath = str(folder) + "/"
    if args.save:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "Orion-sun.blend"), compress=True)
    for f in args.frames or range(1, COUNT + 1):
        path = folder / f"{f:04d}.png"
        if not args.frames and path.exists():
            continue
        s.frame_set(f)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
