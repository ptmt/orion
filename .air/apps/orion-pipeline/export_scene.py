"""Export a lightweight animated preview from an isolated background Blender process."""

import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

scene = bpy.context.scene
target = Path(sys.argv[sys.argv.index("--") + 1])
render = scene.render
width = render.resolution_x
height = render.resolution_y
fps = render.fps / render.fps_base
count = scene.frame_end - scene.frame_start + 1
if not 1 <= count <= 3600:
    raise ValueError("Expected 1 to 3600 frames")

# Preserve the cut, lens changes and sensor fit independently of glTF camera support.
y_up = Matrix.Rotation(-math.pi / 2, 4, "X")
cameras = []
for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    camera = scene.camera
    if camera is None or camera.data.type not in {"PERSP", "ORTHO"}:
        cameras.append(None)
        continue
    graph = bpy.context.evaluated_depsgraph_get()
    camera = camera.evaluated_get(graph)
    projection = camera.calc_matrix_camera(
        graph, x=width, y=height, scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y
    )
    transform = y_up @ camera.matrix_world.normalized()
    cameras.append([[v for row in matrix for v in row] for matrix in (transform, projection)])
scene.frame_set(scene.frame_start)
metadata = {
    "start": scene.frame_start,
    "frames": count,
    "fps": fps,
    "aspect": (width * render.pixel_aspect_x) / (height * render.pixel_aspect_y),
    "cameras": cameras,
}
(target / "scene.json").write_text(json.dumps(metadata, allow_nan=False))

# No textures or external assets. Keep the rig and bake scene motion into a single clip.
result = bpy.ops.export_scene.gltf(
    filepath=str(target / "scene.glb"),
    export_format="GLB",
    export_image_format="NONE",
    export_texcoords=False,
    export_tangents=False,
    export_apply=True,
    export_frame_range=True,
    export_animation_mode="SCENE",
    export_anim_scene_split_object=False,
    export_force_sampling=True,
    export_optimize_animation_size=True,
    use_renderable=True,
)
if "FINISHED" not in result:
    raise RuntimeError("Blender did not finish the preview")
