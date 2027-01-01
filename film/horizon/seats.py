"""One equirectangular still from each seat, before the two taps."""

from pathlib import Path
from math import pi
import bpy

s = bpy.context.scene
s.timeline_markers.clear()
s.frame_set(56)
s.render.resolution_x, s.render.resolution_y = 2048, 1024
s.cycles.samples = 4
s.cycles.device = "CPU"
data = bpy.data.cameras.new("Seated panorama")
cam = bpy.data.objects.new(data.name, data)
s.collection.objects.link(cam)
s.camera = cam
data.type = "PANO"
data.panorama_type = "EQUIRECTANGULAR"
# Exclude the observer's own head, hair and the near side of the headrest.
data.clip_start = 0.23
for i, name in enumerate(("Li Yan", "Ilya", "Mara", "Crew 04"), 1):
    actor = s.objects[name]
    seat = s.objects[f"Station {i:02}"]
    cam.location = actor.matrix_world @ (
        (actor.pose.bones["eye.L"].head + actor.pose.bones["eye.R"].head) * 0.5
    )
    cam.rotation_euler = (pi / 2, 0, pi + seat.rotation_euler.z)
    s.render.filepath = str(Path(bpy.data.filepath).parent / f"seat{i}.png")
    bpy.ops.render.render(write_still=True)
