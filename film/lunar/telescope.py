"""Render cropped, tracked long-lens Orion plates with Blender Cycles."""

import argparse
import sys
from pathlib import Path
from math import radians
import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from zenith import Track, SUN, OUT, COUNT, CUT, FPS

sys.path.insert(0, str(HERE.parent / "stern"))
from shot import Deep, weather, radiators, hardware, outlet
from radiator_light import temperatures, WHITE


def scene(track, daylight):
    k = Deep()
    weather(k)
    radiators(temperatures()[0]["peak_K"])
    if daylight:
        # Match solar exposure by reducing thermal radiance in the same proportion.
        for bank in "AB":
            tree = bpy.data.materials["Thermal faces " + bank].node_tree
            for stop in tree.nodes["Color Ramp"].color_ramp.elements:
                stop.color = (*(v * 8 * WHITE / 137000 for v in stop.color[:3]), 1)
    hardware(k)
    outlet(k)
    s = k.s
    # Fin emission is lifted relative to the solar key for the cinematic exposure.
    sun = k.sun((0, 1, 0), 8, radians(0.533))
    s.world.node_tree.nodes["Math"].inputs[1].default_value = -0.035
    s.world.node_tree.nodes["Math"].inputs[2].default_value = 0.035
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, COUNT
    cam = k.cam
    cam.data.type = "ORTHO"
    cam.rotation_mode = "QUATERNION"
    cam.data.clip_start, cam.data.clip_end = 1, 4000
    centre = Vector((57.5, 0, 0))
    last = None
    for i in range(COUNT):
        pose = track.pose(CUT + (i + 0.5) / FPS)
        body = pose["body"]
        # Telecentric limit, 0.13 m per pixel at zenith. Keep Blender close to origin.
        rot = Matrix(body @ pose["cam"].T)
        quat = rot.to_quaternion()
        if last is not None and last.dot(quat) < 0:
            quat.negate()
        last = quat
        cam.rotation_quaternion = quat
        cam.location = centre + rot @ Vector((0, 0, 1000))
        cam.data.ortho_scale = pose["px"] * 1088
        sun.rotation_euler = Vector(body @ SUN).to_track_quat("Z", "Y").to_euler()
        for obj, key in [
            (cam, "location"),
            (cam, "rotation_quaternion"),
            (cam.data, "ortho_scale"),
            (sun, "rotation_euler"),
        ]:
            obj.keyframe_insert(key, frame=i + 1)
    return s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--metal", action="store_true")
    parser.add_argument("--daylight", action="store_true")
    parser.add_argument("--frames", nargs="+", type=int)
    parser.add_argument("--samples", type=int, default=10)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    s = scene(Track(), args.daylight)
    r = s.render
    r.engine = "CYCLES"
    if args.metal:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = dev.type == "METAL"
        if any(d.use for d in prefs.devices):
            s.cycles.device = "GPU"
    s.cycles.samples = args.samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 3
    r.use_persistent_data = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y = 1088, 800
    r.resolution_percentage = 100
    r.image_settings.file_format = "OPEN_EXR"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "16"
    folder = OUT / ("daylight" if args.daylight else "hull")
    folder.mkdir(parents=True, exist_ok=True)
    s.frame_set(145)
    r.filepath = str(folder) + "/"
    if not args.frames:
        scene_name = (
            "Orion-zenith-daylight.blend" if args.daylight else "Orion-zenith.blend"
        )
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / scene_name), compress=True)
    for i in args.frames or range(1, COUNT + 1):
        path = folder / f"{i:04d}.exr"
        if not args.frames and path.exists():
            continue
        s.frame_set(i)
        r.filepath = str(path)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
