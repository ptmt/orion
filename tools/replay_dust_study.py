"""Re-render the locked Orion storyboard plates from the delivered .blend."""
from pathlib import Path
import sys
import bpy

out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
for scene_name, frame, name in (
    ('01 | Bridge / visual', 170, 'eye'),
    ('03 | Inspection / locked camera', 1, 'before'),
    ('03 | Inspection / locked camera', 2, 'after'),
):
    scene = bpy.data.scenes[scene_name]
    bpy.context.window.scene = scene
    bpy.context.evaluated_depsgraph_get()
    scene.frame_set(frame)
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
