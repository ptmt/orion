"""Review cameras, independent of edit markers."""

import bpy
from math import pi
from pathlib import Path
from mathutils import Vector
import sys

s = bpy.context.scene
out = Path(bpy.data.filepath).parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if "--metal" in args:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "METAL"
    s.cycles.device = "GPU"
s.timeline_markers.clear()
quick = "--quick" in args
s.cycles.samples = 4 if quick else 18
s.render.resolution_percentage = 50 if quick else 100


views = [
    (name, 56, name) for name in ("cabin", "pillow", "table", "lounge", "ward", "run")
] + [
    ("watch", 56, "Flight desks"),
    ("bench", 158, "Camera service"),
    ("return", 291, "Earth above the desks"),
]


def evening():
    # Only cabin 02 changes. Black the display and move its entry leaf.
    for o in s.objects:
        x, y, z = o.location
        if not (0 < x < 3.46 and -4.18 < y < -1.1 and -3 < z < -0.2):
            continue
        if "closed_x" in o:
            o.location.x = o["closed_x"]
        if o.name.startswith("Virtual window"):
            o.active_material = bpy.data.materials["Deep petrol"]
        if o.name.startswith(("SIM", "Room cove diffuser", "Work light")):
            o.hide_render = True
        if o.type == "LIGHT":
            if o.name.startswith("Reading pool"):
                o.data.energy = 4
                o.data.color = (1, 0.44, 0.155)
            elif o.name.startswith("Cabin bounce"):
                o.data.energy = 3
                o.data.color = (1, 0.5, 0.21)
            else:
                o.data.energy = 0


def panoramas():
    s.frame_set(56)
    s.render.resolution_x, s.render.resolution_y = 2048, 1024
    s.cycles.samples = 8
    for i, name in enumerate(("Li Yan", "Ilya", "Mara", "Crew 04"), 1):
        actor = s.objects[name]
        data = bpy.data.cameras.new(name)
        cam = bpy.data.objects.new(name, data)
        s.collection.objects.link(cam)
        cam.location = actor.matrix_world @ (
            (actor.pose.bones["eye.L"].head + actor.pose.bones["eye.R"].head) * 0.5
        )
        cam.rotation_euler = (pi / 2, 0, pi)
        data.clip_start = 0.23
        yield f"seat{i}", cam
    for name in ("cabin", "table", "lounge", "ward", "run"):
        yield name + "360", s.objects[name]


if "--panoramas" in args:
    for name, cam in panoramas():
        cam.data.type = "PANO"
        cam.data.panorama_type = "EQUIRECTANGULAR"
        s.camera = cam
        s.render.filepath = str(out / (name + ".png"))
        bpy.ops.render.render(write_still=True)
else:
    views.append(("evening", 56, "cabin"))
    for name, frame, camera in views:
        if any(not a.startswith("--") for a in args) and name not in args:
            continue
        s.frame_set(frame)
        if name == "evening":
            evening()
        s.camera = s.objects[camera]
        s.render.filepath = str(out / (name + ".png"))
        bpy.ops.render.render(write_still=True)
