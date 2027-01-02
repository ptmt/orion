"""Transfer the two portrait sculpts before any animation is applied."""

from pathlib import Path
import sys, bpy, numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import OLD, OUT, PEOPLE
from cache import base


def points(mesh):
    p = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", p.ravel())
    return p


bpy.ops.wm.open_mainfile(
    filepath=str(OLD / "portrait.blend"), load_ui=False, use_scripts=False
)
for person in [1, 3]:
    arm = bpy.context.scene.objects[PEOPLE[person]]
    arm.data.pose_position = "REST"
    body = next(o for o in arm.users_collection[0].objects if o.name.startswith("body"))
    body.data.shape_keys.animation_data_clear()
    for b in list(body.data.shape_keys.key_blocks)[1:]:
        b.value = 0
    body.modifiers["Smooth"].levels = 1
    bpy.context.view_layer.update()
    mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    rest = points(mesh)
    assert rest.shape == base().shape
    dist = np.linalg.norm(rest - base(), axis=1)
    print(PEOPLE[person], rest.shape, dist.max(), flush=True)
    assert dist.max() < 0.03
    np.save(OUT / f"head{person}.npy", points(body.data))
    np.save(OUT / f"fine{person}.npy", rest)
